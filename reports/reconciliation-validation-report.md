# EthOS Cross-Platform Reconciliation Validation Report

**Validation Date:** March 2025 / Phase 2.1 Audit Checkpoint  
**Validator:** Senior Cross-Platform Localization Architect  
**Target Repository:** `ethos-localization`  
**Status:** Verification Complete — All Discrepancies Resolved  
**Deliverables Generated:**
- [`catalog/proposed-semantic-key-mapping-v2.json`](file:///Users/shivvaishnav/Documents/Projects/ethos/ethos-localization/catalog/proposed-semantic-key-mapping-v2.json)
- [`catalog/proposed-semantic-key-mapping-v2.csv`](file:///Users/shivvaishnav/Documents/Projects/ethos/ethos-localization/catalog/proposed-semantic-key-mapping-v2.csv)
- [`catalog/exclusion-candidates.json`](file:///Users/shivvaishnav/Documents/Projects/ethos/ethos-localization/catalog/exclusion-candidates.json)
- [`reports/reconciliation-metrics-final.json`](file:///Users/shivvaishnav/Documents/Projects/ethos/ethos-localization/reports/reconciliation-metrics-final.json)
- [`reports/semantic-review-decisions.md`](file:///Users/shivvaishnav/Documents/Projects/ethos/ethos-localization/reports/semantic-review-decisions.md)
- [`reports/placeholder-compatibility-report.md`](file:///Users/shivvaishnav/Documents/Projects/ethos/ethos-localization/reports/placeholder-compatibility-report.md)

---

## 1. Executive Summary

In accordance with Phase 2.1 requirements, an independent audit of the reconciliation engine ([`scripts/reconcile/reconcile.py`](file:///Users/shivvaishnav/Documents/Projects/ethos/ethos-localization/scripts/reconcile/reconcile.py)), its calculations, and proposed mappings was executed directly against raw source inventories:
- **iOS Inventory**: [`source/ios/ios-string-inventory.json`](file:///Users/shivvaishnav/Documents/Projects/ethos/ethos-localization/source/ios/ios-string-inventory.json) (1,017 records)
- **Android Inventory**: [`source/android/android-string-inventory.json`](file:///Users/shivvaishnav/Documents/Projects/ethos/ethos-localization/source/android/android-string-inventory.json) (1,260 records)

All reported numerical discrepancies have been mathematically derived, explained, and resolved. A multi-dimensional confidence classification model and refined 5-category decision framework have been applied to produce the **V2 Proposed Semantic Catalog**.

---

## 2. Resolution of Numerical Discrepancies

### 2.1 Discrepancy A: Unique Normalized Text Counts ($341 + 420 - 142 \ne 618$)

#### Reported Metrics:
- Unique normalized iOS texts: **341**
- Unique normalized Android texts: **420**
- Shared proposed keys: **142**
- Total combined proposed keys: **618**

#### The Arithmetic Question:
Why does $341 + 420 - 142 = 619$, while the total reported proposed keys was **618**?

#### Mathematical Derivation & Root Cause:
The reconciliation engine executes four distinct matching stages:
1. **Exact Normalized Text Matching**:
   - Matches: **139 unique texts**.
   - Absorbs: 139 iOS unique texts and 139 Android unique texts.
   - Remaining unmatched unique texts:
     $$\text{iOS} = 341 - 139 = 202$$
     $$\text{Android} = 420 - 139 = 281$$
2. **Template Placeholder Matching**:
   - Generates: **3 proposed keys** (`chat.lbl.info_heat_map`, `localizationresources.lbl.info_desktop_screen_recording`, `localizationresources.lbl.entry_completed`).
   - Android texts absorbed: **3 unique texts** (`%1$s` in heatmap, `%1$s` in screen recording, `%1$d of %2$d completed`).
   - iOS texts absorbed: **4 unique texts**!
     Specifically, in key `chat.lbl.info_heat_map`:
     - iOS Text 1: `"You must complete this Heat Map task... Please go to %@ on your laptop..."` (from `Localizable.strings`)
     - iOS Text 2: `"You must complete this Heat Map task... Please go to \(Constants.EthOSAPI.kDesktopLoginUrl) on your laptop..."` (from `ChatViewModel.swift:485`)
     Both distinct iOS strings normalize to the same template `{var_1}`, matching the single Android string `%1$s`.
   - Remaining platform-exclusive texts:
     $$\text{iOS-only} = 202 - 4 = \mathbf{198}$$
     $$\text{Android-only} = 281 - 3 = \mathbf{278}$$
3. **Total Proposed Keys**:
   $$\text{Total} = \text{Exact Matches (139)} + \text{Template Matches (3)} + \text{iOS-Only (198)} + \text{Android-Only (278)} = \mathbf{618}$$

#### Conclusion:
No matches were missing, and no records were lost. The 1-unit difference from naive set subtraction is caused by **an asymmetrical 2:1 text absorption** in the Heat Map template match where two distinct iOS code/resource strings map to one Android string.

---

### 2.2 Discrepancy B: iOS Inventory Breakdown ($462 + 528 + 77 \ne 1,017$)

#### Reported Metrics:
- Total records: **1,017**
- Total Native Resource Entries: **462**
- Total Code Localized References: **528**
- Total Hardcoded User-Facing Candidates: **77**
- Sum of parts: $462 + 528 + 77 = \mathbf{1,067}$ (a **50-record difference** above 1,017).

#### Detailed Source Type Partitioning:
An exhaustive recount of the raw iOS inventory JSON reveals the exact partition of all 1,017 records:

| Record Group | `sourceType` | Count | Classification in Summary Table |
| :--- | :--- | :---: | :--- |
| **Code References (Localized)** | `swift_source` | 463 | Included in 528 (Code References) |
| **Code References (Hardcoded Swift)** | `swift_hardcoded` | 60 | **Double-counted**: in 528 (Code) AND in 77 (Hardcoded) |
| **Code References (Hardcoded Obj-C)** | `objc_hardcoded` | 5 | **Double-counted**: in 528 (Code) AND in 77 (Hardcoded) |
| **Resource Entries (.strings)** | `strings_resource` | 462 | Counted as 462 (Native Resource Entries) |
| **Resource Entries (Plist)** | `plist_resource` | 15 | **Omitted** from 462, 528, and 77 |
| **Layout Hardcoded (Storyboard)** | `storyboard_resource` | 6 | Included in 77 (Hardcoded Candidates) |
| **Layout Hardcoded (XIB)** | `xib_resource` | 6 | Included in 77 (Hardcoded Candidates) |
| **Total Inventory Records** | — | **1,017** | **100% of JSON Records** |

#### Accounting Derivation:
1. **Total Code Files Scanned**:
   $$\text{Code Records} = 463 (\text{swift\_source}) + 60 (\text{swift\_hardcoded}) + 5 (\text{objc\_hardcoded}) = \mathbf{528}$$
2. **Total Hardcoded Candidates**:
   $$\text{Hardcoded} = 60 (\text{swift\_hardcoded}) + 5 (\text{objc\_hardcoded}) + 6 (\text{storyboard}) + 6 (\text{xib}) = \mathbf{77}$$
3. **Double-Counted Overlap**:
   The **65 hardcoded code records** (`swift_hardcoded` + `objc_hardcoded`) were counted in *both* the 528 Code metric and the 77 Hardcoded metric.
4. **Omitted Plist Resources**:
   The **15 non-`.strings` plist resources** (`Languages.plist` and `PopMenu.plist`) were omitted from the 462 `.strings` count and from the code count.
5. **Exact Reconciliation Formula**:
   $$\text{Reported Sum} - \text{Overlap} + \text{Omitted Plist} = 1,067 - 65 + 15 = \mathbf{1,017}$$
   $$\text{Net Difference} = 65 - 15 = \mathbf{50}$$

---

## 3. Recalculated Cross-Platform Matching Statistics

Every single record from both platforms (2,277 total) is strictly accounted for:

| Category | Semantic Keys | iOS Records Linked | Android Records Linked | Total Records Linked |
| :--- | :---: | :---: | :---: | :---: |
| **Exact Normalized Text Matches** | 139 | 524 | 520 | 1,044 |
| **Template Placeholder Matches** | 3 | 6 | 8 | 14 |
| **Subtotal Shared Surface** | **142** | **530 (52.1%)** | **528 (41.9%)** | **1,058 (46.5%)** |
| **iOS-Only Strings** | 198 | 487 | 0 | 487 |
| **Android-Only Strings** | 278 | 0 | 732 | 732 |
| **Total Combined Surface** | **618** | **1,017 (100.0%)** | **1,260 (100.0%)** | **2,277 (100.0%)** |

---

## 4. Multi-Dimensional Confidence Model

To satisfy Section 2.D, confidence scoring is decoupled across 5 distinct dimensions:

1. **Extraction Confidence**: Evaluates the certainty of the extraction parser (HIGH for formal resources/APIs, MEDIUM for hardcoded layout literals, LOW for UNCERTAIN audit flags).
2. **Text Normalization Confidence**: Evaluates string sanitization (HIGH for clean strings, MEDIUM for multiline text, LOW for code fragments).
3. **Semantic Match Confidence**: Evaluates cross-platform equivalence.
   > [!IMPORTANT]
   > Platform-exclusive keys are classified as **`NOT_APPLICABLE`** for semantic matching confidence. They are never inflated to HIGH semantic match confidence simply because they are confidently platform-exclusive.
4. **Module Classification Confidence**: Evaluates domain placement (HIGH when platforms agree, MEDIUM for cross-platform module asymmetry, LOW for legacy buckets).
5. **Placeholder Compatibility Confidence**: Evaluates format token symmetry (HIGH for identical types, MEDIUM for syntax translation `%@` $\leftrightarrow$ `%1$s`, LOW for type/count mismatches, `NOT_APPLICABLE` when no variables exist).

### Confidence Distribution across V2 Catalog:
- **Semantic Match Confidence**:
  - `NOT_APPLICABLE`: **476 keys** (all platform-exclusive keys)
  - `HIGH`: **113 keys** (unambiguous shared phrases and domain messages)
  - `MEDIUM`: **29 keys** (11 generic words + 18 module asymmetries)
  - `LOW`: **0 keys** (uncertain shared matches resolved)

---

## 5. Review Decision Summary

All 618 proposed keys in [`catalog/proposed-semantic-key-mapping-v2.json`](file:///Users/shivvaishnav/Documents/Projects/ethos/ethos-localization/catalog/proposed-semantic-key-mapping-v2.json) are classified into 5 strict governance decisions:

| Decision | Count | Description |
| :--- | :---: | :--- |
| **`PROPOSE_SHARED`** | **110** | Unambiguous, high-confidence shared strings ready for canonical promotion. |
| **`PROPOSE_PLATFORM_SPECIFIC`** | **460** | Clean, user-facing platform-exclusive strings (197 iOS, 263 Android). |
| **`NEEDS_HUMAN_REVIEW`** | **32** | 11 generic words, 18 module asymmetries, and 3 placeholder templates. |
| **`EXCLUDE_NON_USER_FACING`** | **14** | Design-time mock text, preview tokens, and technical identifiers. |
| **`EXTRACTION_DEFECT`** | **2** | Malformed dynamic Swift interpolation and Java code literal in string arguments. |
| **Total** | **618** | **Complete coverage of proposed namespace** |

---

## 6. Audit Verdict

The reconciliation engine logic has been verified, all numerical relationships are formally established, and the V2 catalog files have been generated with complete bidirectional source traceability.
