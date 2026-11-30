#!/usr/bin/env python3
"""
EthOS Human Translation Exchange CLI (Phase 3.3 Production Engine)
Provides bidirectional JSON and CSV import/export capabilities, deterministic quality
validation, role-based authorization, and lifecycle transition enforcement.

Usage:
  # Export pending assignments to JSON or CSV:
  python3 scripts/translation/exchange_translations.py export --locale pl --format json --output translation-store/exchange/samples/pending-export-sample.json
  python3 scripts/translation/exchange_translations.py export --locale pl --format csv --output translation-store/exchange/samples/pending-export-sample.csv

  # Import human translations (dry-run validation):
  python3 scripts/translation/exchange_translations.py import --input file.json --actor-id usr_linguist_pl_01 --actor-role translator --action submit --dry-run

  # Apply approved translations:
  python3 scripts/translation/exchange_translations.py import --input file.json --actor-id usr_reviewer_pl_01 --actor-role reviewer --action approve
"""

import sys
import os
import argparse
import json
import csv
import re
import hashlib
from pathlib import Path
from datetime import datetime, timezone
import jsonschema

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
CATALOG_PATH = REPO_ROOT / "catalog" / "master-catalog.json"
STORE_ROOT = REPO_ROOT / "translation-store"
LOCALES_DIR = STORE_ROOT / "locales"
METADATA_DIR = STORE_ROOT / "metadata"
MANIFESTS_DIR = STORE_ROOT / "manifests"
PENDING_DIR = STORE_ROOT / "pending"
GOVERNANCE_DIR = STORE_ROOT / "governance"
SCHEMAS_DIR = REPO_ROOT / "schemas"
REPORTS_DIR = REPO_ROOT / "reports"

SUPPORTED_LOCALES = [
    "de", "es", "es-419", "fr", "hi", "it", "ja", "ko", "nl", "pt", "zh",
    "id", "vi", "th", "pl", "ar", "nb", "ru", "sv", "ur"
]

def get_timestamp() -> str:
    return datetime.now(timezone.utc).isoformat()

def load_master_catalog() -> dict:
    with open(CATALOG_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    return {item["semantic_key"]: item for item in data["keys"]}

def load_global_ui_keys() -> set:
    en_bundle_path = LOCALES_DIR / "en" / "bundle.json"
    with open(en_bundle_path, "r", encoding="utf-8") as f:
        en_bundle = json.load(f)
    return set(en_bundle["translations"].keys())

def load_glossary() -> dict:
    glossary_path = METADATA_DIR / "glossary.json"
    if not glossary_path.exists():
        return {}
    with open(glossary_path, "r", encoding="utf-8") as f:
        return json.load(f)

def load_lifecycle_config() -> dict:
    cfg_path = GOVERNANCE_DIR / "lifecycle-config.json"
    with open(cfg_path, "r", encoding="utf-8") as f:
        return json.load(f)

def log_audit_event(action: str, actor_id: str, actor_role: str, locale: str, description: str, affected_count: int, metadata: dict = None):
    audit_file = GOVERNANCE_DIR / "audit-log.json"
    if not audit_file.exists():
        return
    with open(audit_file, "r", encoding="utf-8") as f:
        audit_data = json.load(f)
    
    entry = {
        "log_id": f"log-{len(audit_data['entries']) + 1:03d}",
        "timestamp": get_timestamp(),
        "actor_id": actor_id,
        "actor_role": actor_role,
        "action": action,
        "target_locale": locale,
        "description": description,
        "affected_keys_count": affected_count,
        "metadata": metadata or {}
    }
    audit_data["entries"].append(entry)
    audit_data["total_log_entries"] = len(audit_data["entries"])
    with open(audit_file, "w", encoding="utf-8") as f:
        json.dump(audit_data, f, indent=2, ensure_ascii=False)

# ==========================================
# EXPORT WORKFLOW
# ==========================================

def execute_export(args):
    locale = args.locale
    if locale not in SUPPORTED_LOCALES and locale != "all":
        print(f"ERROR: Unsupported locale '{locale}'. Choose from {SUPPORTED_LOCALES} or 'all'.")
        sys.exit(1)

    target_locales = SUPPORTED_LOCALES if locale == "all" else [locale]
    master_keys = load_master_catalog()
    global_ui_keys = load_global_ui_keys()
    glossary = load_glossary()
    terms_list = glossary.get("terms", [])

    for loc in target_locales:
        bundle_path = LOCALES_DIR / loc / "bundle.json"
        with open(bundle_path, "r", encoding="utf-8") as f:
            bundle_data = json.load(f)
        
        translations = bundle_data["translations"]
        export_records = []

        status_filter = (args.status or "NOT_TRANSLATED").upper()
        module_filter = args.module.lower() if args.module else None

        for sk in sorted(translations.keys()):
            if sk not in global_ui_keys:
                continue
            rec = translations[sk]
            m_rec = master_keys[sk]
            rec_status = rec["translation_status"]

            # Filter by status
            if status_filter != "ALL" and rec_status != status_filter:
                continue

            # Filter by module
            mod = rec.get("module") or m_rec.get("module") or "General"
            if module_filter and mod.lower() != module_filter:
                continue

            # Determine relevant glossary terms
            src_text_lower = rec["source_text"].lower()
            relevant_terms = [t["english_term"] for t in terms_list if t.get("english_term", "").lower() in src_text_lower]

            export_rec = {
                "semantic_key": sk,
                "locale": loc,
                "source_text": rec["source_text"],
                "translated_text": rec["translated_text"],
                "source_hash": rec["source_hash"],
                "status": rec_status,
                "module": mod,
                "screen_context": rec.get("screen_context") or f"Module {mod}",
                "placeholders": m_rec.get("placeholders", []),
                "glossary_terms": relevant_terms,
                "source_references": m_rec.get("references", {}),
                "translator": {
                    "id": rec.get("translator_identity", {}).get("id") if rec.get("translator_identity") else None,
                    "name": rec.get("translator_identity", {}).get("name") if rec.get("translator_identity") else None,
                    "notes": rec.get("contextual_notes")
                },
                "reviewer": {
                    "id": rec.get("reviewer_metadata", {}).get("reviewer_id") if rec.get("reviewer_metadata") else None,
                    "name": rec.get("reviewer_metadata", {}).get("reviewer_name") if rec.get("reviewer_metadata") else None,
                    "comments": rec.get("reviewer_metadata", {}).get("notes") if rec.get("reviewer_metadata") else None,
                    "rejection_reason": rec.get("reviewer_metadata", {}).get("rejection_reason") if rec.get("reviewer_metadata") else None
                },
                "revision": rec.get("revision", 1),
                "updated_at": rec.get("last_updated")
            }
            export_records.append(export_rec)

        # Output format
        batch_id = f"exp-{loc}-{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S')}"
        out_path = Path(args.output) if args.output else STORE_ROOT / "exchange" / f"export-{loc}-{status_filter.lower()}.{args.format}"
        out_path.parent.mkdir(parents=True, exist_ok=True)

        if args.format == "json":
            payload = {
                "schema_version": "1.0.0",
                "exchange_type": "export",
                "locale": loc,
                "batch_id": batch_id,
                "generated_at": get_timestamp(),
                "total_records": len(export_records),
                "metadata": {
                    "module_filter": args.module,
                    "status_filter": status_filter,
                    "exporter_id": args.actor_id or "cli_exporter",
                    "assignment_id": f"asn-{loc}-core"
                },
                "records": export_records
            }
            # Validate schema
            with open(SCHEMAS_DIR / "translation-exchange.schema.json") as sf:
                ex_schema = json.load(sf)
            jsonschema.validate(payload, ex_schema)

            with open(out_path, "w", encoding="utf-8") as f:
                json.dump(payload, f, indent=2, ensure_ascii=False)
        else: # CSV
            fieldnames = [
                "semantic_key", "locale", "source_text", "translated_text",
                "source_hash", "status", "module", "screen_context",
                "placeholders", "glossary_terms", "translator_notes", "review_comments"
            ]
            with open(out_path, "w", encoding="utf-8", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                for r in export_records:
                    writer.writerow({
                        "semantic_key": r["semantic_key"],
                        "locale": r["locale"],
                        "source_text": r["source_text"],
                        "translated_text": r["translated_text"] or "",
                        "source_hash": r["source_hash"],
                        "status": r["status"],
                        "module": r["module"],
                        "screen_context": r["screen_context"],
                        "placeholders": json.dumps(r["placeholders"]),
                        "glossary_terms": "; ".join(r["glossary_terms"]),
                        "translator_notes": r["translator"]["notes"] or "",
                        "review_comments": r["reviewer"]["comments"] or ""
                    })

        print(f"Exported {len(export_records)} records for locale '{loc}' ({status_filter}) to: {out_path}")

# ==========================================
# IMPORT & VALIDATION WORKFLOW
# ==========================================

def validate_record_linguistic_invariants(rec: dict, m_rec: dict, target_status: str, actor_id: str, actor_role: str, prior_bundle_rec: dict) -> list:
    errors = []
    sk = rec["semantic_key"]
    trans_text = rec.get("translated_text")

    # 1. Empty translated text check
    if target_status in ["DRAFT", "IN_REVIEW", "APPROVED", "PUBLISHED"]:
        if not trans_text or not isinstance(trans_text, str) or not trans_text.strip():
            errors.append(f"Key '{sk}': Translated text is required for state '{target_status}', cannot be empty or null")

    # 2. Character encoding and control characters check
    if trans_text:
        try:
            trans_text.encode("utf-8")
        except UnicodeEncodeError as e:
            errors.append(f"Key '{sk}': Invalid UTF-8 encoding: {e}")
        # Disallow non-printable ASCII control characters except newline and tab
        for ch in trans_text:
            if ord(ch) < 32 and ch not in "\n\r\t":
                errors.append(f"Key '{sk}': Illegal control character (ASCII {ord(ch)}) in translated text")
                break

    # 3. Deterministic placeholder matching
    placeholders = m_rec.get("placeholders", [])
    if trans_text and placeholders:
        for p in placeholders:
            name = p.get("name")
            ios_spec = p.get("ios_specifier")
            android_spec = p.get("android_specifier")
            pos = p.get("position", 1)

            candidates = [c for c in [name, ios_spec, android_spec, f"%{pos}$s", f"%{pos}$d"] if c]
            found = any(c in trans_text for c in candidates)
            if not found:
                errors.append(f"Key '{sk}': Missing required placeholder token {candidates} in translation: '{trans_text}'")

    # 4. Detect unexpected placeholder tokens
    if trans_text:
        detected_tokens = re.findall(r"%(\d+\$)?[@sdf]|%\w+%", trans_text)
        expected_specifiers = set()
        for p in placeholders:
            for field in ["ios_specifier", "android_specifier", "name"]:
                v = p.get(field)
                if v:
                    expected_specifiers.add(v)
        # Check for invented format tokens
        raw_format_tokens = re.findall(r"%[0-9]*\$?[a-zA-Z@]", trans_text)
        for tok in raw_format_tokens:
            if not any(tok in exp for exp in expected_specifiers) and not any(p.get("name") in tok for p in placeholders):
                errors.append(f"Key '{sk}': Unexpected invented format token '{tok}' not declared in master catalog source")

    # 5. Role and transition authorization check
    prior_status = prior_bundle_rec.get("translation_status", "NOT_TRANSLATED")
    if target_status == "APPROVED":
        if actor_role not in ["reviewer", "administrator"]:
            errors.append(f"Key '{sk}': Role '{actor_role}' is not authorized to approve translations; requires 'reviewer' or 'administrator'")
        
        # Invariant: Self-approval prohibited
        prior_translator_id = (
            prior_bundle_rec.get("translator_identity", {}).get("id")
            if prior_bundle_rec.get("translator_identity")
            else None
        )
        if actor_id and prior_translator_id and actor_id == prior_translator_id:
            errors.append(f"Key '{sk}': Dual-control violation: Translator '{actor_id}' cannot approve their own submission")

    if target_status == "REJECTED":
        if actor_role not in ["reviewer", "administrator"]:
            errors.append(f"Key '{sk}': Role '{actor_role}' is not authorized to reject translations")
        rejection_reason = rec.get("reviewer", {}).get("rejection_reason") or rec.get("rejection_reason")
        if not rejection_reason or not rejection_reason.strip():
            errors.append(f"Key '{sk}': Rejection requires a non-empty rejection_reason / review feedback comment")

    return errors

def execute_import(args):
    in_path = Path(args.input)
    if not in_path.exists():
        print(f"ERROR: Input file not found: {in_path}")
        sys.exit(1)

    actor_id = args.actor_id or "usr_cli_actor"
    actor_role = (args.actor_role or "translator").lower()
    action = (args.action or "draft").lower()

    action_to_status = {
        "draft": "DRAFT",
        "submit": "IN_REVIEW",
        "approve": "APPROVED",
        "reject": "REJECTED"
    }
    if action not in action_to_status:
        print(f"ERROR: Invalid action '{action}'. Choose from {list(action_to_status.keys())}.")
        sys.exit(1)

    target_status = action_to_status[action]

    # Load master catalog and global UI scope
    master_keys = load_master_catalog()
    global_ui_keys = load_global_ui_keys()

    # Read input records (JSON or CSV)
    raw_records = []
    import_locale = None

    if in_path.suffix.lower() == ".json":
        with open(in_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, dict) and "records" in data:
            import_locale = data.get("locale")
            raw_records = data["records"]
        elif isinstance(data, list):
            raw_records = data
        else:
            print("ERROR: Unrecognized JSON import structure. Expected object with 'records' array.")
            sys.exit(1)
    else: # CSV
        with open(in_path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                raw_records.append(row)
                if not import_locale:
                    import_locale = row.get("locale")

    if not raw_records:
        print("ERROR: Import file contains 0 records.")
        sys.exit(1)

    if not import_locale and raw_records:
        import_locale = raw_records[0].get("locale")

    if import_locale not in SUPPORTED_LOCALES:
        print(f"ERROR: Unsupported or missing locale '{import_locale}' in import batch.")
        sys.exit(1)

    print(f"\nProcessing import batch for locale '{import_locale}' ({len(raw_records)} records, action='{action}')...")

    # Load target bundle
    bundle_path = LOCALES_DIR / import_locale / "bundle.json"
    with open(bundle_path, "r", encoding="utf-8") as f:
        bundle_data = json.load(f)
    translations = bundle_data["translations"]

    seen_keys = set()
    validation_errors = []
    valid_updates = []

    for idx, r in enumerate(raw_records, 1):
        sk = r.get("semantic_key")
        if not sk:
            validation_errors.append(f"Row {idx}: Missing semantic_key")
            continue

        # 1. Reject unknown semantic keys
        if sk not in global_ui_keys:
            validation_errors.append(f"Key '{sk}': Unknown semantic key (not in approved 509 GLOBAL_UI catalog)")
            continue

        # 2. Detect duplicates in batch
        if sk in seen_keys:
            validation_errors.append(f"Key '{sk}': Duplicate occurrence in import batch")
            continue
        seen_keys.add(sk)

        m_rec = master_keys[sk]
        prior_bundle_rec = translations.get(sk, {})

        # 3. Source hash parity check
        in_hash = r.get("source_hash")
        if in_hash and in_hash != m_rec["source_hash"]:
            validation_errors.append(f"Key '{sk}': Stale source hash mismatch! Expected {m_rec['source_hash']}, got {in_hash}")
            continue

        # Linguistic & authorization validation
        errs = validate_record_linguistic_invariants(r, m_rec, target_status, actor_id, actor_role, prior_bundle_rec)
        if errs:
            validation_errors.extend(errs)
        else:
            valid_updates.append((sk, r, m_rec, prior_bundle_rec))

    print(f"Validation complete: {len(valid_updates)} PASSED, {len(validation_errors)} FAILED.")

    if validation_errors:
        print(f"\nIMPORT REJECTED: {len(validation_errors)} validation errors detected:")
        for i, err in enumerate(validation_errors[:20], 1):
            print(f"  {i}. {err}")
        if len(validation_errors) > 20:
            print(f"  ... and {len(validation_errors) - 20} more errors.")
        sys.exit(1)

    if args.dry_run:
        print("\n[DRY RUN] All records PASSED validation. Zero files modified.")
        sys.exit(0)

    # Apply updates to store
    timestamp = get_timestamp()
    applied_count = 0

    for sk, r, m_rec, prior_rec in valid_updates:
        trans_text = r.get("translated_text", "").strip() if r.get("translated_text") else prior_rec.get("translated_text")
        prior_status = prior_rec.get("translation_status", "NOT_TRANSLATED")
        prior_text = prior_rec.get("translated_text")
        prior_history = list(prior_rec.get("change_history", []))

        # Record revision history
        prior_history.append({
            "revision": prior_rec.get("revision", 1) + 1,
            "timestamp": timestamp,
            "previous_translated_text": prior_text,
            "previous_status": prior_status,
            "changed_by": f"{actor_id} ({actor_role})",
            "reason": f"Executed transition {prior_status} -> {target_status} via exchange import CLI"
        })

        rec = translations[sk]
        rec["translated_text"] = trans_text
        rec["translation_status"] = target_status
        rec["translator_type"] = "HUMAN"
        rec["last_updated"] = timestamp
        rec["revision"] = len(prior_history) + 1
        rec["change_history"] = prior_history

        if target_status in ["DRAFT", "IN_REVIEW"]:
            rec["translator_identity"] = {
                "id": actor_id,
                "name": actor_id,
                "role": actor_role
            }
            rec["reviewer_status"] = "IN_REVIEW" if target_status == "IN_REVIEW" else "PENDING"
            if r.get("translator", {}).get("notes"):
                rec["contextual_notes"] = r["translator"]["notes"]

        elif target_status == "APPROVED":
            rec["reviewer_status"] = "APPROVED"
            rec["approval_timestamp"] = timestamp
            rec["reviewer_metadata"] = {
                "reviewer_id": actor_id,
                "reviewer_name": actor_id,
                "reviewer_role": actor_role,
                "reviewed_at": timestamp,
                "notes": args.comments or r.get("reviewer", {}).get("comments") or "Approved via human translation exchange"
            }

        elif target_status == "REJECTED":
            rec["reviewer_status"] = "REJECTED"
            rec["rejection_reason"] = args.rejection_reason or r.get("reviewer", {}).get("rejection_reason")
            rec["reviewer_metadata"] = {
                "reviewer_id": actor_id,
                "reviewer_name": actor_id,
                "reviewer_role": actor_role,
                "reviewed_at": timestamp,
                "rejection_reason": rec["rejection_reason"],
                "notes": args.comments or "Rejected with feedback"
            }

        applied_count += 1

    # Recalculate bundle stats & payload hash
    payload_bytes = json.dumps(translations, sort_keys=True, ensure_ascii=False).encode("utf-8")
    payload_hash = hashlib.sha256(payload_bytes).hexdigest()

    approved_count = sum(1 for r in translations.values() if r["translation_status"] == "APPROVED")
    translated_count = sum(1 for r in translations.values() if r["translated_text"] is not None)
    untranslated_count = sum(1 for r in translations.values() if r["translated_text"] is None)

    bundle_data["approved_keys_count"] = approved_count
    bundle_data["translated_keys_count"] = translated_count
    bundle_data["untranslated_keys_count"] = untranslated_count
    bundle_data["payload_hash"] = payload_hash
    bundle_data["generated_at"] = timestamp

    with open(bundle_path, "w", encoding="utf-8") as f:
        json.dump(bundle_data, f, indent=2, ensure_ascii=False)

    bundle_sha = hashlib.sha256(bundle_path.read_bytes()).hexdigest()

    # Update metadata
    status_path = METADATA_DIR / "translation-status.json"
    with open(status_path, "r", encoding="utf-8") as f:
        status_data = json.load(f)

    status_data["locales"][import_locale]["approved_count"] = approved_count
    status_data["locales"][import_locale]["translated_count"] = translated_count
    status_data["locales"][import_locale]["untranslated_count"] = untranslated_count
    status_data["locales"][import_locale]["coverage_percent"] = round((translated_count / len(translations)) * 100, 2)
    status_data["locales"][import_locale]["bundle_sha256"] = bundle_sha
    status_data["locales"][import_locale]["last_updated"] = timestamp

    with open(status_path, "w", encoding="utf-8") as f:
        json.dump(status_data, f, indent=2, ensure_ascii=False)

    # Update manifest
    manifest_path = MANIFESTS_DIR / "development.json"
    with open(manifest_path, "r", encoding="utf-8") as f:
        manifest_data = json.load(f)

    manifest_data["locales"][import_locale]["bundle_sha256"] = bundle_sha
    manifest_data["locales"][import_locale]["payload_hash"] = payload_hash
    manifest_data["locales"][import_locale]["coverage_percent"] = round((translated_count / len(translations)) * 100, 2)

    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest_data, f, indent=2, ensure_ascii=False)

    # Log to audit trail
    log_audit_event(
        action=f"TRANSITION_{target_status}",
        actor_id=actor_id,
        actor_role=actor_role,
        locale=import_locale,
        description=f"Applied {applied_count} translation transitions to state '{target_status}' via exchange CLI",
        affected_count=applied_count,
        metadata={"input_file": str(in_path), "action": action}
    )

    print(f"\nSUCCESS: Successfully applied {applied_count} translation records to {bundle_path}!")

# ==========================================
# MAIN ROUTING
# ==========================================

def main():
    parser = argparse.ArgumentParser(description="EthOS Human Translation Exchange & Workflow CLI")
    subparsers = parser.add_subparsers(dest="command", required=True, help="Subcommand to execute")

    # Export parser
    exp = subparsers.add_parser("export", help="Export translation records to JSON or CSV")
    exp.add_argument("--locale", required=True, help="Target locale code (id, vi, th, pl, all)")
    exp.add_argument("--format", choices=["json", "csv"], default="json", help="Export format")
    exp.add_argument("--status", default="NOT_TRANSLATED", help="Status filter (NOT_TRANSLATED, DRAFT, IN_REVIEW, APPROVED, ALL)")
    exp.add_argument("--module", default=None, help="Functional module filter")
    exp.add_argument("--actor-id", default=None, help="Exporter user ID")
    exp.add_argument("--output", default=None, help="Output file path")

    # Import parser
    imp = subparsers.add_parser("import", help="Import human translations from JSON or CSV")
    imp.add_argument("--input", required=True, help="Path to input exchange JSON or CSV file")
    imp.add_argument("--actor-id", required=True, help="Authenticated user ID performing action")
    imp.add_argument("--actor-role", choices=["translator", "reviewer", "administrator"], required=True, help="Role of user")
    imp.add_argument("--action", choices=["draft", "submit", "approve", "reject"], default="submit", help="Lifecycle transition to execute")
    imp.add_argument("--comments", default=None, help="Review comments or translator notes")
    imp.add_argument("--rejection-reason", default=None, help="Rejection reason if action is 'reject'")
    imp.add_argument("--dry-run", action="store_true", help="Validate input without applying changes")
    imp.add_argument("--report", default=None, help="Path to save detailed validation report JSON")

    args = parser.parse_args()

    if args.command == "export":
        execute_export(args)
    elif args.command == "import":
        execute_import(args)

if __name__ == "__main__":
    main()
