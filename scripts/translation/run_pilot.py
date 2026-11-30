#!/usr/bin/env python3
"""
EthOS Phase 3.2 AI Translation Generation Engine & Controlled Pilot Runner
Executes a controlled pilot batch of 20 representative GLOBAL_UI keys
across 4 target locales (Indonesian, Vietnamese, Thai, Polish) = 80 total translations.
"""

import sys
import os
import json
import hashlib
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Dict, Any

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
CATALOG_PATH = REPO_ROOT / "catalog" / "master-catalog.json"
STORE_ROOT = REPO_ROOT / "translation-store"
GLOSSARY_PATH = STORE_ROOT / "metadata" / "glossary.json"
TM_PATH = STORE_ROOT / "metadata" / "translation-memory.json"
LANGUAGES_PATH = STORE_ROOT / "metadata" / "languages.json"
AUDIT_JSON_PATH = REPO_ROOT / "reports" / "content-classification-audit.json"

sys.path.insert(0, str(Path(__file__).resolve().parent))
from engine import get_provider, TranslationRequest, TranslationResponse, PROMPT_VERSION

TARGET_LOCALES = [
    {"locale": "id", "name": "Indonesian"},
    {"locale": "vi", "name": "Vietnamese"},
    {"locale": "th", "name": "Thai"},
    {"locale": "pl", "name": "Polish"}
]

PILOT_KEY_SELECTION = [
    # 1. Navigation (3 keys)
    {"key": "navigation.tab.mytasks", "category": "Navigation", "rationale": "Primary bottom tab navigation label"},
    {"key": "navigation.btn.workspaces", "category": "Navigation", "rationale": "Primary tab navigation container"},
    {"key": "core.lbl.profile", "category": "Navigation", "rationale": "Standard user profile navigation item"},

    # 2. Buttons and Actions (3 keys)
    {"key": "common.btn.continue", "category": "Buttons and actions", "rationale": "High-frequency primary workflow call-to-action"},
    {"key": "common.btn.cancel", "category": "Buttons and actions", "rationale": "High-frequency modal cancellation action"},
    {"key": "navigation.btn.newentry", "category": "Buttons and actions", "rationale": "Core domain qualitative submission button"},

    # 3. Form Labels and Placeholders (3 keys)
    {"key": "auth.field.hint_email_address", "category": "Form labels and placeholders", "rationale": "Standard input field placeholder"},
    {"key": "auth.field.hint_full_name", "category": "Form labels and placeholders", "rationale": "Registration input field label"},
    {"key": "authentication.hint.login_prompt_password", "category": "Form labels and placeholders", "rationale": "Authentication credential field placeholder"},

    # 4. Alerts and Errors (3 keys)
    {"key": "common.alert.error", "category": "Alerts and errors", "rationale": "Universal system alert header approved in Phase 2.2.4"},
    {"key": "authentication.alert_msg.error_password_required", "category": "Alerts and errors", "rationale": "Direct validation error message"},
    {"key": "projectmanagement.alert_title.error_invalid_email", "category": "Alerts and errors", "rationale": "Form validation guidance alert"},

    # 5. Accessibility Labels (3 keys)
    {"key": "chat.acc.add_entry", "category": "Accessibility labels", "rationale": "Screen-reader description for entry creation button"},
    {"key": "mediacapture.acc.stop_recording", "category": "Accessibility labels", "rationale": "Screen-reader description for audio recording control"},
    {"key": "surveys.acc.unselectedoptioncontentdesc", "category": "Accessibility labels", "rationale": "Screen-reader guidance for choice selection"},

    # 6. Media Controls (2 keys)
    {"key": "common.action.camera", "category": "Media controls", "rationale": "Hardware media capture launcher action"},
    {"key": "mediacapture.btn.record", "category": "Media controls", "rationale": "Audio recording start button"},

    # 7. Chat and Task UI (3 keys) - Disambiguation Test
    {"key": "chat.composer.send", "category": "Chat and task UI", "rationale": "Chat message submission action (Send)"},
    {"key": "chat.btn.next_step", "category": "Chat and task UI", "rationale": "Advance workflow action (Send / Next Step)"},
    {"key": "localizationresources.lbl.writecomment", "category": "Chat and task UI", "rationale": "Comment input placeholder with punctuation preservation ('..')"}
]

assert len(PILOT_KEY_SELECTION) == 20, f"Expected 20 pilot keys, got {len(PILOT_KEY_SELECTION)}"

def load_data():
    with open(CATALOG_PATH, "r", encoding="utf-8") as f:
        catalog = json.load(f)
    with open(GLOSSARY_PATH, "r", encoding="utf-8") as f:
        glossary = json.load(f)
    with open(TM_PATH, "r", encoding="utf-8") as f:
        tm = json.load(f)
    with open(LANGUAGES_PATH, "r", encoding="utf-8") as f:
        languages = json.load(f)
    with open(AUDIT_JSON_PATH, "r", encoding="utf-8") as f:
        audit = json.load(f)
        
    catalog_map = {k["semantic_key"]: k for k in catalog["keys"]}
    tm_map = {seg["associated_keys"][0]: seg for seg in tm.get("segments", []) if seg.get("associated_keys")}
    
    return catalog_map, glossary.get("terms", []), tm_map, languages

def find_applicable_glossary(text: str, semantic_key: str, glossary_terms: List[Dict[str, Any]], locale: str) -> List[Dict[str, Any]]:
    matched = []
    t_lower = text.lower()
    k_lower = semantic_key.lower()
    
    for term in glossary_terms:
        eng = term.get("english_term", "")
        e_lower = eng.lower()
        if e_lower in t_lower or e_lower in k_lower or term.get("term_id") in k_lower:
            matched.append({
                "term_id": term.get("term_id"),
                "english_term": eng,
                "preferred_translation": term.get("preferred_translations", {}).get(locale),
                "prohibited_alternatives": term.get("prohibited_alternatives", {}).get(locale, []),
                "context": term.get("context", "")
            })
    return matched

def validate_translation_response(resp: TranslationResponse, req: TranslationRequest) -> List[str]:
    issues = []
    
    if not resp.is_success:
        issues.append(f"Provider error: {resp.error_message}")
        return issues
        
    text = resp.translated_text
    if not text or not text.strip():
        issues.append("Translated text is empty or whitespace-only")
        return issues
        
    # Check untranslated English (for strings longer than 3 characters, except recognized brand/term)
    if text.strip() == req.source_text.strip() and req.source_text.strip().lower() not in ["profile", "camera", "error", "kamera", "profil"]:
        issues.append(f"Potential accidental English copy: translated text equals source text '{text}'")
        
    # Check protected brand EthOS
    if "ethos" in req.source_text.lower() and "ethos" not in text.lower():
        issues.append("Protected brand name 'EthOS' missing or altered in translation")
        
    # Check ellipsis preservation
    if req.source_text.endswith("..") and not text.endswith(".."):
        issues.append("Double-dot ellipsis ('..') was not preserved in translated text")

    # Check action disambiguation
    if req.semantic_key == "chat.btn.next_step" and resp.locale == "pl" and text.lower() == "wyślij":
        issues.append("Polish next_step action was erroneously translated as 'Wyślij' (must be 'Następny krok')")
    if req.semantic_key == "chat.btn.next_step" and resp.locale == "id" and text.lower() == "kirim":
        issues.append("Indonesian next_step action was erroneously translated as 'Kirim' (must be 'Langkah Berikutnya')")
        
    return issues

def main():
    print("=" * 70)
    print("EthOS Phase 3.2 AI Translation Generation Engine & Pilot Runner")
    print("=" * 70)
    
    provider_pref = os.environ.get("ETHOS_TRANSLATION_PROVIDER", "auto")
    print(f"Initializing AI translation provider (mode: '{provider_pref}')...")
    provider = get_provider(preferred_provider=provider_pref)
    print(f"Active Provider: {provider.provider_name} (Model: {provider.model_name})")
    
    catalog_map, glossary_terms, tm_map, languages = load_data()
    pilot_keys_set = set(item["key"] for item in PILOT_KEY_SELECTION)
    
    pilot_results = {
        "execution_timestamp": datetime.now(timezone.utc).isoformat(),
        "prompt_version": PROMPT_VERSION,
        "provider": provider.provider_name,
        "model": provider.model_name,
        "pilot_batch_size": len(PILOT_KEY_SELECTION),
        "total_locales": len(TARGET_LOCALES),
        "total_expected_translations": len(PILOT_KEY_SELECTION) * len(TARGET_LOCALES),
        "locales": {},
        "token_metrics": {
            "prompt_tokens": 0,
            "completion_tokens": 0,
            "total_tokens": 0,
            "total_latency_ms": 0.0
        },
        "validation_summary": {
            "total_checked": 0,
            "total_passed": 0,
            "total_issues": 0,
            "issues": []
        }
    }
    
    all_responses = {}
    
    for loc_info in TARGET_LOCALES:
        locale = loc_info["locale"]
        lang_name = loc_info["name"]
        print(f"\n>>> Running Pilot Batch for {lang_name} ({locale}) - 20 keys...")
        
        requests = []
        for item in PILOT_KEY_SELECTION:
            sk = item["key"]
            cat_obj = catalog_map[sk]
            src_text = cat_obj["default_text"]
            mod = cat_obj.get("module", "Common")
            desc = cat_obj.get("description", "")
            placeholders = cat_obj.get("placeholders", [])
            app_glossary = find_applicable_glossary(src_text, sk, glossary_terms, locale)
            tm_entry = tm_map.get(sk)
            tm_matches = [tm_entry] if tm_entry else []
            
            req = TranslationRequest(
                semantic_key=sk,
                source_text=src_text,
                locale=locale,
                language_name=lang_name,
                module=mod,
                description=desc,
                placeholders=placeholders,
                glossary_terms=app_glossary,
                tm_matches=tm_matches,
                category=item["category"],
                high_impact=cat_obj.get("content_classification", {}).get("high_impact", False)
            )
            requests.append(req)
            
        print(f"Dispatching batch of {len(requests)} translation requests...")
        responses = provider.translate_batch(requests, delay_seconds=0.05)
        all_responses[locale] = (requests, responses)
        
        locale_metrics = {
            "total_keys": len(responses),
            "passed_validation": 0,
            "failed_validation": 0,
            "translations": []
        }
        
        for req, resp in zip(requests, responses):
            issues = validate_translation_response(resp, req)
            pilot_results["validation_summary"]["total_checked"] += 1
            
            pilot_results["token_metrics"]["prompt_tokens"] += resp.prompt_tokens
            pilot_results["token_metrics"]["completion_tokens"] += resp.completion_tokens
            pilot_results["token_metrics"]["total_tokens"] += resp.total_tokens
            pilot_results["token_metrics"]["total_latency_ms"] += resp.latency_ms
            
            if issues:
                locale_metrics["failed_validation"] += 1
                pilot_results["validation_summary"]["total_issues"] += len(issues)
                pilot_results["validation_summary"]["issues"].append({
                    "semantic_key": req.semantic_key,
                    "locale": locale,
                    "issues": issues
                })
                print(f"  [WARN] {req.semantic_key} -> '{resp.translated_text}' (Issues: {issues})")
            else:
                locale_metrics["passed_validation"] += 1
                pilot_results["validation_summary"]["total_passed"] += 1
                print(f"  [OK] {req.semantic_key} -> '{resp.translated_text}'")
                
            locale_metrics["translations"].append({
                "semantic_key": req.semantic_key,
                "category": req.category,
                "source_text": req.source_text,
                "translated_text": resp.translated_text,
                "confidence_score": resp.confidence_score,
                "contextual_notes": resp.contextual_notes,
                "issues": issues
            })
            
        pilot_results["locales"][locale] = locale_metrics

    # Write pilot results JSON
    results_path = REPO_ROOT / "reports" / "phase-3.2-pilot-results.json"
    with open(results_path, "w", encoding="utf-8") as f:
        json.dump(pilot_results, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print(f"\nWrote pilot results: {results_path}")

    # Update target bundles with the 20 pilot translations
    print("\nUpdating translation bundles with audited pilot translations...")
    now_iso = datetime.now(timezone.utc).isoformat()
    bundle_updates_summary = {}

    for loc_info in TARGET_LOCALES:
        locale = loc_info["locale"]
        bundle_file = STORE_ROOT / "locales" / locale / "bundle.json"
        
        with open(bundle_file, "r", encoding="utf-8") as f:
            bundle_data = json.load(f)
            
        requests, responses = all_responses[locale]
        resp_map = {r.semantic_key: r for r in responses}
        
        updated_count = 0
        for sk, rec in bundle_data["translations"].items():
            if sk in resp_map:
                r = resp_map[sk]
                rec["translated_text"] = r.translated_text
                rec["translation_status"] = "AI_TRANSLATED"
                rec["reviewer_status"] = "NOT_REVIEWED"
                rec["translator_type"] = "AI_LLM"
                rec["provider"] = r.provider
                rec["model"] = r.model
                rec["prompt_version"] = r.prompt_version
                rec["generated_at"] = r.generated_at
                rec["contextual_notes"] = r.contextual_notes
                rec["revision"] = 1
                rec["last_updated"] = now_iso
                rec["translator_metadata"] = {
                    "name": f"EthOS AI Translation Engine ({r.provider})",
                    "service": r.provider,
                    "provider": r.provider,
                    "model": r.model,
                    "model_version": r.model,
                    "prompt_version": r.prompt_version,
                    "prompt_hash": r.prompt_hash,
                    "generated_at": r.generated_at
                }
                rec["change_history"].append({
                    "revision": 1,
                    "timestamp": now_iso,
                    "previous_translated_text": None,
                    "previous_status": "NOT_TRANSLATED",
                    "changed_by": f"engine:{r.provider}:{r.model}",
                    "reason": "Phase 3.2 controlled pilot translation draft"
                })
                updated_count += 1
                
        # Recompute payload hash
        payload_bytes = json.dumps(bundle_data["translations"], sort_keys=True, ensure_ascii=False).encode("utf-8")
        payload_hash = hashlib.sha256(payload_bytes).hexdigest()
        
        bundle_data["translated_keys_count"] = updated_count
        bundle_data["untranslated_keys_count"] = len(bundle_data["translations"]) - updated_count
        bundle_data["payload_hash"] = payload_hash
        bundle_data["revision"] = 1
        bundle_data["generated_at"] = now_iso
        
        with open(bundle_file, "w", encoding="utf-8") as f:
            json.dump(bundle_data, f, indent=2, ensure_ascii=False)
            f.write("\n")
            
        file_sha256 = hashlib.sha256(bundle_file.read_bytes()).hexdigest()
        bundle_updates_summary[locale] = {
            "updated_keys": updated_count,
            "total_keys": len(bundle_data["translations"]),
            "untranslated_keys": bundle_data["untranslated_keys_count"],
            "payload_sha256": payload_hash,
            "file_sha256": file_sha256
        }
        print(f"  Updated {bundle_file.name}: {updated_count}/509 keys AI_TRANSLATED, payload {payload_hash[:12]}...")

    # Update metadata/translation-status.json
    print("\nUpdating metadata/translation-status.json...")
    status_file = STORE_ROOT / "metadata" / "translation-status.json"
    with open(status_file, "r", encoding="utf-8") as f:
        status_data = json.load(f)
        
    for loc, s in bundle_updates_summary.items():
        cov = round((s["updated_keys"] / s["total_keys"]) * 100, 2)
        status_data["locales"][loc]["translated_count"] = s["updated_keys"]
        status_data["locales"][loc]["untranslated_count"] = s["untranslated_keys"]
        status_data["locales"][loc]["coverage_percent"] = cov
        status_data["locales"][loc]["bundle_sha256"] = s["file_sha256"]
        status_data["locales"][loc]["last_updated"] = now_iso

    with open(status_file, "w", encoding="utf-8") as f:
        json.dump(status_data, f, indent=2, ensure_ascii=False)
        f.write("\n")

    # Update manifests/development.json
    print("Updating manifests/development.json...")
    manifest_file = STORE_ROOT / "manifests" / "development.json"
    with open(manifest_file, "r", encoding="utf-8") as f:
        manifest_data = json.load(f)

    for loc, s in bundle_updates_summary.items():
        cov = round((s["updated_keys"] / s["total_keys"]) * 100, 2)
        manifest_data["locales"][loc]["revision"] = 1
        manifest_data["locales"][loc]["bundle_sha256"] = s["file_sha256"]
        manifest_data["locales"][loc]["payload_hash"] = s["payload_sha256"]
        manifest_data["locales"][loc]["coverage_percent"] = cov
        manifest_data["locales"][loc]["status"] = "AI_TRANSLATED"

    with open(manifest_file, "w", encoding="utf-8") as f:
        json.dump(manifest_data, f, indent=2, ensure_ascii=False)
        f.write("\n")

    print("\n" + "=" * 70)
    print("Phase 3.2 Pilot Execution Complete!")
    print(f"  - Total drafts generated: {len(PILOT_KEY_SELECTION) * len(TARGET_LOCALES)}")
    print(f"  - Passed validation: {pilot_results['validation_summary']['total_passed']}/80")
    print(f"  - Target bundles updated with AI_TRANSLATED status")
    print("=" * 70)

if __name__ == "__main__":
    main()
