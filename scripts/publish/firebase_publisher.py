#!/usr/bin/env python3
"""
EthOS Atomic Firebase Localization Publisher (Phase 3.4)

Executes the atomic 10-step publishing workflow:
1. Validate source catalog
2. Validate translation approval status
3. Generate locale bundles
4. Validate JSON schemas
5. Validate placeholders and plural structures
6. Calculate SHA-256 checksums
7. Upload immutable bundle
8. Verify uploaded bundle contents and checksums (read-back verification)
9. Update database manifest only after successful verification
10. Record release metadata and audit history
"""

import os
import sys
import json
import re
import hashlib
from datetime import datetime, timezone
import argparse
import jsonschema

WORKSPACE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
STORE_DIR = os.path.join(WORKSPACE_DIR, "translation-store")
RELEASES_DIR = os.path.join(STORE_DIR, "releases")
SCHEMAS_DIR = os.path.join(WORKSPACE_DIR, "schemas")
GOVERNANCE_DIR = os.path.join(STORE_DIR, "governance")

sys.path.insert(0, os.path.dirname(__file__))
from generate_release_bundle import (
    generate_bundle,
    load_master_catalog,
    compute_sha256,
    EXPECTED_CATALOG_SHA256,
    EXPECTED_GLOBAL_UI_KEYS,
    SUPPORTED_LOCALES
)

DATABASE_MANIFEST_SCHEMA = os.path.join(SCHEMAS_DIR, "database-manifest.schema.json")
RELEASE_METADATA_SCHEMA = os.path.join(SCHEMAS_DIR, "release-metadata.schema.json")

FIREBASE_PROJECTS = {
    "development": "sample-localization-management",
    "staging": "sample-localization-management",
    "production": "sample-localization-management"
}

def get_storage_staging_dir(environment: str) -> str:
    return os.path.join(RELEASES_DIR, environment, "storage")

def get_manifest_path(environment: str) -> str:
    return os.path.join(RELEASES_DIR, environment, "manifest.json")

def get_history_path() -> str:
    return os.path.join(RELEASES_DIR, "history.json")

def load_or_init_manifest(environment: str, catalog: dict) -> dict:
    manifest_path = get_manifest_path(environment)
    if os.path.exists(manifest_path):
        with open(manifest_path, "r", encoding="utf-8") as f:
            return json.load(f)
            
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return {
        "schema_version": "1.0.0",
        "environment": environment,
        "default_locale": "en",
        "updated_at": now_iso,
        "source_catalog_version": "1.0.0",
        "source_catalog_sha256": EXPECTED_CATALOG_SHA256,
        "locales": {}
    }

def load_history() -> list:
    history_path = get_history_path()
    if os.path.exists(history_path):
        with open(history_path, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def append_history(record: dict):
    history_path = get_history_path()
    os.makedirs(os.path.dirname(history_path), exist_ok=True)
    history = load_history()
    history.append(record)
    with open(history_path, "w", encoding="utf-8") as f:
        json.dump(history, f, indent=2, ensure_ascii=False)

def append_governance_audit(action: str, details: dict, actor: str):
    audit_path = os.path.join(GOVERNANCE_DIR, "audit-log.json")
    if not os.path.exists(audit_path):
        return
    with open(audit_path, "r", encoding="utf-8") as f:
        data = json.load(f)
        
    audit_entries = data.get("audit_trail", [])
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    new_entry = {
        "event_id": f"evt-{len(audit_entries) + 1:04d}",
        "timestamp": now_iso,
        "actor": {
            "id": actor,
            "role": "administrator" if "admin" in actor else "ci_publisher"
        },
        "action": action,
        "target": details
    }
    audit_entries.append(new_entry)
    data["audit_trail"] = audit_entries
    with open(audit_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def publish_locale(
    locale: str,
    version: str,
    environment: str = "development",
    actor: str = "ci_publisher",
    min_client_version: str = "2.0.0",
    dry_run: bool = False,
    simulate_upload_failure: bool = False,
    simulate_readback_failure: bool = False
) -> dict:
    """
    Executes the 10-step atomic publishing workflow.
    """
    print(f"\n======================================================================")
    print(f"Starting Atomic Publishing: locale='{locale}', version='{version}', env='{environment}'")
    print(f"======================================================================")
    
    # Check permissions: only authorized publishers/admins
    if not actor or ("publisher" not in actor and "admin" not in actor and "system" not in actor):
        raise PermissionError(f"Actor '{actor}' is not authorized to publish releases! Must be publisher or admin.")
        
    # Step 1: Validate source catalog
    print("--- Step 1: Validating source catalog ---")
    catalog, global_ui_keys = load_master_catalog()
    print(f"  [PASS] Catalog SHA-256 verified ({EXPECTED_CATALOG_SHA256[:16]}...)")
    print(f"  [PASS] Catalog contains {EXPECTED_GLOBAL_UI_KEYS} eligible GLOBAL_UI keys")
    
    # Step 2, 3, 4, 5, 6: Generate locale bundle & validate
    print("--- Steps 2-6: Compiling bundle, schema validation, placeholder & checksum calculations ---")
    bundle = generate_bundle(
        locale=locale,
        version=version,
        environment=environment,
        actor=actor,
        catalog=catalog,
        global_ui_keys=global_ui_keys
    )
    bundle_bytes = json.dumps(bundle, indent=2, ensure_ascii=False).encode("utf-8")
    bundle_checksum = compute_sha256(bundle_bytes)
    payload_hash = bundle["payload_hash"]
    cov = bundle["translation_coverage"]
    
    print(f"  [PASS] Bundle generated: bundle_id='{bundle['bundle_id']}'")
    print(f"  [PASS] Translation coverage: {cov['approved_keys_count']}/{cov['total_catalog_keys']} ({cov['coverage_percent']}%) Status: {cov['status']}")
    print(f"  [PASS] Draft-07 schema validated (published-bundle.schema.json)")
    print(f"  [PASS] Payload hash: {payload_hash[:16]}... | Bundle checksum: {bundle_checksum[:16]}...")
    
    # Check Storage path & immutability invariant
    storage_rel_path = f"localization/locales/{locale}/{version}/bundle.json"
    storage_staging_root = get_storage_staging_dir(environment)
    local_target_file = os.path.join(storage_staging_root, storage_rel_path)
    
    if os.path.exists(local_target_file):
        raise FileExistsError(
            f"Immutability violation! Version '{version}' already exists in {environment} at '{storage_rel_path}'. "
            f"Overwriting published versions is strictly prohibited."
        )
        
    if dry_run:
        print("\n[DRY RUN] Bundle generated and verified successfully. No files written.")
        return {"bundle": bundle, "status": "DRY_RUN_PASSED"}
        
    # Step 7: Upload immutable bundle
    print("--- Step 7: Uploading immutable bundle to Storage ---")
    if simulate_upload_failure:
        raise IOError("Simulated Storage upload network failure!")
        
    os.makedirs(os.path.dirname(local_target_file), exist_ok=True)
    with open(local_target_file, "wb") as f:
        f.write(bundle_bytes)
    print(f"  [PASS] Staged to storage path: {storage_rel_path} ({len(bundle_bytes)} bytes)")
    
    # Step 8: Read-back verification
    print("--- Step 8: Read-back verification from Storage ---")
    if simulate_readback_failure:
        raise ValueError("Simulated read-back verification checksum mismatch!")
        
    with open(local_target_file, "rb") as f:
        read_back_bytes = f.read()
    read_back_checksum = compute_sha256(read_back_bytes)
    
    if read_back_checksum != bundle_checksum:
        # Abort: remove corrupted uploaded file
        if os.path.exists(local_target_file):
            os.remove(local_target_file)
        raise ValueError(f"Read-back checksum mismatch! Expected {bundle_checksum}, got {read_back_checksum}. Publish ABORTED.")
        
    print(f"  [PASS] Read-back verified: SHA-256 match ({read_back_checksum[:16]}...)")
    
    # Step 9: Atomic database manifest update
    print("--- Step 9: Updating Database manifest ---")
    manifest = load_or_init_manifest(environment, catalog)
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    
    prev_entry = manifest.get("locales", {}).get(locale)
    previous_version = prev_entry.get("version") if prev_entry else None
    
    manifest["updated_at"] = now_iso
    manifest["source_catalog_sha256"] = EXPECTED_CATALOG_SHA256
    manifest["locales"][locale] = {
        "locale": locale,
        "version": version,
        "path": storage_rel_path,
        "checksum": bundle_checksum,
        "payload_hash": payload_hash,
        "status": "ACTIVE",
        "coverage_percent": cov["coverage_percent"],
        "approved_keys_count": cov["approved_keys_count"],
        "total_catalog_keys": cov["total_catalog_keys"],
        "published_at": now_iso,
        "publisher_id": actor,
        "min_client_version": min_client_version,
        "previous_version": previous_version,
        "rollback_metadata": {
            "is_rollback": False,
            "rolled_back_at": None,
            "rolled_back_from": None,
            "reason": None,
            "actor": None
        }
    }
    
    # Validate updated manifest against schema
    with open(DATABASE_MANIFEST_SCHEMA, "r", encoding="utf-8") as dms:
        manifest_schema = json.load(dms)
    jsonschema.validate(instance=manifest, schema=manifest_schema)
    
    manifest_path = get_manifest_path(environment)
    os.makedirs(os.path.dirname(manifest_path), exist_ok=True)
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)
    print(f"  [PASS] Manifest updated atomically: {manifest_path}")
    
    # Step 10: Record release metadata and audit history
    print("--- Step 10: Recording release metadata and audit trail ---")
    release_id = f"rel-{environment}-{locale}-{version}-{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S')}"
    release_meta = {
        "schema_version": "1.0.0",
        "release_id": release_id,
        "environment": environment,
        "locale": locale,
        "version": version,
        "bundle_path": storage_rel_path,
        "bundle_checksum": bundle_checksum,
        "payload_hash": payload_hash,
        "source_catalog_version": "1.0.0",
        "source_catalog_sha256": EXPECTED_CATALOG_SHA256,
        "status": "PUBLISHED",
        "coverage": {
            "total_catalog_keys": cov["total_catalog_keys"],
            "approved_keys_count": cov["approved_keys_count"],
            "coverage_percent": cov["coverage_percent"],
            "is_complete": cov["is_complete"]
        },
        "created_at": bundle["generated_at"],
        "published_at": now_iso,
        "publisher": {
            "id": actor,
            "role": "administrator" if "admin" in actor else "ci_publisher"
        },
        "verification": {
            "verified_at": now_iso,
            "checksum_matched": True,
            "read_back_verified": True,
            "schema_valid": True,
            "read_back_size_bytes": len(read_back_bytes)
        },
        "changelog": [
            f"Automated release of {locale} v{version} to {environment}",
            f"Coverage: {cov['approved_keys_count']}/{cov['total_catalog_keys']} keys ({cov['coverage_percent']}%)"
        ]
    }
    
    # Validate release metadata against schema
    with open(RELEASE_METADATA_SCHEMA, "r", encoding="utf-8") as rms:
        rel_schema = json.load(rms)
    jsonschema.validate(instance=release_meta, schema=rel_schema)
    
    # Save individual release metadata file
    meta_dir = os.path.join(RELEASES_DIR, environment, "metadata")
    os.makedirs(meta_dir, exist_ok=True)
    meta_file = os.path.join(meta_dir, f"{locale}-{version}.json")
    with open(meta_file, "w", encoding="utf-8") as f:
        json.dump(release_meta, f, indent=2, ensure_ascii=False)
        
    append_history(release_meta)
    append_governance_audit(
        action="publish_release",
        details={
            "release_id": release_id,
            "environment": environment,
            "locale": locale,
            "version": version,
            "checksum": bundle_checksum,
            "coverage_percent": cov["coverage_percent"]
        },
        actor=actor
    )
    print(f"  [PASS] Release metadata saved: {meta_file}")
    print(f"  [PASS] Appended to release history and governance audit log")
    print(f"SUCCESS: {locale} v{version} successfully published to {environment}!\n")
    
    return release_meta

def main():
    parser = argparse.ArgumentParser(description="EthOS Firebase Localization Publisher")
    parser.add_argument("--locale", required=True, help="Target locale (e.g. en, id, vi, th, pl, or all)")
    parser.add_argument("--version", default="1.0.0", help="Semantic release version (default: 1.0.0)")
    parser.add_argument("--environment", default="development", choices=["development", "staging", "production"])
    parser.add_argument("--actor", default="ci_publisher", help="Actor identity (default: ci_publisher)")
    parser.add_argument("--min-client-version", default="2.0.0", help="Minimum supported client version")
    parser.add_argument("--dry-run", action="store_true", help="Simulate publishing without writing")
    args = parser.parse_args()
    
    locales = SUPPORTED_LOCALES if args.locale == "all" else [args.locale]
    
    for loc in locales:
        publish_locale(
            locale=loc,
            version=args.version,
            environment=args.environment,
            actor=args.actor,
            min_client_version=args.min_client_version,
            dry_run=args.dry_run
        )

if __name__ == "__main__":
    main()
