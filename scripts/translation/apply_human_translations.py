#!/usr/bin/env python3
"""
EthOS Human Translation Ingestion & Validation CLI
Validates and applies human-provided translations from pending queues into
central translation bundles with strict schema, placeholder, and provenance checks.

Usage:
  # Dry-run validation of supplied translations:
  python3 scripts/translation/apply_human_translations.py --locale pl --input translation-store/pending/pl.json --dry-run

  # Apply validated translations with reviewer sign-off:
  python3 scripts/translation/apply_human_translations.py --locale pl --input translation-store/pending/pl.json --reviewer "lead_linguist_pl" --apply
"""

import sys
import argparse
import json
import hashlib
from pathlib import Path
from datetime import datetime, timezone

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
CATALOG_PATH = REPO_ROOT / "catalog" / "master-catalog.json"
STORE_ROOT = REPO_ROOT / "translation-store"
LOCALES_DIR = STORE_ROOT / "locales"
METADATA_DIR = STORE_ROOT / "metadata"
MANIFESTS_DIR = STORE_ROOT / "manifests"
GOVERNANCE_DIR = STORE_ROOT / "governance"

DEFAULT_TARGET_LOCALES = [
    "de", "es", "es-419", "fr", "hi", "it", "ja", "ko", "nl", "pt", "zh",
    "id", "vi", "th", "pl", "ar", "nb", "ru", "sv", "ur"
]

def get_target_locales() -> list:
    lang_file = METADATA_DIR / "languages.json"
    if lang_file.exists():
        try:
            with open(lang_file, "r", encoding="utf-8") as f:
                data = json.load(f)
            locales = [
                entry["locale"]
                for entry in data.get("active_locales", [])
                if entry.get("role") != "source" and entry.get("locale")
            ]
            if locales:
                return locales
        except Exception:
            pass
    return DEFAULT_TARGET_LOCALES

def parse_args():
    target_locales = get_target_locales()
    parser = argparse.ArgumentParser(description="EthOS Human Translation Ingestion & Validation CLI")
    parser.add_argument("--locale", required=True, choices=target_locales, help="Target locale code")
    parser.add_argument("--input", required=True, type=Path, help="Path to pending queue JSON file")
    parser.add_argument("--translator", type=str, default=None, help="Translator identity / ID")
    parser.add_argument("--reviewer", type=str, default=None, help="Reviewer identity / ID for human approval")
    parser.add_argument("--action", choices=["draft", "submit", "approve"], default="approve", help="Target transition action")
    parser.add_argument("--dry-run", action="store_true", help="Validate translations without modifying store files")
    parser.add_argument("--apply", action="store_true", help="Apply validated translations to translation bundle")
    return parser.parse_args()

def validate_translation_entry(rec: dict, master_rec: dict) -> list:
    errors = []
    sk = rec.get("semantic_key")
    human_text = rec.get("human_translation")

    if not human_text or not isinstance(human_text, str) or not human_text.strip():
        errors.append(f"Key {sk}: human_translation is empty or not a valid string")
        return errors

    # Check UTF-8 validity
    try:
        human_text.encode("utf-8")
    except UnicodeEncodeError as e:
        errors.append(f"Key {sk}: Invalid UTF-8 encoding in translation: {e}")

    # Check placeholder preservation
    placeholders = master_rec.get("placeholders", [])
    for p in placeholders:
        name = p.get("name")
        ios_spec = p.get("ios_specifier")
        android_spec = p.get("android_specifier")

        # Check if at least one specifier or placeholder name is represented
        found = False
        candidates = [c for c in [name, ios_spec, android_spec, f"%{p.get('position')}$s"] if c]
        for c in candidates:
            if c in human_text:
                found = True
                break
        if not found and candidates:
            errors.append(f"Key {sk}: Missing declared placeholder token {candidates} in translation '{human_text}'")

    return errors

def main():
    args = parse_args()
    if not args.dry_run and not args.apply:
        print("ERROR: Specify either --dry-run or --apply.")
        sys.exit(1)

    if not args.input.exists():
        print(f"ERROR: Input queue file not found: {args.input}")
        sys.exit(1)

    print(f"Loading master catalog from {CATALOG_PATH}...")
    with open(CATALOG_PATH, "r", encoding="utf-8") as f:
        catalog = json.load(f)
    master_keys = {item["semantic_key"]: item for item in catalog["keys"]}

    print(f"Reading pending queue from {args.input}...")
    with open(args.input, "r", encoding="utf-8") as f:
        queue_data = json.load(f)

    pending_records = queue_data.get("pending_records", [])
    populated_entries = [r for r in pending_records if r.get("human_translation") is not None]

    print(f"Found {len(pending_records)} total queue records. Populated with translation: {len(populated_entries)}")

    if not populated_entries:
        print("No human translations populated in queue file. Nothing to validate or apply.")
        sys.exit(0)

    # Validate each populated entry
    validation_errors = []
    for r in populated_entries:
        sk = r.get("semantic_key")
        if sk not in master_keys:
            validation_errors.append(f"Semantic key '{sk}' in queue does not exist in master catalog!")
            continue
        errs = validate_translation_entry(r, master_keys[sk])
        validation_errors.extend(errs)

    if validation_errors:
        print(f"\nVALIDATION FAILED with {len(validation_errors)} error(s):")
        for i, err in enumerate(validation_errors, 1):
            print(f"  {i}. {err}")
        sys.exit(1)

    print(f"\nSUCCESS: All {len(populated_entries)} supplied translations PASSED validation!")

    if args.dry_run:
        print("\n[DRY RUN] No files modified. Run with --apply (and optionally --reviewer <id>) to apply.")
        sys.exit(0)

    if args.action == "approve":
        if not args.reviewer:
            print("ERROR: Approving translations requires an attributable human reviewer identity (--reviewer <id>).")
            sys.exit(1)
        if args.translator and args.reviewer and args.translator == args.reviewer:
            print(f"ERROR: Dual-control violation: Translator '{args.translator}' cannot approve their own submission.")
            sys.exit(1)

    # Apply to bundle
    bundle_path = LOCALES_DIR / args.locale / "bundle.json"
    with open(bundle_path, "r", encoding="utf-8") as f:
        bundle_data = json.load(f)

    timestamp = datetime.now(timezone.utc).isoformat()
    applied_count = 0

    target_status = {
        "draft": "DRAFT",
        "submit": "IN_REVIEW",
        "approve": "APPROVED"
    }[args.action]

    for r in populated_entries:
        sk = r["semantic_key"]
        trans_text = r["human_translation"].strip()
        m_rec = master_keys[sk]

        rec = bundle_data["translations"][sk]
        prior_status = rec["translation_status"]
        prior_text = rec["translated_text"]

        # Record change history
        history = rec.get("change_history", [])
        history.append({
            "revision": rec.get("revision", 1) + 1,
            "timestamp": timestamp,
            "previous_translated_text": prior_text,
            "previous_status": prior_status,
            "changed_by": args.reviewer if args.action == "approve" else (args.translator or "human_translator"),
            "reason": f"Applied human translation transition to state '{target_status}'"
        })

        rec["translated_text"] = trans_text
        rec["translation_status"] = target_status
        rec["translator_type"] = "HUMAN"
        rec["translator_identity"] = {
            "id": args.translator or "usr_linguist_unassigned",
            "name": args.translator or "Human Professional Linguist",
            "role": "translator"
        }
        rec["last_updated"] = timestamp
        rec["revision"] = len(history) + 1
        rec["change_history"] = history

        if target_status == "APPROVED":
            rec["reviewer_status"] = "APPROVED"
            rec["approval_timestamp"] = timestamp
            rec["reviewer_identity"] = {
                "id": args.reviewer,
                "name": args.reviewer,
                "role": "reviewer"
            }
            rec["reviewer_metadata"] = {
                "reviewer_id": args.reviewer,
                "reviewer_name": args.reviewer,
                "reviewer_role": "reviewer",
                "reviewed_at": timestamp,
                "notes": "Approved via human translation ingestion CLI"
            }
        elif target_status == "IN_REVIEW":
            rec["reviewer_status"] = "IN_REVIEW"
        else:
            rec["reviewer_status"] = "PENDING"

        applied_count += 1

    # Recalculate bundle stats and payload hash
    translations = bundle_data["translations"]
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

    # Update pending queue (remove applied)
    remaining_pending = [r for r in pending_records if r.get("human_translation") is None]
    queue_data["total_pending"] = len(remaining_pending)
    queue_data["pending_records"] = remaining_pending
    with open(args.input, "w", encoding="utf-8") as f:
        json.dump(queue_data, f, indent=2, ensure_ascii=False)

    # Update translation-status.json
    status_path = METADATA_DIR / "translation-status.json"
    with open(status_path, "r", encoding="utf-8") as f:
        status_data = json.load(f)

    status_data["locales"][args.locale]["approved_count"] = approved_count
    status_data["locales"][args.locale]["translated_count"] = translated_count
    status_data["locales"][args.locale]["untranslated_count"] = untranslated_count
    status_data["locales"][args.locale]["coverage_percent"] = round((translated_count / len(translations)) * 100, 2)
    status_data["locales"][args.locale]["bundle_sha256"] = bundle_sha
    status_data["locales"][args.locale]["last_updated"] = timestamp

    with open(status_path, "w", encoding="utf-8") as f:
        json.dump(status_data, f, indent=2, ensure_ascii=False)

    # Update manifest
    manifest_path = MANIFESTS_DIR / "development.json"
    if manifest_path.exists():
        with open(manifest_path, "r", encoding="utf-8") as f:
            manifest_data = json.load(f)
        manifest_data["locales"][args.locale]["bundle_sha256"] = bundle_sha
        manifest_data["locales"][args.locale]["payload_hash"] = payload_hash
        manifest_data["locales"][args.locale]["coverage_percent"] = round((translated_count / len(translations)) * 100, 2)
        with open(manifest_path, "w", encoding="utf-8") as f:
            json.dump(manifest_data, f, indent=2, ensure_ascii=False)

    # Update audit log
    audit_path = GOVERNANCE_DIR / "audit-log.json"
    if audit_path.exists():
        with open(audit_path, "r", encoding="utf-8") as f:
            audit_data = json.load(f)
        audit_data["entries"].append({
            "log_id": f"log-{len(audit_data['entries']) + 1:03d}",
            "timestamp": timestamp,
            "actor_id": args.reviewer or args.translator or "usr_cli_actor",
            "actor_role": "reviewer" if args.action == "approve" else "translator",
            "action": f"TRANSITION_{target_status}",
            "target_locale": args.locale,
            "description": f"Applied {applied_count} human translations to status '{target_status}' via apply CLI",
            "affected_keys_count": applied_count,
            "metadata": {"input_queue": str(args.input), "action": args.action}
        })
        audit_data["total_log_entries"] = len(audit_data["entries"])
        with open(audit_path, "w", encoding="utf-8") as f:
            json.dump(audit_data, f, indent=2, ensure_ascii=False)

    print(f"\nAPPLIED: Successfully applied {applied_count} human translations to {bundle_path}!")
    print(f"Remaining pending in queue: {len(remaining_pending)}")

if __name__ == "__main__":
    main()
