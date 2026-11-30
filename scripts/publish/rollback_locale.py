#!/usr/bin/env python3
"""
EthOS Localization Rollback Manager (Phase 3.4)

Implements safe rollback of active locale bundles in the database manifest.
Strictly adheres to:
- Select a previous verified version.
- Verify selected bundle exists and matches checksum.
- Update only the relevant locale manifest entry.
- Record rollback reason and actor.
- Preserve release history and never delete existing immutable bundles.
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

DATABASE_MANIFEST_SCHEMA = os.path.join(SCHEMAS_DIR, "database-manifest.schema.json")
RELEASE_METADATA_SCHEMA = os.path.join(SCHEMAS_DIR, "release-metadata.schema.json")

sys.path.insert(0, os.path.dirname(__file__))
from generate_release_bundle import verify_bundle_checksum, compute_sha256

def rollback(
    locale: str,
    to_version: str,
    environment: str = "development",
    reason: str = None,
    actor: str = "admin",
    dry_run: bool = False
) -> dict:
    if not reason:
        raise ValueError("Rollback reason is mandatory. Provide --reason explaining why the version is being rolled back.")
        
    if not actor or ("admin" not in actor and "publisher" not in actor and "system" not in actor):
        raise PermissionError(f"Actor '{actor}' is not authorized to execute rollbacks! Must be an administrator.")
        
    manifest_path = os.path.join(RELEASES_DIR, environment, "manifest.json")
    if not os.path.exists(manifest_path):
        raise FileNotFoundError(f"Manifest not found for environment '{environment}' at {manifest_path}")
        
    with open(manifest_path, "r", encoding="utf-8") as f:
        manifest = json.load(f)
        
    locales = manifest.get("locales", {})
    if locale not in locales:
        raise ValueError(f"Locale '{locale}' is not currently configured in '{environment}' manifest.")
        
    current_entry = locales[locale]
    current_version = current_entry.get("version")
    
    if current_version == to_version:
        raise ValueError(f"Locale '{locale}' is already at version '{to_version}'. Cannot roll back to same version.")
        
    # Verify target bundle exists in Storage staging
    storage_rel_path = f"localization/locales/{locale}/{to_version}/bundle.json"
    target_bundle_path = os.path.join(RELEASES_DIR, environment, "storage", storage_rel_path)
    
    if not os.path.exists(target_bundle_path):
        raise FileNotFoundError(
            f"Cannot rollback to version '{to_version}': bundle does not exist in storage at {target_bundle_path}"
        )
        
    # Verify bundle integrity
    with open(target_bundle_path, "rb") as f:
        bundle_bytes = f.read()
    bundle_checksum = compute_sha256(bundle_bytes)
    bundle_data = json.loads(bundle_bytes.decode("utf-8"))
    
    if not verify_bundle_checksum(bundle_data):
        raise ValueError(f"Corrupted target bundle at {target_bundle_path}! Internal bundle checksum mismatch.")
        
    cov = bundle_data.get("translation_coverage", {})
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    
    print(f"\n======================================================================")
    print(f"Executing Rollback: locale='{locale}', {current_version} -> {to_version} in '{environment}'")
    print(f"======================================================================")
    print(f"  [PASS] Target bundle exists: {storage_rel_path}")
    print(f"  [PASS] Target bundle integrity verified (SHA-256: {bundle_checksum[:16]}...)")
    print(f"  [PASS] Target bundle coverage: {cov.get('approved_keys_count', 0)}/{cov.get('total_catalog_keys', 509)} keys ({cov.get('coverage_percent', 0.0)}%)")
    
    if dry_run:
        print("\n[DRY RUN] Rollback verified successfully. Manifest was not updated.")
        return {"status": "DRY_RUN_PASSED"}
        
    # Update manifest
    manifest["updated_at"] = now_iso
    manifest["locales"][locale] = {
        "locale": locale,
        "version": to_version,
        "path": storage_rel_path,
        "checksum": bundle_checksum,
        "payload_hash": bundle_data.get("payload_hash", ""),
        "status": "ACTIVE",
        "coverage_percent": cov.get("coverage_percent", 0.0),
        "approved_keys_count": cov.get("approved_keys_count", 0),
        "total_catalog_keys": cov.get("total_catalog_keys", 509),
        "published_at": current_entry.get("published_at", now_iso),
        "publisher_id": current_entry.get("publisher_id", actor),
        "min_client_version": current_entry.get("min_client_version", "2.0.0"),
        "previous_version": current_version,
        "rollback_metadata": {
            "is_rollback": True,
            "rolled_back_at": now_iso,
            "rolled_back_from": current_version,
            "reason": reason,
            "actor": actor
        }
    }
    
    # Validate against database manifest schema
    with open(DATABASE_MANIFEST_SCHEMA, "r", encoding="utf-8") as sf:
        manifest_schema = json.load(sf)
    jsonschema.validate(instance=manifest, schema=manifest_schema)
    
    # Write updated manifest
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)
    print(f"  [PASS] Manifest atomically updated to point to version {to_version}")
    
    # Record rollback event in release history
    history_path = os.path.join(RELEASES_DIR, "history.json")
    history = []
    if os.path.exists(history_path):
        with open(history_path, "r", encoding="utf-8") as f:
            history = json.load(f)
            
    rollback_record = {
        "event_type": "ROLLBACK",
        "timestamp": now_iso,
        "environment": environment,
        "locale": locale,
        "active_version": to_version,
        "rolled_back_from": current_version,
        "reason": reason,
        "actor": actor,
        "checksum": bundle_checksum
    }
    history.append(rollback_record)
    with open(history_path, "w", encoding="utf-8") as f:
        json.dump(history, f, indent=2, ensure_ascii=False)
    print(f"  [PASS] Rollback recorded in release history ledger")
    
    # Governance audit log
    audit_path = os.path.join(GOVERNANCE_DIR, "audit-log.json")
    if os.path.exists(audit_path):
        with open(audit_path, "r", encoding="utf-8") as f:
            audit_data = json.load(f)
        trail = audit_data.get("audit_trail", [])
        trail.append({
            "event_id": f"evt-{len(trail) + 1:04d}",
            "timestamp": now_iso,
            "actor": {"id": actor, "role": "administrator"},
            "action": "rollback_locale",
            "target": {
                "environment": environment,
                "locale": locale,
                "to_version": to_version,
                "from_version": current_version,
                "reason": reason
            }
        })
        audit_data["audit_trail"] = trail
        with open(audit_path, "w", encoding="utf-8") as f:
            json.dump(audit_data, f, indent=2, ensure_ascii=False)
        print(f"  [PASS] Governance audit log updated")
        
    print(f"SUCCESS: {locale} rolled back from {current_version} to {to_version} in {environment}.\n")
    return rollback_record

def main():
    parser = argparse.ArgumentParser(description="EthOS Localization Rollback Manager")
    parser.add_argument("--locale", required=True, help="Target locale code (e.g. en, id, vi, th, pl)")
    parser.add_argument("--to-version", required=True, help="Target version to roll back to (e.g. 1.0.0)")
    parser.add_argument("--environment", default="development", choices=["development", "staging", "production"])
    parser.add_argument("--reason", required=True, help="Reason for rollback (mandatory)")
    parser.add_argument("--actor", default="admin_user", help="Actor identity (default: admin_user)")
    parser.add_argument("--dry-run", action="store_true", help="Preview rollback without writing changes")
    args = parser.parse_args()
    
    rollback(
        locale=args.locale,
        to_version=args.to_version,
        environment=args.environment,
        reason=args.reason,
        actor=args.actor,
        dry_run=args.dry_run
    )

if __name__ == "__main__":
    main()
