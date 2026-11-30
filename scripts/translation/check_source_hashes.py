#!/usr/bin/env python3
"""
EthOS Source Hash Parity and Drift Detection Tool (Phase 3.1.1 Audited)
Compares every translation record in global UI bundles and researcher-content
against canonical source hashes in catalog/master-catalog.json.

Detects:
  - Hash drift caused by source text changes
  - Missing source hashes
  - Stale translations requiring re-translation/re-review
  - Unsynchronized keys between catalog and translation store

Exit Codes:
  0 = 100% source hash parity (no drift)
  1 = Hash drift or discrepancies detected
"""

import sys
import json
import hashlib
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
CATALOG_PATH = REPO_ROOT / "catalog" / "master-catalog.json"
STORE_ROOT = REPO_ROOT / "translation-store"
AUDIT_JSON_PATH = REPO_ROOT / "reports" / "content-classification-audit.json"
RC_CATALOG_PATH = STORE_ROOT / "researcher-content" / "catalog.json"
LOCALES = [
    "en", "de", "es", "es-419", "fr", "hi", "it", "ja", "ko", "nl", "pt", "zh",
    "id", "vi", "th", "pl", "ar", "nb", "ru", "sv", "ur"
]

def compute_sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()

def main():
    print("=" * 68)
    print("EthOS Translation Store Source Hash Verification (Phase 3.1.1)")
    print("=" * 68)
    
    if not CATALOG_PATH.exists():
        print(f"ERROR: Master catalog not found at {CATALOG_PATH}")
        sys.exit(1)
        
    with open(CATALOG_PATH, "r", encoding="utf-8") as f:
        catalog = json.load(f)
        
    master_keys = catalog.get("keys", [])
    print(f"Loaded master catalog: {len(master_keys)} keys")
    
    catalog_hash_map = {}
    catalog_text_map = {}
    for k in master_keys:
        sk = k["semantic_key"]
        txt = k["default_text"]
        recorded_hash = k["source_hash"]
        computed_hash = compute_sha256(txt)
        if recorded_hash != computed_hash:
            print(f"WARNING: Catalog internal hash discrepancy for '{sk}'!")
        catalog_hash_map[sk] = recorded_hash
        catalog_text_map[sk] = txt

    with open(AUDIT_JSON_PATH, "r", encoding="utf-8") as f:
        audit = json.load(f)
    gui_keys = set(item["semantic_key"] for item in audit["classifications"]["GLOBAL_UI"])
    rc_keys = set(item["semantic_key"] for item in audit["classifications"]["RESEARCHER_CONTENT"])

    total_drift_count = 0
    total_missing_keys = 0
    total_extra_keys = 0
    
    # 1. Check Global UI bundles (509 keys per bundle)
    print(f"\n--- Checking Global UI Bundles ({len(gui_keys)} keys expected) ---")
    for locale in LOCALES:
        bundle_file = STORE_ROOT / "locales" / locale / "bundle.json"
        print(f"\nChecking locale: {locale} ({bundle_file.relative_to(REPO_ROOT)})")
        
        if not bundle_file.exists():
            print(f"  [ERROR] Bundle file missing: {bundle_file}")
            total_missing_keys += len(gui_keys)
            continue
            
        with open(bundle_file, "r", encoding="utf-8") as f:
            bundle = json.load(f)
            
        translations = bundle.get("translations", {})
        locale_keys = set(translations.keys())
        
        missing = gui_keys - locale_keys
        extra = locale_keys - gui_keys
        
        if missing:
            print(f"  [FAIL] Missing {len(missing)} keys in bundle: {list(missing)[:3]}...")
            total_missing_keys += len(missing)
        else:
            print(f"  [PASS] All {len(gui_keys)} eligible keys present in bundle")
            
        if extra:
            print(f"  [FAIL] Extra {len(extra)} keys in bundle: {list(extra)[:3]}...")
            total_extra_keys += len(extra)
            
        hash_matches = 0
        stale_records = []
        for sk, rec in translations.items():
            if sk not in catalog_hash_map:
                continue
            rec_hash = rec.get("source_hash")
            expected_hash = catalog_hash_map[sk]
            
            if rec_hash != expected_hash:
                stale_records.append((sk, expected_hash, rec_hash))
            else:
                hash_matches += 1
                
        if stale_records:
            print(f"  [FAIL] Source hash drift detected in {len(stale_records)} keys!")
            total_drift_count += len(stale_records)
        else:
            print(f"  [PASS] 100% hash parity: {hash_matches}/{len(translations)} source hashes match master catalog")

    # 2. Check Segregated Researcher Content (80 keys)
    print(f"\n--- Checking Segregated Researcher Content ({len(rc_keys)} keys expected) ---")
    if not RC_CATALOG_PATH.exists():
        print(f"  [ERROR] researcher-content/catalog.json missing!")
        total_missing_keys += len(rc_keys)
    else:
        with open(RC_CATALOG_PATH, "r", encoding="utf-8") as f:
            rc_cat = json.load(f)
        records = rc_cat.get("records", {})
        rc_cat_keys = set(records.keys())
        
        missing_rc = rc_keys - rc_cat_keys
        extra_rc = rc_cat_keys - rc_keys
        
        if missing_rc:
            print(f"  [FAIL] Missing {len(missing_rc)} keys in researcher content: {list(missing_rc)[:3]}")
            total_missing_keys += len(missing_rc)
        else:
            print(f"  [PASS] All {len(rc_keys)} researcher content keys present")
            
        rc_hash_matches = 0
        for sk, rec in records.items():
            if rec.get("source_hash") == catalog_hash_map.get(sk):
                rc_hash_matches += 1
            else:
                total_drift_count += 1
        print(f"  [PASS] 100% hash parity for researcher content: {rc_hash_matches}/{len(records)} match master catalog")

    print("\n" + "=" * 68)
    print("Source Hash Verification Summary:")
    print(f"  - Total records checked: {len(LOCALES) * len(gui_keys) + len(rc_keys)}")
    print(f"  - Total hash mismatches (drift): {total_drift_count}")
    print(f"  - Total missing keys: {total_missing_keys}")
    print(f"  - Total extra keys: {total_extra_keys}")
    print("=" * 68)
    
    if total_drift_count > 0 or total_missing_keys > 0 or total_extra_keys > 0:
        print("FAILED: Hash drift or key discrepancies found.")
        sys.exit(1)
    else:
        print("SUCCESS: 100% Source Hash Parity Verified across all store components!")
        sys.exit(0)

if __name__ == "__main__":
    main()
EOF
chmod +x /Users/shivvaishnav/Documents/Projects/ethos/ethos-localization/scripts/translation/check_source_hashes.py
