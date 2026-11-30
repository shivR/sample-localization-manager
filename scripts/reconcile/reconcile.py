#!/usr/bin/env python3
"""
EthOS Cross-Platform Localization Reconciliation Engine
Analyzes ingested iOS and Android string inventories to identify exact matches,
semantic candidates, platform-specific strings, duplicate candidate groups,
placeholder differences, and contextual ambiguities.
"""

import os
import json
import re
import csv
import hashlib
from collections import defaultdict, Counter

WORKSPACE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
IOS_INVENTORY_PATH = os.path.join(WORKSPACE_ROOT, "source/ios/ios-string-inventory.json")
AND_INVENTORY_PATH = os.path.join(WORKSPACE_ROOT, "source/android/android-string-inventory.json")

def sha256_text(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()

def normalize_text(text):
    if not text:
        return ""
    # Normalize whitespace
    return " ".join(text.strip().split())

def extract_and_normalize_placeholders(text):
    """
    Normalizes iOS and Android placeholders to a generic {placeholder_N} representation.
    Returns (normalized_template, placeholders_list).
    """
    if not text:
        return "", []
    
    placeholders = []
    
    # 1. Swift string interpolation: \(...)
    def replace_swift_interp(m):
        idx = len(placeholders) + 1
        raw = m.group(0)
        placeholders.append({
            "index": idx,
            "type": "string",
            "ios_specifier": raw,
            "android_specifier": f"%{idx}$s"
        })
        return f"{{var_{idx}}}"
    
    t = re.sub(r'\\\([^)]*\)', replace_swift_interp, text)
    
    # 2. Positional format specifiers: %1$@, %2$s, %1$d, etc.
    def replace_positional(m):
        pos = int(m.group(1))
        spec = m.group(2)
        type_map = {'@': 'string', 's': 'string', 'd': 'int', 'ld': 'int', 'f': 'float'}
        placeholders.append({
            "index": pos,
            "type": type_map.get(spec, 'string'),
            "ios_specifier": f"%{pos}$@" if spec in ['@', 's'] else f"%{pos}${spec}",
            "android_specifier": f"%{pos}$s" if spec in ['@', 's'] else f"%{pos}${spec}"
        })
        return f"{{var_{pos}}}"
    
    t = re.sub(r'%(\d+)\$([@sdf]|ld)', replace_positional, t)
    
    # 3. Non-positional format specifiers: %@, %s, %d, %ld, %f
    def replace_standard(m):
        idx = len(placeholders) + 1
        spec = m.group(1)
        type_map = {'@': 'string', 's': 'string', 'd': 'int', 'ld': 'int', 'f': 'float'}
        placeholders.append({
            "index": idx,
            "type": type_map.get(spec, 'string'),
            "ios_specifier": "%@" if spec in ['@', 's'] else f"%{spec}",
            "android_specifier": "%s" if spec in ['@', 's'] else f"%{spec}"
        })
        return f"{{var_{idx}}}"
        
    t = re.sub(r'%([@sdf]|ld)', replace_standard, t)
    
    return " ".join(t.strip().split()), placeholders

def sanitize_key_token(token):
    token = re.sub(r'[^a-zA-Z0-9_]+', '_', token).strip('_').lower()
    return token or "item"

def generate_canonical_key(module, usage, text, existing_key=None):
    mod_clean = sanitize_key_token(module)
    
    # Prefix based on usage
    usage_prefixes = {
        "button_title": "btn",
        "label_text": "lbl",
        "accessibility_label": "acc",
        "accessibility_value": "acc_val",
        "screen_title": "title",
        "alert_title": "alert_title",
        "alert_message": "alert_msg",
        "alert_action": "alert_act",
        "dialog_message": "dialog_msg",
        "error_message": "error",
        "field_placeholder": "hint",
        "menu_item": "menu",
        "loading_status": "loading",
        "permission_description": "perm",
        "tab_title": "tab",
        "empty_state": "empty",
        "status_label": "status",
        "resource_entry": "txt",
        "ui_text": "lbl"
    }
    prefix = usage_prefixes.get(usage, "lbl")
    
    # Try using existingKey if reasonable snake_case or identifier
    if existing_key and re.match(r'^[a-zA-Z][a-zA-Z0-9_]{2,30}$', existing_key) and not existing_key.startswith('\\'):
        # Check if it's already a good key
        slug = sanitize_key_token(existing_key)
        return f"{mod_clean}.{prefix}.{slug}"
    
    # Generate slug from first 4 words of English text
    words = re.findall(r'[a-zA-Z0-9]+', text)[:4]
    if words:
        slug = "_".join(w.lower() for w in words)
    else:
        slug = f"str_{sha256_text(text)[:8]}"
        
    return f"{mod_clean}.{prefix}.{slug}"

def run_reconciliation():
    with open(IOS_INVENTORY_PATH, "r", encoding="utf-8") as f:
        ios_data = json.load(f)
        ios_strings = ios_data.get("strings", [])

    with open(AND_INVENTORY_PATH, "r", encoding="utf-8") as f:
        and_data = json.load(f)
        and_strings = and_data.get("strings", [])

    print(f"Loaded {len(ios_strings)} iOS records and {len(and_strings)} Android records.")

    # Indexing iOS records
    ios_by_exact = defaultdict(list)
    ios_by_template = defaultdict(list)
    ios_by_key = defaultdict(list)
    for r in ios_strings:
        raw_text = r.get("sourceText") or ""
        exact = normalize_text(raw_text)
        if exact:
            ios_by_exact[exact].append(r)
        tmpl, _ = extract_and_normalize_placeholders(raw_text)
        if tmpl:
            ios_by_template[tmpl].append(r)
        k = r.get("existingKey")
        if k:
            ios_by_key[k].append(r)

    # Indexing Android records
    and_by_exact = defaultdict(list)
    and_by_template = defaultdict(list)
    and_by_key = defaultdict(list)
    for r in and_strings:
        raw_text = r.get("sourceText") or ""
        exact = normalize_text(raw_text)
        if exact:
            and_by_exact[exact].append(r)
        tmpl, _ = extract_and_normalize_placeholders(raw_text)
        if tmpl:
            and_by_template[tmpl].append(r)
        k = r.get("existingKey")
        if k:
            and_by_key[k].append(r)

    # Short generic words that often appear in distinct screens/contexts
    GENERIC_SHORT_WORDS = {
        "cancel", "done", "ok", "yes", "no", "save", "next", "back", "submit",
        "open", "close", "delete", "edit", "retry", "upload", "continue", "skip",
        "details", "view", "search", "send", "copy", "clear", "add", "remove",
        "exit", "dismiss", "refresh", "camera", "photo", "video", "audio"
    }

    # Cross-Platform Mapping Collection
    proposed_mappings = []
    all_matched_ios_ids = set()
    all_matched_and_ids = set()

    # Step 1: Match Exact Text
    common_exact = sorted(set(ios_by_exact.keys()) & set(and_by_exact.keys()))
    print(f"Step 1: Found {len(common_exact)} exact normalized text matches.")

    for exact_text in common_exact:
        ios_recs = ios_by_exact[exact_text]
        and_recs = and_by_exact[exact_text]

        for r in ios_recs:
            all_matched_ios_ids.add(r["id"])
        for r in and_recs:
            all_matched_and_ids.add(r["id"])

        # Determine modules
        ios_mods = Counter(r.get("module") for r in ios_recs)
        and_mods = Counter(r.get("module") for r in and_recs)
        shared_mods = set(ios_mods.keys()) & set(and_mods.keys())
        primary_module = (list(shared_mods)[0] if shared_mods 
                          else ios_mods.most_common(1)[0][0] if ios_mods 
                          else and_mods.most_common(1)[0][0])
        
        # Fallback away from generic 'LocalizationResources' if functional module available
        if primary_module == "LocalizationResources":
            functional_ios = [m for m in ios_mods if m != "LocalizationResources"]
            functional_and = [m for m in and_mods if m != "LocalizationResources"]
            shared_func = set(functional_ios) & set(functional_and)
            if shared_func:
                primary_module = list(shared_func)[0]
            elif functional_ios:
                primary_module = functional_ios[0]
            elif functional_and:
                primary_module = functional_and[0]

        # Determine representative usage
        usages = Counter(r.get("usage") for r in ios_recs + and_recs)
        functional_usages = [u for u in usages if u != "resource_entry"]
        rep_usage = functional_usages[0] if functional_usages else "ui_text"

        # Check existing keys
        ios_keys = sorted(set(r.get("existingKey") for r in ios_recs if r.get("existingKey")))
        and_keys = sorted(set(r.get("existingKey") for r in and_recs if r.get("existingKey")))

        # Check placeholders
        tmpl, placeholders = extract_and_normalize_placeholders(exact_text)

        # Classification & Confidence
        review_reasons = []
        is_generic = exact_text.lower() in GENERIC_SHORT_WORDS
        has_multiple_modules = (len(ios_mods) > 1 or len(and_mods) > 1 or (not shared_mods and primary_module != "LocalizationResources"))
        
        if is_generic and (len(ios_recs) > 1 or len(and_recs) > 1):
            confidence = "MEDIUM"
            review_reasons.append("generic_word_multiple_occurrences")
        elif not shared_mods and (primary_module != "LocalizationResources"):
            confidence = "MEDIUM"
            review_reasons.append("module_classification_asymmetry")
        elif len(ios_recs) > 2 or len(and_recs) > 2:
            confidence = "MEDIUM"
            review_reasons.append("multiple_screen_duplication")
        else:
            confidence = "HIGH"

        review_required = (confidence != "HIGH" or bool(review_reasons))

        canonical_key = generate_canonical_key(
            primary_module,
            rep_usage,
            exact_text,
            and_keys[0] if and_keys else ios_keys[0] if ios_keys else None
        )

        proposed_mappings.append({
            "semantic_key": canonical_key,
            "module": primary_module,
            "default_text": exact_text,
            "source_hash": sha256_text(exact_text),
            "match_type": "EXACT_TEXT_MATCH",
            "match_confidence": confidence,
            "review_required": review_required,
            "review_reasons": review_reasons,
            "key_lifecycle": "review_required" if review_required else "proposed",
            "ios_occurrences": len(ios_recs),
            "android_occurrences": len(and_recs),
            "ios_keys": ios_keys,
            "android_keys": and_keys,
            "placeholders": placeholders,
            "ios_record_ids": [r["id"] for r in ios_recs],
            "android_record_ids": [r["id"] for r in and_recs]
        })

    # Step 2: Match by Normalized Template (Placeholder Mappings)
    common_templates = sorted(set(ios_by_template.keys()) & set(and_by_template.keys()))
    print(f"Step 2: Checking {len(common_templates)} common template candidates...")
    
    template_matches_count = 0
    for tmpl in common_templates:
        # Check if this template was already fully covered by exact matches
        unmatched_ios = [r for r in ios_by_template[tmpl] if r["id"] not in all_matched_ios_ids]
        unmatched_and = [r for r in and_by_template[tmpl] if r["id"] not in all_matched_and_ids]

        if not unmatched_ios or not unmatched_and:
            continue

        template_matches_count += 1
        for r in unmatched_ios:
            all_matched_ios_ids.add(r["id"])
        for r in unmatched_and:
            all_matched_and_ids.add(r["id"])

        ios_mods = Counter(r.get("module") for r in unmatched_ios)
        and_mods = Counter(r.get("module") for r in unmatched_and)
        shared_mods = set(ios_mods.keys()) & set(and_mods.keys())
        primary_module = (list(shared_mods)[0] if shared_mods 
                          else ios_mods.most_common(1)[0][0] if ios_mods 
                          else and_mods.most_common(1)[0][0])
        
        rep_text = unmatched_and[0].get("sourceText") or unmatched_ios[0].get("sourceText")
        _, placeholders = extract_and_normalize_placeholders(rep_text)

        ios_keys = sorted(set(r.get("existingKey") for r in unmatched_ios if r.get("existingKey")))
        and_keys = sorted(set(r.get("existingKey") for r in unmatched_and if r.get("existingKey")))

        review_reasons = ["placeholder_syntax_variation"]
        canonical_key = generate_canonical_key(primary_module, "lbl", tmpl, and_keys[0] if and_keys else None)

        proposed_mappings.append({
            "semantic_key": canonical_key,
            "module": primary_module,
            "default_text": rep_text,
            "source_hash": sha256_text(rep_text),
            "match_type": "NEAR_MATCH_PLACEHOLDER",
            "match_confidence": "HIGH" if placeholders else "MEDIUM",
            "review_required": True,
            "review_reasons": review_reasons,
            "key_lifecycle": "review_required",
            "ios_occurrences": len(unmatched_ios),
            "android_occurrences": len(unmatched_and),
            "ios_keys": ios_keys,
            "android_keys": and_keys,
            "placeholders": placeholders,
            "ios_record_ids": [r["id"] for r in unmatched_ios],
            "android_record_ids": [r["id"] for r in unmatched_and]
        })

    print(f"Step 2: Found {template_matches_count} template/placeholder matches.")

    # Step 3: Platform-Specific Strings (iOS-Only)
    unmatched_ios_records = [r for r in ios_strings if r["id"] not in all_matched_ios_ids]
    ios_only_by_text = defaultdict(list)
    for r in unmatched_ios_records:
        t = normalize_text(r.get("sourceText"))
        if t:
            ios_only_by_text[t].append(r)

    print(f"Step 3: Processing {len(ios_only_by_text)} iOS-only unique text strings ({len(unmatched_ios_records)} records)...")
    for text, recs in ios_only_by_text.items():
        module = recs[0].get("module", "Core")
        usage = recs[0].get("usage", "ui_text")
        keys = sorted(set(r.get("existingKey") for r in recs if r.get("existingKey")))
        canonical_key = generate_canonical_key(module, usage, text, keys[0] if keys else None)
        _, placeholders = extract_and_normalize_placeholders(text)

        review_reasons = []
        is_hardcoded = any(r.get("sourceType") == "code_hardcoded" for r in recs)
        if is_hardcoded:
            review_reasons.append("unlocalized_hardcoded_candidate")
        if recs[0].get("classification") == "UNCERTAIN":
            review_reasons.append("uncertain_audit_classification")

        confidence = "LOW" if ("uncertain_audit_classification" in review_reasons) else "HIGH"

        proposed_mappings.append({
            "semantic_key": canonical_key,
            "module": module,
            "default_text": text,
            "source_hash": sha256_text(text),
            "match_type": "IOS_ONLY",
            "match_confidence": confidence,
            "review_required": bool(review_reasons),
            "review_reasons": review_reasons,
            "key_lifecycle": "proposed" if not review_reasons else "review_required",
            "ios_occurrences": len(recs),
            "android_occurrences": 0,
            "ios_keys": keys,
            "android_keys": [],
            "placeholders": placeholders,
            "ios_record_ids": [r["id"] for r in recs],
            "android_record_ids": []
        })

    # Step 4: Platform-Specific Strings (Android-Only)
    unmatched_and_records = [r for r in and_strings if r["id"] not in all_matched_and_ids]
    and_only_by_text = defaultdict(list)
    for r in unmatched_and_records:
        t = normalize_text(r.get("sourceText"))
        if t:
            and_only_by_text[t].append(r)

    print(f"Step 4: Processing {len(and_only_by_text)} Android-only unique text strings ({len(unmatched_and_records)} records)...")
    for text, recs in and_only_by_text.items():
        module = recs[0].get("module", "Core")
        usage = recs[0].get("usage", "ui_text")
        keys = sorted(set(r.get("existingKey") for r in recs if r.get("existingKey")))
        canonical_key = generate_canonical_key(module, usage, text, keys[0] if keys else None)
        _, placeholders = extract_and_normalize_placeholders(text)

        review_reasons = []
        is_hardcoded = any(r.get("sourceType") == "xml_hardcoded" for r in recs)
        if is_hardcoded:
            review_reasons.append("unlocalized_hardcoded_candidate")
        if any(r.get("classification") == "UNCERTAIN" for r in recs):
            review_reasons.append("uncertain_audit_classification")

        confidence = "LOW" if ("uncertain_audit_classification" in review_reasons) else "HIGH"

        proposed_mappings.append({
            "semantic_key": canonical_key,
            "module": module,
            "default_text": text,
            "source_hash": sha256_text(text),
            "match_type": "ANDROID_ONLY",
            "match_confidence": confidence,
            "review_required": bool(review_reasons),
            "review_reasons": review_reasons,
            "key_lifecycle": "proposed" if not review_reasons else "review_required",
            "ios_occurrences": 0,
            "android_occurrences": len(recs),
            "ios_keys": [],
            "android_keys": keys,
            "placeholders": placeholders,
            "ios_record_ids": [],
            "android_record_ids": [r["id"] for r in recs]
        })

    # Ensure unique semantic_keys by appending index if collision occurs
    seen_keys = Counter()
    for item in proposed_mappings:
        k = item["semantic_key"]
        seen_keys[k] += 1
        if seen_keys[k] > 1:
            item["semantic_key"] = f"{k}_{seen_keys[k]}"

    print(f"\nReconciliation complete: {len(proposed_mappings)} total proposed semantic keys.")

    # Write Cross-Platform Inventory
    cross_platform_inventory = {
        "metadata": {
            "title": "EthOS Cross-Platform Consolidated Inventory",
            "generated_at": "2026-11-06T21:30:00Z",
            "total_records": len(ios_strings) + len(and_strings),
            "ios_records_count": len(ios_strings),
            "android_records_count": len(and_strings),
            "total_unique_semantic_keys_proposed": len(proposed_mappings)
        },
        "records": {
            "ios": ios_strings,
            "android": and_strings
        }
    }

    inv_path = os.path.join(WORKSPACE_ROOT, "catalog/cross-platform-inventory.json")
    with open(inv_path, "w", encoding="utf-8") as f:
        json.dump(cross_platform_inventory, f, indent=2)
    print(f"Wrote {inv_path}")

    # Write Proposed Mapping JSON
    map_json_path = os.path.join(WORKSPACE_ROOT, "catalog/proposed-semantic-key-mapping.json")
    with open(map_json_path, "w", encoding="utf-8") as f:
        json.dump({
            "metadata": {
                "generated_at": "2026-11-06T21:30:00Z",
                "total_proposed_keys": len(proposed_mappings),
                "exact_matches": len([m for m in proposed_mappings if m["match_type"] == "EXACT_TEXT_MATCH"]),
                "placeholder_matches": len([m for m in proposed_mappings if m["match_type"] == "NEAR_MATCH_PLACEHOLDER"]),
                "ios_only": len([m for m in proposed_mappings if m["match_type"] == "IOS_ONLY"]),
                "android_only": len([m for m in proposed_mappings if m["match_type"] == "ANDROID_ONLY"]),
                "confidence_high": len([m for m in proposed_mappings if m["match_confidence"] == "HIGH"]),
                "confidence_medium": len([m for m in proposed_mappings if m["match_confidence"] == "MEDIUM"]),
                "confidence_low": len([m for m in proposed_mappings if m["match_confidence"] == "LOW"]),
                "review_required_count": len([m for m in proposed_mappings if m["review_required"]])
            },
            "proposed_mappings": proposed_mappings
        }, f, indent=2)
    print(f"Wrote {map_json_path}")

    # Write Proposed Mapping CSV
    map_csv_path = os.path.join(WORKSPACE_ROOT, "catalog/proposed-semantic-key-mapping.csv")
    with open(map_csv_path, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([
            "semantic_key",
            "match_confidence",
            "review_required",
            "module",
            "default_text",
            "match_type",
            "ios_keys",
            "android_keys",
            "ios_occurrences",
            "android_occurrences",
            "review_reasons"
        ])
        for m in proposed_mappings:
            writer.writerow([
                m["semantic_key"],
                m["match_confidence"],
                "YES" if m["review_required"] else "NO",
                m["module"],
                m["default_text"],
                m["match_type"],
                "; ".join(m["ios_keys"]),
                "; ".join(m["android_keys"]),
                m["ios_occurrences"],
                m["android_occurrences"],
                "; ".join(m["review_reasons"])
            ])
    print(f"Wrote {map_csv_path}")

    return proposed_mappings

if __name__ == "__main__":
    run_reconciliation()
