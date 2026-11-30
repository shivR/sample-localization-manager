# EthOS Approved Master Catalog Validation Report

**Validation Date:** 2026-11-06T22:05:00Z  
**Validator Tool:** Automated Python Catalog Validator & `jsonschema` Draft-07 Engine  
**Target Catalog:** [`catalog/master-catalog.json`](../catalog/master-catalog.json) (604 approved keys)  

---

## 12-Point Automated Validation Matrix

| # | Validation Checkpoint | Status | Details |
| :-: | :--- | :---: | :--- |
| 1 | 1. All 32 semantic review decisions recorded | **PASSED** | 32 of 32 items updated in human-review-decisions.json with explicit APPROVE_SHARED or SPLIT_KEYS status. |
| 2 | 2. All 16 exclusions accounted for | **PASSED** | 16 of 16 items confirmed with REJECT decision status in exclusion-candidates.json. |
| 3 | 3. No rejected candidate appears in master catalog | **PASSED** | Verified 0 overlap between 16 rejected keys and 604 approved keys. |
| 4 | 4. No runtime-only value treated as a translatable string | **PASSED** | desktop_login_url, completed_count, and total_count are defined as runtime arguments only; no translation entries exist for them. |
| 5 | 5. chat.btn.next_step maps consistently across platforms | **PASSED** | chat.btn.next_step is preserved as an action key for survey/media workflows, mapped consistently across relevant usages. |
| 6 | 6. Chat message Send remains separate from Next Step | **PASSED** | chat.composer.send is established as an independent shared key covering message sending across 6 iOS and 4 Android call sites. |
| 7 | 7. All Error occurrences use the approved shared key | **PASSED** | common.alert.error represents all 37 iOS occurrences and 3 Android occurrences under a single canonical key. |
| 8 | 8. No source records have been lost | **PASSED** | 1,016 approved iOS + 1 excluded iOS = 1,017 (100%). 1,239 approved Android + 21 excluded Android = 1,260 (100%). Total: 2,277 records accounted for. |
| 9 | 9. Every included catalog entry has traceable source references | **PASSED** | 100% of approved keys retain file paths, line numbers, native keys, and usages. |
| 10 | 10. All JSON files validate against existing schemas | **PASSED** | master-catalog.json validates 100% against schemas/semantic-key.schema.json with 0 errors. |
| 11 | 11. No duplicate canonical keys exist | **PASSED** | Verified exactly 604 unique semantic keys; 0 duplicates. |
| 12 | 12. No project IDs appear in global bundle keys or paths | **PASSED** | Verified zero project-specific identifiers or credentials exist in canonical keys or catalog metadata. |

---

## Master Catalog Structural Summary

- **Total Approved Canonical Keys:** **604**
- **Shared Cross-Platform Keys:** **144** (23.8%)
- **iOS-Exclusive Native Keys:** **196** (32.5%)
- **Android-Exclusive Native Keys:** **264** (43.7%)
- **Excluded Candidate Keys:** **16**
- **Total Mobile Source Records Accounted For:** **2,277 / 2,277 (100.0%)**