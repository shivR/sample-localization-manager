#!/usr/bin/env python3
"""
EthOS Deterministic Release Bundle Generator (Phase 3.4)

Generates versioned, client-optimized, immutable runtime localization bundles.
Strictly enforces:
- Only APPROVED/PUBLISHED translations included.
- Zero AI-generated translations allowed.
- Zero researcher content, runtime parameters, or technical identifiers.
- Deterministic SHA-256 payload and bundle checksums.
- Draft-07 schema validation (schemas/published-bundle.schema.json).
"""

import os
import sys
import json
import re
import hashlib
from datetime import datetime, timezone

WORKSPACE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
MASTER_CATALOG_PATH = os.path.join(WORKSPACE_DIR, "catalog", "master-catalog.json")
LOCALES_DIR = os.path.join(WORKSPACE_DIR, "translation-store", "locales")
SCHEMAS_DIR = os.path.join(WORKSPACE_DIR, "schemas")
PUBLISHED_BUNDLE_SCHEMA = os.path.join(SCHEMAS_DIR, "published-bundle.schema.json")

EXPECTED_CATALOG_SHA256 = "0ca9cc52f5deffe1e8691165b1bc6bebef48e2fcef365f0fc9ea4a2c2eb9c3f1"
EXPECTED_TOTAL_CATALOG_KEYS = 606
EXPECTED_GLOBAL_UI_KEYS = 511

SUPPORTED_LOCALES = [
    "en", "de", "es", "es-419", "fr", "hi", "it", "ja", "ko", "nl", "pt", "zh",
    "id", "vi", "th", "pl", "ar", "nb", "ru", "sv", "ur"
]

PLACEHOLDER_REGEX = re.compile(r"\{[0-9A-Za-z_]+\}|%[0-9]*\$?[@dsfld]|%@|%d|%s")

AUDIT_JSON_PATH = os.path.join(WORKSPACE_DIR, "reports", "content-classification-audit.json")

def compute_sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def extract_placeholders(text: str) -> list:
    if not text:
        return []
    return PLACEHOLDER_REGEX.findall(text)

def compute_bundle_checksum(bundle_data: dict) -> str:
    copy_data = dict(bundle_data)
    copy_data["bundle_checksum"] = ""
    canonical_bytes = json.dumps(copy_data, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return compute_sha256(canonical_bytes)

def verify_bundle_checksum(bundle_data: dict) -> bool:
    stored = bundle_data.get("bundle_checksum")
    if not stored:
        return False
    return compute_bundle_checksum(bundle_data) == stored

def load_master_catalog():
    if not os.path.exists(MASTER_CATALOG_PATH):
        raise FileNotFoundError(f"Master catalog not found at {MASTER_CATALOG_PATH}")
    with open(MASTER_CATALOG_PATH, "rb") as f:
        content = f.read()
    actual_hash = compute_sha256(content)
    if actual_hash != EXPECTED_CATALOG_SHA256:
        raise ValueError(f"Master catalog hash mismatch! Expected {EXPECTED_CATALOG_SHA256}, got {actual_hash}")
    catalog = json.loads(content.decode("utf-8"))
    keys_list = catalog.get("keys", [])
    if len(keys_list) != EXPECTED_TOTAL_CATALOG_KEYS:
        raise ValueError(f"Master catalog count mismatch: expected {EXPECTED_TOTAL_CATALOG_KEYS}, got {len(keys_list)}")
    
    catalog_map = {k["semantic_key"]: k for k in keys_list}

    if not os.path.exists(AUDIT_JSON_PATH):
        raise FileNotFoundError(f"Classification audit not found at {AUDIT_JSON_PATH}")
    with open(AUDIT_JSON_PATH, "r", encoding="utf-8") as af:
        audit = json.load(af)

    gui_items = audit.get("classifications", {}).get("GLOBAL_UI", [])
    if len(gui_items) != EXPECTED_GLOBAL_UI_KEYS:
        raise ValueError(f"GLOBAL_UI key count mismatch: expected {EXPECTED_GLOBAL_UI_KEYS}, got {len(gui_items)}")
        
    global_ui_keys = {}
    for item in gui_items:
        sk = item["semantic_key"]
        global_ui_keys[sk] = catalog_map.get(sk, item)
        
    return catalog, global_ui_keys

def generate_bundle(
    locale: str,
    version: str,
    environment: str = "development",
    actor: str = "system",
    catalog: dict = None,
    global_ui_keys: dict = None
) -> dict:
    if environment not in ("development", "staging", "production"):
        raise ValueError(f"Invalid environment '{environment}'. Must be development, staging, or production.")
        
    if not re.match(r"^[0-9]+\.[0-9]+\.[0-9]+$", version):
        raise ValueError(f"Invalid semantic version '{version}'. Must follow X.Y.Z.")
        
    if catalog is None or global_ui_keys is None:
        catalog, global_ui_keys = load_master_catalog()
        
    locale_bundle_path = os.path.join(LOCALES_DIR, locale, "bundle.json")
    if not os.path.exists(locale_bundle_path):
        raise FileNotFoundError(f"Source bundle for locale '{locale}' not found at {locale_bundle_path}")
        
    with open(locale_bundle_path, "r", encoding="utf-8") as f:
        src_bundle = json.load(f)
        
    src_translations = src_bundle.get("translations", {})
    
    # Process translations
    approved_strings = {}
    plurals_map = {}
    approved_count = 0
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    
    for key, key_meta in global_ui_keys.items():
        if key not in src_translations:
            continue
            
        record = src_translations[key]
        status = record.get("translation_status")
        
        # Invariant: Only APPROVED or PUBLISHED are eligible for release
        if status not in ("APPROVED", "PUBLISHED"):
            continue
            
        # Invariant: Never publish AI translations
        if record.get("translator_type") == "AI_LLM":
            raise ValueError(f"Security/Quality violation: key '{key}' in locale '{locale}' is marked AI_LLM!")
            
        # Check source hash parity
        raw_source = key_meta.get("default_text") or key_meta.get("source_text", "")
        expected_src_hash = compute_sha256(raw_source.encode("utf-8"))
        record_src_hash = record.get("source_hash")
        if record_src_hash != expected_src_hash:
            raise ValueError(f"Source drift detected on key '{key}': hash {record_src_hash} != {expected_src_hash}")
            
        # Check translated text
        trans_text = record.get("translated_text")
        if trans_text is None:
            continue
            
        # Validate placeholder preservation
        src_placeholders = extract_placeholders(raw_source)
        tgt_placeholders = extract_placeholders(trans_text)
        if src_placeholders != tgt_placeholders:
            raise ValueError(
                f"Placeholder mismatch for '{key}' in locale '{locale}': "
                f"source={src_placeholders}, target={tgt_placeholders}"
            )
            
        approved_strings[key] = trans_text
        approved_count += 1
        
    # Calculate coverage
    total_eligible = len(global_ui_keys)
    coverage_percent = round((approved_count / total_eligible) * 100.0, 2)
    
    if approved_count == total_eligible:
        cov_status = "COMPLETE"
    elif approved_count > 0:
        cov_status = "PARTIAL"
    else:
        cov_status = "PENDING_TRANSLATION"
        
    # Canonical payload hash of sorted strings dictionary
    payload_canonical_bytes = json.dumps(approved_strings, sort_keys=True, separators=(",", ":")).encode("utf-8")
    payload_hash = compute_sha256(payload_canonical_bytes)
    
    bundle_data = {
        "schema_version": "1.0.0",
        "bundle_id": f"bundle-{locale}-v{version}",
        "locale": locale,
        "version": version,
        "environment": environment,
        "source_catalog_version": "1.0.0",
        "source_catalog_sha256": EXPECTED_CATALOG_SHA256,
        "generated_at": now_iso,
        "target_platform": "all",
        "fallback_locale": "en",
        "payload_hash": payload_hash,
        "bundle_checksum": "0" * 64,  # placeholder before final calculation
        "translation_coverage": {
            "total_catalog_keys": total_eligible,
            "approved_keys_count": approved_count,
            "coverage_percent": coverage_percent,
            "is_complete": approved_count == total_eligible,
            "status": cov_status
        },
        "approved_revision_metadata": {
            "bundle_revision": src_bundle.get("revision", 1),
            "last_updated": src_bundle.get("generated_at", now_iso),
            "approver": actor
        },
        "strings": approved_strings,
        "plurals": plurals_map
    }
    
    # Compute bundle checksum over normalized canonical representation
    bundle_data["bundle_checksum"] = compute_bundle_checksum(bundle_data)
    
    # Validate against published bundle schema
    import jsonschema
    with open(PUBLISHED_BUNDLE_SCHEMA, "r", encoding="utf-8") as sf:
        schema = json.load(sf)
    jsonschema.validate(instance=bundle_data, schema=schema)
    
    return bundle_data

def main():
    import argparse
    parser = argparse.ArgumentParser(description="EthOS Deterministic Release Bundle Generator")
    parser.add_argument("--locale", required=True, help="Target locale (e.g. en, id, vi, th, pl, or all)")
    parser.add_argument("--version", default="1.0.0", help="Semantic version string (default: 1.0.0)")
    parser.add_argument("--environment", default="development", choices=["development", "staging", "production"])
    parser.add_argument("--actor", default="ci_publisher", help="Actor identity (default: ci_publisher)")
    parser.add_argument("--out-dir", default=None, help="Output directory to save bundle")
    parser.add_argument("--dry-run", action="store_true", help="Generate and validate without writing to disk")
    args = parser.parse_args()
    
    catalog, global_ui_keys = load_master_catalog()
    
    locales = SUPPORTED_LOCALES if args.locale == "all" else [args.locale]
    
    for loc in locales:
        bundle = generate_bundle(
            locale=loc,
            version=args.version,
            environment=args.environment,
            actor=args.actor,
            catalog=catalog,
            global_ui_keys=global_ui_keys
        )
        cov = bundle["translation_coverage"]
        print(f"[{loc}] Version {args.version} ({args.environment}): "
              f"{cov['approved_keys_count']}/{cov['total_catalog_keys']} keys ({cov['coverage_percent']}%) "
              f"Status: {cov['status']} | Checksum: {bundle['bundle_checksum'][:16]}...")
        
        if args.out_dir and not args.dry_run:
            dest_dir = os.path.join(args.out_dir, "locales", loc, args.version)
            os.makedirs(dest_dir, exist_ok=True)
            out_file = os.path.join(dest_dir, "bundle.json")
            with open(out_file, "w", encoding="utf-8") as out_f:
                json.dump(bundle, out_f, indent=2, ensure_ascii=False)
            print(f"  -> Written to {out_file}")

if __name__ == "__main__":
    main()
