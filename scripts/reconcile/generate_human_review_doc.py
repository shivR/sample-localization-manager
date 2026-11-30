#!/usr/bin/env python3
"""
Generates reports/semantic-mapping-human-review.md containing all 32 review candidates
with full context, usage analysis, recommendations, and human review fields.
"""

import json
import os

WORKSPACE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
MAPPING_V2_PATH = os.path.join(WORKSPACE_ROOT, "catalog/proposed-semantic-key-mapping-v2.json")
OUT_PATH = os.path.join(WORKSPACE_ROOT, "reports/semantic-mapping-human-review.md")

with open(MAPPING_V2_PATH, "r", encoding="utf-8") as f:
    mappings = json.load(f)["mappings"]

review_items = [m for m in mappings if m["decision"] == "NEEDS_HUMAN_REVIEW"]

generic_words = [m for m in review_items if any("generic_word" in r for r in m["review_reasons"])]
module_asymmetry = [m for m in review_items if "module_classification_asymmetry" in m["review_reasons"]]
placeholder_variation = [m for m in review_items if "placeholder_syntax_variation" in m["review_reasons"]]

content = []
content.append("# EthOS Semantic Mapping Human Review Document")
content.append("")
content.append("**Status:** Awaiting Human Decision  ")
content.append(f"**Total Review Items:** {len(review_items)}  ")
content.append("**Review Decision Options:** `PENDING`, `APPROVE_SHARED`, `SPLIT_KEYS`, `REJECT`  ")
content.append("**Reference Dataset:** [`catalog/proposed-semantic-key-mapping-v2.json`](../catalog/proposed-semantic-key-mapping-v2.json)  ")
content.append("")
content.append("---")
content.append("")
content.append("## Instructions for Reviewers")
content.append("")
content.append("1. **Evaluate Meaning Over Syntax**: Identical English text does not mean identical UI role. Verify whether the label performs the exact same function on iOS and Android.")
content.append("2. **Disambiguate Generic Words**: For high-frequency single words (`Cancel`, `Done`, `Error`, `Audio`), determine whether a unified `common.*` key is sufficient or whether screen-specific keys (e.g. `mediacapture.btn.done` vs `common.btn.done`) are needed.")
content.append("3. **Align Module Asymmetries**: Storyboards often group login/reset fields under generic navigation controllers. Approve re-aligning these to their true functional domain (`Authentication`).")
content.append("4. **Record Decisions**: Mark your decision directly in this document or update [`catalog/human-review-decisions.json`](../catalog/human-review-decisions.json).")
content.append("")
content.append("---")
content.append("")

def render_item(idx, item, category_name):
    key = item["semantic_key"]
    text = item["default_text"]
    mod = item["module"]
    reasons = ", ".join(item["review_reasons"])
    ios_refs = item["references"]["ios"]
    and_refs = item["references"]["android"]
    placeholders = item.get("canonical_placeholders", {})
    
    md = []
    md.append(f"### Item {idx}: `{key}`")
    md.append("")
    md.append(f"- **Category:** {category_name}")
    md.append(f"- **Base English Text:** **`\"{text}\"`**")
    md.append(f"- **Proposed Key:** `{key}`")
    md.append(f"- **Assigned Module:** `{mod}`")
    md.append(f"- **Flagged Reasons:** `{reasons}`")
    md.append("")
    
    # iOS References
    md.append("#### iOS Source References (" + str(len(ios_refs)) + " occurrences):")
    for r in ios_refs[:5]:
        native_k = r.get("native_key") or "None"
        md.append(f"- [`{r['file_path']}:{r['line_number']}`] (Native Key: `{native_k}`, Usage: `{r.get('usage')}`)")
    if len(ios_refs) > 5:
        md.append(f"- *(+ {len(ios_refs) - 5} additional iOS references)*")
    md.append("")

    # Android References
    md.append("#### Android Source References (" + str(len(and_refs)) + " occurrences):")
    for r in and_refs[:5]:
        native_k = r.get("native_key") or "None"
        md.append(f"- [`{r['file_path']}:{r['line_number']}`] (Native Key: `{native_k}`, Usage: `{r.get('usage')}`)")
    if len(and_refs) > 5:
        md.append(f"- *(+ {len(and_refs) - 5} additional Android references)*")
    md.append("")

    # Context Analysis & Recommendations
    md.append("#### Context & Semantic Assessment:")
    if category_name == "Generic Short Word":
        if text.lower() == "cancel":
            meaning_shared = "Partially Shared. Used both as modal alert dismiss and action sheet cancel."
            rec_decision = "APPROVE_SHARED with recommendation to use `common.btn.cancel` for general alerts."
            alt_key = "`common.btn.cancel`"
        elif text.lower() == "done":
            meaning_shared = "Contextually Divergent. Used in MediaCapture for finishing capture, and in Task forms for keyboard/input dismissal."
            rec_decision = "SPLIT_KEYS into `mediacapture.btn.done` and `common.action.done`."
            alt_key = "`mediacapture.btn.done` and `common.action.done`"
        elif text.lower() == "error":
            meaning_shared = "Genuinely Shared. Universal title for error dialogs and validation toasts."
            rec_decision = "APPROVE_SHARED as `common.alert_title.error`."
            alt_key = "`common.alert_title.error`"
        elif text.lower() == "details":
            meaning_shared = "Genuinely Shared. Project or study detail header across both apps."
            rec_decision = "APPROVE_SHARED as `project.nav.title_details`."
            alt_key = "`project.nav.title_details`"
        elif text.lower() == "send":
            meaning_shared = "Genuinely Shared. Primary action to transmit chat message."
            rec_decision = "APPROVE_SHARED as `chat.composer.btn_send` (Correcting Android audit key name)."
            alt_key = "`chat.composer.btn_send`"
        elif text.lower() == "submit":
            meaning_shared = "Partially Shared. Used in Task entries and Survey questionnaires."
            rec_decision = "APPROVE_SHARED as `common.btn.submit` or split by domain."
            alt_key = "`common.btn.submit`"
        elif text.lower() in ["audio", "video", "photo"]:
            meaning_shared = f"Genuinely Shared. Noun identifier for media attachment type ({text})."
            rec_decision = f"APPROVE_SHARED as `chat.media_type.{text.lower()}`."
            alt_key = f"`chat.media_type.{text.lower()}`"
        elif text.lower() == "camera":
            meaning_shared = "Genuinely Shared. Media picker action sheet item to launch device camera."
            rec_decision = "APPROVE_SHARED as `common.action.open_camera`."
            alt_key = "`common.action.open_camera`"
        elif text.lower() == "next":
            meaning_shared = "Contextually Divergent. Survey step navigation vs onboarding carousel."
            rec_decision = "SPLIT_KEYS into `survey.btn.next` and `onboarding.btn.next`."
            alt_key = "`survey.btn.next`"
        else:
            meaning_shared = "Requires contextual confirmation."
            rec_decision = "APPROVE_SHARED"
            alt_key = "None"
    elif category_name == "Module Classification Asymmetry":
        meaning_shared = "Genuinely Shared. The text has identical semantic meaning on both platforms; iOS extracted under Navigation due to storyboard packaging."
        if "email" in text.lower() or "password" in text.lower() or "code" in text.lower() or "sign in" in text.lower():
            rec_decision = "APPROVE_SHARED (Reclassified to `Authentication` module)."
            alt_key = key.replace("navigation.", "auth.").replace("btn.action_sign_in", "login.btn_sign_in")
        elif "logout" in text.lower() or "exit" in text.lower():
            rec_decision = "APPROVE_SHARED (Reclassified to `Profile` module)."
            alt_key = "`profile.logout.dialog_confirm_message`"
        elif "entry" in text.lower() or "entries" in text.lower():
            rec_decision = "APPROVE_SHARED (Reclassified to `Tasks` or `Chat` module)."
            alt_key = "`tasks.action.view_entries`"
        else:
            rec_decision = "APPROVE_SHARED (Re-align to functional domain)."
            alt_key = "Domain-aligned key"
    else: # Placeholder variation
        meaning_shared = "Genuinely Shared. Exact same user notification with platform-specific argument specifiers."
        rec_decision = "APPROVE_SHARED (Using canonical typed placeholders)."
        alt_key = "Canonical positional key"

    md.append(f"- **Meaning Genuinely Shared:** {meaning_shared}")
    md.append(f"- **Recommended Decision:** `{rec_decision}`")
    md.append(f"- **Proposed Canonical Alternative:** {alt_key}")
    
    if placeholders:
        md.append("- **Placeholder Compatibility:**")
        for ph_name, ph_info in placeholders.items():
            md.append(f"  - `{ph_name}`: type `{ph_info['type']}`, required `{ph_info['required']}` (iOS: `{ph_info.get('ios_format')}`, Android: `{ph_info.get('android_format')}`)")

    md.append("")
    md.append("#### Human Reviewer Decision:")
    md.append("- [x] `PENDING` *(Initial status)*")
    md.append("- [ ] `APPROVE_SHARED`")
    md.append("- [ ] `SPLIT_KEYS`")
    md.append("- [ ] `REJECT`")
    md.append("")
    md.append("**Reviewer Notes:**")
    md.append("> *(Pending human review)*")
    md.append("")
    md.append("---")
    md.append("")
    return "\n".join(md)

content.append("## Section A: Generic Short Words (11 Keys)")
content.append("")
for i, item in enumerate(generic_words):
    content.append(render_item(i + 1, item, "Generic Short Word"))

content.append("## Section B: Module Classification Asymmetries (18 Keys)")
content.append("")
for i, item in enumerate(module_asymmetry):
    content.append(render_item(i + 12, item, "Module Classification Asymmetry"))

content.append("## Section C: Dynamic Placeholder Variations (3 Keys)")
content.append("")
for i, item in enumerate(placeholder_variation):
    content.append(render_item(i + 30, item, "Dynamic Placeholder Variation"))

with open(OUT_PATH, "w", encoding="utf-8") as f:
    f.write("\n".join(content))

print(f"Generated {OUT_PATH} with {len(review_items)} structured items.")
