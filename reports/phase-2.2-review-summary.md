# Phase 2.2: Human Semantic Review Preparation Summary

**Execution Date:** March 2025 / Phase 2.2 Milestone  
**Repository:** `ethos-localization`  
**Latest Baseline Commit:** `30ad581`  
**Status:** Preparation Complete — Awaiting Human Review Decisions  

---

## 1. Metrics & Review Governance Breakdown

All 2,277 source records across iOS (1,017) and Android (1,260) have been reconciled and structured for human review.

```mermaid
flowchart TD
    Total["Total Proposed Keys (618)"]
    Total --> Shared["Shared Candidates (142)"]
    Total --> PlatSpec["Clean Platform-Specific (460)"]
    Total --> Excl["Exclusions & Defects (16)"]

    Shared --> CleanShared["Clean PROPOSE_SHARED (110)"]
    Shared --> PendingShared["NEEDS_HUMAN_REVIEW (32)"]

    PlatSpec --> IOSSpec["iOS Clean Specific (197)"]
    PlatSpec --> ANDSpec["Android Clean Specific (263)"]

    Excl --> TechExcl["Non-User-Facing Exclusions (14)"]
    Excl --> Defects["Extraction Defects (2)"]
```

| Dimension | Count | Details |
| :--- | :---: | :--- |
| **Total Proposed Keys** | **618** | Complete coverage of combined mobile UI surface |
| **Shared Candidates** | **142** | 110 clean `PROPOSE_SHARED` + 32 `NEEDS_HUMAN_REVIEW` |
| **Clean Platform-Specific Candidates** | **460** | 197 iOS-exclusive + 263 Android-exclusive |
| **Pending Human Review Decisions** | **32** | 11 Generic Words + 18 Module Asymmetries + 3 Format Templates |
| **Confirmed Exclusion Candidates** | **14** | Design-time mock text, preview tokens, and technical identifiers |
| **Extraction Defects Requiring Remediation** | **2** | 1 iOS dead interpolation string, 1 Android Java string argument |
| **Total Linked Source Records** | **2,277** | 100% accounted for (0 missing records, 0 duplicates) |

---

## 2. Review Artifacts & Tracking Infrastructure

The following dedicated artifacts have been generated in `ethos-localization`:

1. **Human Review Decision Document**:
   [`reports/semantic-mapping-human-review.md`](file:///Users/shivvaishnav/Documents/Projects/ethos/ethos-localization/reports/semantic-mapping-human-review.md)
   - Structured review sheet for all 32 pending items.
   - Includes full iOS and Android source occurrences, call sites, context analysis, semantic equivalence assessment, architectural recommendations, and decision checkboxes (`PENDING`, `APPROVE_SHARED`, `SPLIT_KEYS`, `REJECT`).
2. **Machine-Readable Decision Ledger**:
   [`catalog/human-review-decisions.json`](file:///Users/shivvaishnav/Documents/Projects/ethos/ethos-localization/catalog/human-review-decisions.json)
   - Contains 32 structured decision entries initialized to `PENDING`.
   - Leaves reviewer identity, notes, and timestamps unset until human decisions are recorded.
3. **Discrepancy & Inconsistency Analysis**:
   [`reports/reconciliation-discrepancy-corrections.md`](file:///Users/shivvaishnav/Documents/Projects/ethos/ethos-localization/reports/reconciliation-discrepancy-corrections.md)
   - Documents the 11 vs 13 generic words discrepancy (including discovery of case-divergent `'Continue'` / `'CONTINUE'`).
   - Documents the exact accounting of the 197 iOS and 263 Android platform-exclusive keys.
   - Proves 100% record coverage and details the recovery of user-facing text from `EthosAuthenticationUtils.java:111`.
4. **Exclusion Inventory**:
   [`catalog/exclusion-candidates.json`](file:///Users/shivvaishnav/Documents/Projects/ethos/ethos-localization/catalog/exclusion-candidates.json)
   - Inventory of the 14 non-user-facing items and 2 extraction defects awaiting confirmation.

---

## 3. Extraction Defects & Remediation Status

### 1. Android: `EthosAuthenticationUtils.java:111`
- **Issue**: Accidental string literal wrapping around `Html.fromHtml("<font color='#000000'>Your user role is currently set to view only...</font>")`.
- **Remediation**: The user-visible message (`"Your user role is currently set to view only. To change your user role, please contact the project owner or moderator."`) is **recovered** as a legitimate user string for the localization catalog under key `auth.permission.alert_view_only_message`. The code-level wrapping defect is logged for Android engineering remediation.

### 2. iOS: `en.lproj/Localizable.strings:19`
- **Issue**: In-line Swift interpolation `\((popMenuDict[Constants.KeyName.kMenuTitle] as? String)!)` literally placed in strings files.
- **Remediation**: Confirmed as **dead code**. Intended runtime values (`"Entries"`, `"Tasks"`, `"Workspaces"`) are already independently extracted from `PopMenu.plist`. The literal expression is rejected from the catalog.

---

## 4. Recommended Review Sequence for Human Approver

To maximize review efficiency:

1. **Step 1: Confirm Exclusions (14 items)**
   - Review [`catalog/exclusion-candidates.json`](file:///Users/shivvaishnav/Documents/Projects/ethos/ethos-localization/catalog/exclusion-candidates.json) and confirm rejection of mock tokens (`Coffee`, `media label`, `knklnnn`, `acjasc`, `TextView`).
2. **Step 2: Approve Module Asymmetries (18 items)**
   - Review Section B of [`reports/semantic-mapping-human-review.md`](file:///Users/shivvaishnav/Documents/Projects/ethos/ethos-localization/reports/semantic-mapping-human-review.md).
   - Confirm reclassification of storyboard-nested login/reset elements into the `Authentication` module.
3. **Step 3: Approve Placeholder Templates (3 items)**
   - Review Section C of [`reports/semantic-mapping-human-review.md`](file:///Users/shivvaishnav/Documents/Projects/ethos/ethos-localization/reports/semantic-mapping-human-review.md).
   - Confirm canonical positional placeholder naming (`completed_count`, `total_count`, `desktop_login_url`).
4. **Step 4: Resolve Generic Words (11 items + 'Continue' case merge)**
   - Review Section A of [`reports/semantic-mapping-human-review.md`](file:///Users/shivvaishnav/Documents/Projects/ethos/ethos-localization/reports/semantic-mapping-human-review.md).
   - Decide whether high-frequency buttons (`Cancel`, `Done`, `Submit`) should share global keys (e.g. `common.btn.cancel`) or be split by domain.
   - Confirm merging `'Continue'` (iOS) and `'CONTINUE'` (Android) into `common.btn.continue`.

---

## 5. Remaining Blockers Before Master Catalog Generation (Phase 2.3)

| Blocker | Required Action | Status |
| :--- | :--- | :---: |
| **1. Human Review Decisions** | Human approver records decisions for the 32 pending items in `human-review-decisions.json`. | **Awaiting Decision** |
| **2. Exclusion Sign-off** | Human approver confirms exclusion of 14 non-user-facing items. | **Awaiting Decision** |
| **3. Master Catalog Construction** | Author `catalog/master-catalog.json` adhering to `schemas/semantic-key.schema.json`. | **Blocked on 1 & 2** |
| **4. Translation Store Inception** | Initialize `translations/{en,id,vi,th,pl}` baseline records. | **Blocked on 3** |
