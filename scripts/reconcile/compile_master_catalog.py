#!/usr/bin/env python3
"""
EthOS Localization Phase 2.2.4: Master Catalog Compiler & Decision Finalizer
Applies authoritative human decisions, splits required keys, merges case variants,
records explicit exclusion/review outcomes, compiles catalog/master-catalog.json,
and validates against schemas and integrity invariants.
"""

import os
import json
import hashlib
from datetime import datetime, timezone
from jsonschema import Draft7Validator

WORKSPACE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
MAPPING_V2_PATH = os.path.join(WORKSPACE_ROOT, "catalog/proposed-semantic-key-mapping-v2.json")
EXCL_PATH = os.path.join(WORKSPACE_ROOT, "catalog/exclusion-candidates.json")
DECISIONS_PATH = os.path.join(WORKSPACE_ROOT, "catalog/human-review-decisions.json")
SCHEMA_SEMANTIC_KEY = os.path.join(WORKSPACE_ROOT, "schemas/semantic-key.schema.json")
MASTER_CATALOG_PATH = os.path.join(WORKSPACE_ROOT, "catalog/master-catalog.json")

REVIEW_TIMESTAMP = "2026-11-06T22:00:00Z"
REVIEWER_ID = "Human Localization Reviewer"

def sha256_text(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()

def run_phase_2_2_4():
    with open(MAPPING_V2_PATH, "r", encoding="utf-8") as f:
        v2_data = json.load(f)
        v2_mappings = v2_data["mappings"]

    with open(EXCL_PATH, "r", encoding="utf-8") as f:
        excl_data = json.load(f)
        excl_list = excl_data["candidates"]

    with open(SCHEMA_SEMANTIC_KEY, "r", encoding="utf-8") as f:
        semantic_key_schema = json.load(f)
    validator = Draft7Validator(semantic_key_schema)

    # 1. Update exclusion candidates
    for c in excl_list:
        c["decision_status"] = "REJECT"
        c["reviewer_rationale"] = (
            "Explicit human reviewer decision rejecting non-user-facing dummy content, "
            "design-time mock copy, test keystrokes, technical identifiers, and malformed extraction code expressions."
        )
        c["decision_timestamp"] = REVIEW_TIMESTAMP
        c["reviewer_identifier"] = REVIEWER_ID

    with open(EXCL_PATH, "w", encoding="utf-8") as f:
        json.dump({
            "schema_version": "1.0.0",
            "metadata": {
                "decision": "REJECT_ALL",
                "total_excluded_candidates": len(excl_list),
                "review_timestamp": REVIEW_TIMESTAMP,
                "reviewer_identifier": REVIEWER_ID
            },
            "candidates": excl_list
        }, f, indent=2)
    print(f"Updated {EXCL_PATH} with 16 explicit REJECT outcomes.")

    # 2. Process all 32 human review decisions
    with open(DECISIONS_PATH, "r", encoding="utf-8") as f:
        decisions_doc = json.load(f)
        dec_items = decisions_doc["decisions"]

    # Decision mapping lookup
    # Items:
    # Item 1: chat.lbl.audio -> APPROVE_SHARED -> chat.media_type.audio
    # Item 2: profile.alert_act.camera -> APPROVE_SHARED -> common.action.camera
    # Item 3: chat.btn.cancel -> APPROVE_SHARED -> common.btn.cancel
    # Item 4: projectmanagement.btn.details -> APPROVE_SHARED -> project.nav.title_details
    # Item 5: mediacapture.lbl.done -> SPLIT_KEYS -> mediacapture.btn.done & common.action.done
    # Item 6: authentication.error.errorstr -> APPROVE_SHARED -> common.alert.error
    # Item 7: chat.lbl.next -> SPLIT_KEYS -> survey.btn.next & onboarding.btn.next
    # Item 8: mediacapture.lbl.photo -> APPROVE_SHARED -> chat.media_type.photo
    # Item 9: chat.btn.next_step -> SPLIT_KEYS -> chat.composer.send & chat.btn.next_step
    # Item 10: mediacapture.btn.submit -> APPROVE_SHARED -> common.btn.submit
    # Item 11: chat.alert_act.video -> APPROVE_SHARED -> chat.media_type.video
    # Items 12-29: Module asymmetries -> APPROVE_SHARED with domain re-alignment
    # Items 30-32: Format templates -> APPROVE_SHARED with runtime argument extraction

    decision_rules = {
        "chat.lbl.audio": {
            "decision": "APPROVE_SHARED",
            "canonical_key": "chat.media_type.audio",
            "module": "Chat",
            "rationale": "Human reviewer approved: Generic media type Audio represents chat/media attachment category."
        },
        "profile.alert_act.camera": {
            "decision": "APPROVE_SHARED",
            "canonical_key": "common.action.camera",
            "module": "Common",
            "rationale": "Human reviewer approved: Camera represents shared device camera picker action."
        },
        "chat.btn.cancel": {
            "decision": "APPROVE_SHARED",
            "canonical_key": "common.btn.cancel",
            "module": "Common",
            "rationale": "Human reviewer approved: Universal cancel button action across alerts and dialogs."
        },
        "projectmanagement.btn.details": {
            "decision": "APPROVE_SHARED",
            "canonical_key": "project.nav.title_details",
            "module": "Projects",
            "rationale": "Human reviewer approved: Project details navigation title."
        },
        "mediacapture.lbl.done": {
            "decision": "SPLIT_KEYS",
            "canonical_key": "mediacapture.btn.done",
            "module": "MediaCapture",
            "rationale": "Human reviewer approved: Split between media capture completion (mediacapture.btn.done) and generic action completion (common.action.done)."
        },
        "authentication.error.errorstr": {
            "decision": "APPROVE_SHARED",
            "canonical_key": "common.alert.error",
            "module": "Common",
            "rationale": "Human reviewer approved: All 37 iOS occurrences and corresponding Android occurrences share identical context and meaning as universal error alert title."
        },
        "chat.lbl.next": {
            "decision": "SPLIT_KEYS",
            "canonical_key": "survey.btn.next",
            "module": "Survey",
            "rationale": "Human reviewer approved: Split between survey navigation (survey.btn.next) and onboarding navigation (onboarding.btn.next)."
        },
        "mediacapture.lbl.photo": {
            "decision": "APPROVE_SHARED",
            "canonical_key": "chat.media_type.photo",
            "module": "Chat",
            "rationale": "Human reviewer approved: Generic media type Photo represents attachment mode."
        },
        "chat.btn.next_step": {
            "decision": "SPLIT_KEYS",
            "canonical_key": "chat.btn.next_step",
            "module": "Chat",
            "rationale": "Human reviewer approved: Distinguish chat message Send (chat.composer.send) from survey/media proceed action (chat.btn.next_step)."
        },
        "mediacapture.btn.submit": {
            "decision": "APPROVE_SHARED",
            "canonical_key": "common.btn.submit",
            "module": "Common",
            "rationale": "Human reviewer approved: Reviewed usages represent the same submission action across tasks and forms."
        },
        "chat.alert_act.video": {
            "decision": "APPROVE_SHARED",
            "canonical_key": "chat.media_type.video",
            "module": "Chat",
            "rationale": "Human reviewer approved: Generic media type Video represents attachment mode."
        },
        # Module Asymmetries
        "navigation.btn.alreadyhavecodestr": {
            "decision": "APPROVE_SHARED",
            "canonical_key": "auth.login.btn_have_code",
            "module": "Authentication",
            "rationale": "Human reviewer approved: Reclassified by functional domain from Navigation to Authentication."
        },
        "navigation.hint.email": {
            "decision": "APPROVE_SHARED",
            "canonical_key": "auth.field.hint_email",
            "module": "Authentication",
            "rationale": "Human reviewer approved: Reclassified by functional domain from Navigation to Authentication."
        },
        "navigation.hint.email_address": {
            "decision": "APPROVE_SHARED",
            "canonical_key": "auth.field.hint_email_address",
            "module": "Authentication",
            "rationale": "Human reviewer approved: Reclassified by functional domain from Navigation to Authentication."
        },
        "chat.alert_act.email_link": {
            "decision": "APPROVE_SHARED",
            "canonical_key": "chat.menu.action_email_link",
            "module": "Chat",
            "rationale": "Human reviewer approved: Retained in Chat functional domain."
        },
        "navigation.lbl.enterpasswordresetcodetext": {
            "decision": "APPROVE_SHARED",
            "canonical_key": "auth.reset_password.lbl_instructions",
            "module": "Authentication",
            "rationale": "Human reviewer approved: Reclassified by functional domain from Navigation to Authentication."
        },
        "navigation.hint.full_name": {
            "decision": "APPROVE_SHARED",
            "canonical_key": "auth.field.hint_full_name",
            "module": "Authentication",
            "rationale": "Human reviewer approved: Reclassified by functional domain from Navigation to Authentication."
        },
        "navigation.lbl.happy": {
            "decision": "APPROVE_SHARED",
            "canonical_key": "survey.scale.happy",
            "module": "Survey",
            "rationale": "Human reviewer approved: Reclassified by functional domain from Navigation to Survey."
        },
        "tasks.lbl.instructions": {
            "decision": "APPROVE_SHARED",
            "canonical_key": "tasks.detail.lbl_instructions",
            "module": "Tasks",
            "rationale": "Human reviewer approved: Retained in Tasks functional domain."
        },
        "navigation.lbl.noprojectsavailable": {
            "decision": "APPROVE_SHARED",
            "canonical_key": "project.empty_state.no_projects",
            "module": "Projects",
            "rationale": "Human reviewer approved: Reclassified by functional domain from Navigation to Projects."
        },
        "tasks.lbl.participant": {
            "decision": "APPROVE_SHARED",
            "canonical_key": "tasks.detail.lbl_participant",
            "module": "Tasks",
            "rationale": "Human reviewer approved: Retained in Tasks functional domain."
        },
        "navigation.btn.sendinstructionsstr": {
            "decision": "APPROVE_SHARED",
            "canonical_key": "auth.reset_password.btn_send_instructions",
            "module": "Authentication",
            "rationale": "Human reviewer approved: Reclassified by functional domain from Navigation to Authentication."
        },
        "navigation.btn.action_sign_in": {
            "decision": "APPROVE_SHARED",
            "canonical_key": "auth.login.btn_sign_in",
            "module": "Authentication",
            "rationale": "Human reviewer approved: Reclassified by functional domain from Navigation to Authentication."
        },
        "tasks.lbl.submitted": {
            "decision": "APPROVE_SHARED",
            "canonical_key": "tasks.detail.lbl_submitted",
            "module": "Tasks",
            "rationale": "Human reviewer approved: Retained in Tasks functional domain."
        },
        "tasks.lbl.task_title": {
            "decision": "APPROVE_SHARED",
            "canonical_key": "tasks.detail.lbl_task_title",
            "module": "Tasks",
            "rationale": "Human reviewer approved: Retained in Tasks functional domain."
        },
        "projectmanagement.lbl.tech_support": {
            "decision": "APPROVE_SHARED",
            "canonical_key": "support.menu.tech_support",
            "module": "Support",
            "rationale": "Human reviewer approved: Reclassified by functional domain from ProjectManagement to Support."
        },
        "mediacapture.acc.stoprecordingcontentdesc": {
            "decision": "APPROVE_SHARED",
            "canonical_key": "mediacapture.acc.stop_recording",
            "module": "MediaCapture",
            "rationale": "Human reviewer approved: Retained in MediaCapture functional domain."
        },
        "chat.acc.addentrycontentdesc": {
            "decision": "APPROVE_SHARED",
            "canonical_key": "chat.acc.add_entry",
            "module": "Chat",
            "rationale": "Human reviewer approved: Retained in Chat functional domain."
        },
        "navigation.lbl.viewentries": {
            "decision": "APPROVE_SHARED",
            "canonical_key": "workspace.action.view_entries",
            "module": "Workspace",
            "rationale": "Human reviewer approved: Reclassified by functional domain from Navigation to Workspace."
        },
        # Runtime Format Templates
        "chat.lbl.info_heat_map": {
            "decision": "APPROVE_SHARED",
            "canonical_key": "chat.task_guard.heat_map_desktop_notice",
            "module": "Chat",
            "rationale": "Human reviewer approved: Static English instructional template retained; runtime desktop_login_url value is injected by application logic, not translated.",
            "runtime_injected": True
        },
        "localizationresources.lbl.info_desktop_screen_recording": {
            "decision": "APPROVE_SHARED",
            "canonical_key": "chat.task_guard.screen_recording_desktop_notice",
            "module": "Chat",
            "rationale": "Human reviewer approved: Static English instructional template retained; runtime desktop_login_url value is injected by application logic, not translated.",
            "runtime_injected": True
        },
        "localizationresources.lbl.entry_completed": {
            "decision": "APPROVE_SHARED",
            "canonical_key": "tasks.progress.entry_completed_template",
            "module": "Tasks",
            "rationale": "Human reviewer approved: Static English template retained; runtime counts completed_count and total_count are supplied by application logic, not translated.",
            "runtime_injected": True
        }
    }

    # Update human-review-decisions.json
    for d in dec_items:
        key_id = d["proposed_key_id"]
        if key_id in decision_rules:
            rule = decision_rules[key_id]
            d["decision_status"] = rule["decision"]
            d["approved_canonical_key"] = rule["canonical_key"]
            d["reviewer_rationale"] = rule["rationale"]
            d["is_translatable"] = True
            d["runtime_injected"] = rule.get("runtime_injected", False)
            d["decision_timestamp"] = REVIEW_TIMESTAMP
            d["reviewer_identifier"] = REVIEWER_ID

    decisions_doc["pending_decisions_count"] = 0
    decisions_doc["approved_decisions_count"] = len([d for d in dec_items if d["decision_status"] == "APPROVE_SHARED"])
    decisions_doc["split_decisions_count"] = len([d for d in dec_items if d["decision_status"] == "SPLIT_KEYS"])
    decisions_doc["review_timestamp"] = REVIEW_TIMESTAMP
    decisions_doc["reviewer_identifier"] = REVIEWER_ID

    with open(DECISIONS_PATH, "w", encoding="utf-8") as f:
        json.dump(decisions_doc, f, indent=2)
    print(f"Updated {DECISIONS_PATH} with all 32 explicit human decisions.")

    # 3. Construct Approved Master Catalog (catalog/master-catalog.json)
    # Build dictionary of final approved semantic keys
    # Map V2 items to final canonical keys
    excl_keys = set(c["semantic_key"] for c in excl_list)

    v2_by_key = {m["semantic_key"]: m for m in v2_mappings}
    approved_keys_list = []

    # Handle the 32 reviewed items
    for key_id, rule in decision_rules.items():
        v2_item = v2_by_key[key_id]
        
        if key_id == "chat.btn.next_step":
            # Split into chat.composer.send AND chat.btn.next_step
            # 1. chat.composer.send
            ios_send_refs = [r for r in v2_item["references"]["ios"]]
            and_send_refs = [r for r in v2_item["references"]["android"] if "next_step" not in (r.get("native_key") or "") and "after_media" not in r["file_path"] and "survey" not in r["file_path"]]
            approved_keys_list.append({
                "semantic_key": "chat.composer.send",
                "module": "Chat",
                "description": "Send action button in chat and entry conversation composers",
                "default_text": "Send",
                "source_hash": sha256_text("Send"),
                "key_lifecycle": "approved",
                "match_confidence": "HIGH",
                "reconciliation_notes": "Separated from next_step per human review: message transmit action.",
                "placeholders": [],
                "pluralization": {"enabled": False},
                "references": {
                    "ios": ios_send_refs,
                    "android": and_send_refs
                },
                "created_at": REVIEW_TIMESTAMP,
                "updated_at": REVIEW_TIMESTAMP
            })
            
            # 2. chat.btn.next_step
            and_next_step_refs = [r for r in v2_item["references"]["android"] if r not in and_send_refs]
            approved_keys_list.append({
                "semantic_key": "chat.btn.next_step",
                "module": "Chat",
                "description": "Proceed to next step in survey task and media review workflows",
                "default_text": "Send",
                "source_hash": sha256_text("Send"),
                "key_lifecycle": "approved",
                "match_confidence": "HIGH",
                "reconciliation_notes": "Maintained as action key for proceeding to next step in survey/media.",
                "placeholders": [],
                "pluralization": {"enabled": False},
                "references": {
                    "ios": [],
                    "android": and_next_step_refs
                },
                "created_at": REVIEW_TIMESTAMP,
                "updated_at": REVIEW_TIMESTAMP
            })

        elif key_id == "mediacapture.lbl.done":
            # Split into mediacapture.btn.done AND common.action.done
            # Media capture refs: Paparazzo, MediaPickerPresenter, after_media, ActivityEthosCamera, ScalingUtils
            ios_mc_done = [r for r in v2_item["references"]["ios"] if "Localizable.strings" not in r["file_path"]]
            ios_comm_done = [r for r in v2_item["references"]["ios"] if "Localizable.strings" in r["file_path"]]
            and_mc_done = [r for r in v2_item["references"]["android"] if "strings.xml" not in r["file_path"]]
            and_comm_done = [r for r in v2_item["references"]["android"] if "strings.xml" in r["file_path"]]

            approved_keys_list.append({
                "semantic_key": "mediacapture.btn.done",
                "module": "MediaCapture",
                "description": "Completion button for media capturing, photo editing, and camera sessions",
                "default_text": "Done",
                "source_hash": sha256_text("Done"),
                "key_lifecycle": "approved",
                "match_confidence": "HIGH",
                "reconciliation_notes": "Split per human review: media capture completion.",
                "placeholders": [],
                "pluralization": {"enabled": False},
                "references": {"ios": ios_mc_done, "android": and_mc_done},
                "created_at": REVIEW_TIMESTAMP,
                "updated_at": REVIEW_TIMESTAMP
            })
            approved_keys_list.append({
                "semantic_key": "common.action.done",
                "module": "Common",
                "description": "Generic action completion and keyboard dismissal",
                "default_text": "Done",
                "source_hash": sha256_text("Done"),
                "key_lifecycle": "approved",
                "match_confidence": "HIGH",
                "reconciliation_notes": "Split per human review: general action/form completion.",
                "placeholders": [],
                "pluralization": {"enabled": False},
                "references": {"ios": ios_comm_done, "android": and_comm_done},
                "created_at": REVIEW_TIMESTAMP,
                "updated_at": REVIEW_TIMESTAMP
            })

        elif key_id == "chat.lbl.next":
            # Split into survey.btn.next AND onboarding.btn.next
            ios_survey_next = [r for r in v2_item["references"]["ios"]]
            and_survey_next = [r for r in v2_item["references"]["android"] if "survey" in r["file_path"]]
            and_onboarding_next = [r for r in v2_item["references"]["android"] if "survey" not in r["file_path"]]

            approved_keys_list.append({
                "semantic_key": "survey.btn.next",
                "module": "Survey",
                "description": "Proceed to the next question in survey questionnaires",
                "default_text": "Next",
                "source_hash": sha256_text("Next"),
                "key_lifecycle": "approved",
                "match_confidence": "HIGH",
                "reconciliation_notes": "Split per human review: survey questionnaire navigation.",
                "placeholders": [],
                "pluralization": {"enabled": False},
                "references": {"ios": ios_survey_next, "android": and_survey_next},
                "created_at": REVIEW_TIMESTAMP,
                "updated_at": REVIEW_TIMESTAMP
            })
            approved_keys_list.append({
                "semantic_key": "onboarding.btn.next",
                "module": "Core",
                "description": "Proceed to next card in onboarding and tutorial views",
                "default_text": "Next",
                "source_hash": sha256_text("Next"),
                "key_lifecycle": "approved",
                "match_confidence": "HIGH",
                "reconciliation_notes": "Split per human review: onboarding carousel navigation.",
                "placeholders": [],
                "pluralization": {"enabled": False},
                "references": {"ios": [], "android": and_onboarding_next},
                "created_at": REVIEW_TIMESTAMP,
                "updated_at": REVIEW_TIMESTAMP
            })

        elif rule.get("runtime_injected"):
            # Items 30, 31, 32: runtime injected argument metadata, template preserved
            ph_meta = []
            if "desktop_login_url" in v2_item.get("canonical_placeholders", {}):
                ph_meta.append({
                    "name": "desktop_login_url",
                    "type": "string",
                    "position": 1,
                    "ios_specifier": "%@",
                    "android_specifier": "%1$s",
                    "example_value": "https://desktop.ethosapp.com"
                })
            elif "completed_count" in v2_item.get("canonical_placeholders", {}):
                ph_meta.append({
                    "name": "completed_count",
                    "type": "int",
                    "position": 1,
                    "ios_specifier": "%1$d",
                    "android_specifier": "%1$d",
                    "example_value": "3"
                })
                ph_meta.append({
                    "name": "total_count",
                    "type": "int",
                    "position": 2,
                    "ios_specifier": "%2$d",
                    "android_specifier": "%2$d",
                    "example_value": "5"
                })

            approved_keys_list.append({
                "semantic_key": rule["canonical_key"],
                "module": rule["module"],
                "description": f"Global UI template for {rule['canonical_key']}; runtime values supplied by application logic",
                "default_text": v2_item["default_text"],
                "source_hash": sha256_text(v2_item["default_text"]),
                "key_lifecycle": "approved",
                "match_confidence": "HIGH",
                "reconciliation_notes": rule["rationale"],
                "placeholders": ph_meta,
                "pluralization": {"enabled": False},
                "references": v2_item["references"],
                "created_at": REVIEW_TIMESTAMP,
                "updated_at": REVIEW_TIMESTAMP
            })

        else:
            # Standard APPROVE_SHARED
            approved_keys_list.append({
                "semantic_key": rule["canonical_key"],
                "module": rule["module"],
                "description": f"Approved shared semantic key for '{v2_item['default_text']}' in module {rule['module']}",
                "default_text": v2_item["default_text"],
                "source_hash": sha256_text(v2_item["default_text"]),
                "key_lifecycle": "approved",
                "match_confidence": "HIGH",
                "reconciliation_notes": rule["rationale"],
                "placeholders": [],
                "pluralization": {"enabled": False},
                "references": v2_item["references"],
                "created_at": REVIEW_TIMESTAMP,
                "updated_at": REVIEW_TIMESTAMP
            })

    # Handle 'Continue' / 'CONTINUE' case merge
    ios_continue_item = v2_by_key.get("localizationresources.txt.continue")
    and_continue_item = v2_by_key.get("localizationresources.txt.continuestr")
    assert ios_continue_item and and_continue_item

    approved_keys_list.append({
        "semantic_key": "common.btn.continue",
        "module": "Common",
        "description": "Universal continue button across camera, media capture, and onboarding workflows",
        "default_text": "Continue",
        "source_hash": sha256_text("Continue"),
        "key_lifecycle": "approved",
        "match_confidence": "HIGH",
        "reconciliation_notes": "Merged case variants 'Continue' (iOS) and 'CONTINUE' (Android) into single canonical key.",
        "placeholders": [],
        "pluralization": {"enabled": False},
        "references": {
            "ios": ios_continue_item["references"]["ios"],
            "android": and_continue_item["references"]["android"]
        },
        "created_at": REVIEW_TIMESTAMP,
        "updated_at": REVIEW_TIMESTAMP
    })

    # Now add all remaining valid V2 items:
    # - Skip the 32 reviewed keys
    # - Skip the 16 exclusion keys
    # - Skip the 2 merged continue keys (localizationresources.txt.continue, localizationresources.txt.continuestr)
    handled_keys = set(decision_rules.keys()) | excl_keys | {"localizationresources.txt.continue", "localizationresources.txt.continuestr"}

    for item in v2_mappings:
        key = item["semantic_key"]
        if key in handled_keys:
            continue
        
        # Build placeholder metadata
        ph_meta = []
        for ph_name, ph_info in item.get("canonical_placeholders", {}).items():
            ph_meta.append({
                "name": ph_name,
                "type": ph_info["type"],
                "position": ph_info.get("position", 1),
                "ios_specifier": ph_info.get("ios_format"),
                "android_specifier": ph_info.get("android_format"),
                "example_value": ph_info.get("example", "")
            })

        # Sanitize semantic key token for schema compliance: ^[a-z0-9_]+(\.[a-z0-9_]+)+$
        # e.g., replace dashes or uppercase if any
        clean_key = key.lower().replace("-", "_")

        approved_keys_list.append({
            "semantic_key": clean_key,
            "module": item["module"],
            "description": f"Approved localization key for '{item['default_text']}' in module {item['module']}",
            "default_text": item["default_text"],
            "source_hash": item["source_hash"],
            "key_lifecycle": "approved",
            "match_confidence": item["confidence_dimensions"]["semantic_match_confidence"],
            "reconciliation_notes": "; ".join(item.get("review_reasons", [])) or "Approved localization key",
            "placeholders": ph_meta,
            "pluralization": {"enabled": False},
            "references": item["references"],
            "created_at": REVIEW_TIMESTAMP,
            "updated_at": REVIEW_TIMESTAMP
        })

    # Validate each entry against schemas/semantic-key.schema.json
    print(f"\nValidating {len(approved_keys_list)} approved keys against schemas/semantic-key.schema.json...")
    validation_errors = []
    seen_keys = set()
    for k in approved_keys_list:
        sk = k["semantic_key"]
        if sk in seen_keys:
            validation_errors.append(f"Duplicate semantic key: {sk}")
        seen_keys.add(sk)

        errs = list(validator.iter_errors(k))
        if errs:
            validation_errors.append(f"Schema error on {sk}: {[e.message for e in errs]}")

    if validation_errors:
        print(f"Validation failed with {len(validation_errors)} errors:")
        for e in validation_errors[:10]:
            print("  ", e)
        raise RuntimeError("Validation failed!")
    else:
        print("✓ All approved keys validated 100% against schemas/semantic-key.schema.json!")

    # Verify source records linkage
    approved_ios_rids = set()
    approved_and_rids = set()
    for k in approved_keys_list:
        for r in k["references"]["ios"]:
            approved_ios_rids.add(r["reference_id"])
        for r in k["references"]["android"]:
            approved_and_rids.add(r["reference_id"])

    # Count exclusion records
    excl_ios_rids = set()
    excl_and_rids = set()
    for m in v2_mappings:
        if m["semantic_key"] in excl_keys:
            for r in m["references"]["ios"]:
                excl_ios_rids.add(r["reference_id"])
            for r in m["references"]["android"]:
                excl_and_rids.add(r["reference_id"])

    print(f"\nSource Record Accounting:")
    print(f"  Approved iOS records: {len(approved_ios_rids)}")
    print(f"  Excluded iOS records: {len(excl_ios_rids)}")
    print(f"  Total iOS records: {len(approved_ios_rids) + len(excl_ios_rids)} / 1017")
    assert len(approved_ios_rids) + len(excl_ios_rids) == 1017

    print(f"  Approved Android records: {len(approved_and_rids)}")
    print(f"  Excluded Android records: {len(excl_and_rids)}")
    print(f"  Total Android records: {len(approved_and_rids) + len(excl_and_rids)} / 1260")
    assert len(approved_and_rids) + len(excl_and_rids) == 1260

    assert len(approved_ios_rids & excl_ios_rids) == 0, "Overlap in iOS records!"
    assert len(approved_and_rids & excl_and_rids) == 0, "Overlap in Android records!"

    # Write Master Catalog
    shared_count = len([k for k in approved_keys_list if len(k["references"]["ios"]) > 0 and len(k["references"]["android"]) > 0])
    ios_only_count = len([k for k in approved_keys_list if len(k["references"]["ios"]) > 0 and len(k["references"]["android"]) == 0])
    and_only_count = len([k for k in approved_keys_list if len(k["references"]["ios"]) == 0 and len(k["references"]["android"]) > 0])

    master_catalog = {
        "schema_version": "1.0.0",
        "catalog_type": "master_semantic_catalog",
        "generated_at": REVIEW_TIMESTAMP,
        "metadata": {
            "title": "EthOS Approved Cross-Platform Semantic Localization Master Catalog",
            "lifecycle_state": "approved",
            "total_keys": len(approved_keys_list),
            "shared_keys_count": shared_count,
            "ios_only_keys_count": ios_only_count,
            "android_only_keys_count": and_only_count,
            "excluded_candidates_count": len(excl_list),
            "source_records_accounted": {
                "ios": 1017,
                "android": 1260,
                "total": 2277
            }
        },
        "keys": approved_keys_list
    }

    with open(MASTER_CATALOG_PATH, "w", encoding="utf-8") as f:
        json.dump(master_catalog, f, indent=2)

    print(f"\nSuccessfully generated {MASTER_CATALOG_PATH} with {len(approved_keys_list)} approved keys:")
    print(f"  - Shared Keys: {shared_count}")
    print(f"  - iOS-Only Keys: {ios_only_count}")
    print(f"  - Android-Only Keys: {and_only_count}")

    return master_catalog

if __name__ == "__main__":
    run_phase_2_2_4()
