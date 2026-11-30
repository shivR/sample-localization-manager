# EthOS Cross-Platform Localization Reconciliation Report

**Auditor / Architect:** Senior Localization & Systems Architect  
**Reconciliation Date:** March 2025 / Phase 2 Baseline  
**Status:** Complete — Proposed Mappings Generated (Awaiting Approval)  
**Catalog Output:** [`catalog/proposed-semantic-key-mapping.json`](file:///Users/shivvaishnav/Documents/Projects/ethos/ethos-localization/catalog/proposed-semantic-key-mapping.json) | [`catalog/proposed-semantic-key-mapping.csv`](file:///Users/shivvaishnav/Documents/Projects/ethos/ethos-localization/catalog/proposed-semantic-key-mapping.csv)  
**Consolidated Inventory:** [`catalog/cross-platform-inventory.json`](file:///Users/shivvaishnav/Documents/Projects/ethos/ethos-localization/catalog/cross-platform-inventory.json)  

---

## 1. Executive Summary

This report documents the cross-platform reconciliation of localization inventories from `ethos-ios` (1,017 records) and `ethos-android` (1,260 records). The reconciliation engine performed normalized text matching, template placeholder alignment, module affinity analysis, and duplicate resolution across **2,277 total string records**.

A total of **618 unique canonical semantic keys** are proposed to represent the combined mobile user-facing surface.

> [!IMPORTANT]
> **Strict Governance Principle:** Matching English text across platforms does not automatically imply identical semantic intent or UI role. All mappings generated in this phase are classified as **proposed** or **review_required**; no keys have been automatically merged or approved.

---

## 2. Core Reconciliation Metrics

| Metric | Count | Percentage of Total Keys | Description |
| :--- | :---: | :---: | :--- |
| **Total Ingested Records** | **2,277** | — | iOS: 1,017 records, Android: 1,260 records |
| **Total Proposed Semantic Keys** | **618** | **100.0%** | Unified cross-platform key namespace |
| **Exact Normalized Text Matches** | **139** | **22.5%** | Identical English text shared between iOS and Android |
| **Near-Match Template / Placeholders** | **3** | **0.5%** | Matches differing only in platform format specifiers (`%@` vs `%s`) |
| **iOS-Only Strings** | **198** | **32.0%** | Unique text present only in iOS codebase |
| **Android-Only Strings** | **278** | **45.0%** | Unique text present only in Android codebase |
| **High Confidence Keys** | **489** | **79.1%** | Strong candidate for shared meaning or clear platform exclusivity |
| **Medium Confidence Keys** | **115** | **18.6%** | Requires contextual or UI screen review |
| **Low Confidence Keys** | **14** | **2.3%** | Ambiguous, uncertain audit classification, or extraction warnings |
| **Review Required Keys** | **158** | **25.6%** | Requires explicit product/engineering confirmation |

---

## 3. Platform Alignment & Record Coverage

```mermaid
pie title String Records Coverage by Reconciliation Category
    "Shared Exact & Template Matches (1,058 records)" : 1058
    "Android-Only Records (732 records)" : 732
    "iOS-Only Records (487 records)" : 487
```

- **Shared Cross-Platform Surface**: The 142 shared keys (139 exact + 3 template matches) account for **1,058 raw records** across both platforms (530 iOS records, 528 Android records). This proves that over **52% of iOS records** and **42% of Android records** map directly to a shared cross-platform core.
- **Platform-Exclusive Surface**:
  - iOS exclusive: 198 proposed keys (covering 487 records).
  - Android exclusive: 278 proposed keys (covering 732 records).

---

## 4. Module Distribution & Parity Analysis

| Module | iOS Records | Android Records | Proposed Semantic Keys | Parity & Convergence Notes |
| :--- | :---: | :---: | :---: | :--- |
| **`LocalizationResources`** | 360 | 379 | 355 | Resource declarations in `.strings` and `strings.xml`. |
| **`Chat`** | 145 | 166 | 58 | High convergence in messaging, bubbles, reply actions, and media pickers. |
| **`Navigation`** | 135 | 67 | 70 | Tab bars, navigation drawer items, back/done buttons. |
| **`Core`** | 74 | 113 | 32 | Common utility alerts, connectivity dialogs, loading spinners. |
| **`Authentication`** | 68 | 66 | 14 | Near 1:1 parity between login, forgot password, OTP verification, and errors. |
| **`Tasks`** | 64 | 105 | 24 | Task list headers, task detail descriptions, submission workflows. |
| **`MediaCapture`** | 57 | 79 | 18 | Camera controls, video recording timers, compression progress. |
| **`Profile`** | 47 | 61 | 13 | Account settings, logout dialogs, user details. |
| **`ProjectManagement`** | 34 | 80 | 8 | Workspace switching, project selection, study headers. |
| **`ScreenRecording`** | 20 | 16 | 3 | Broadcast upload extension (`Ethos Screen Recording`) & `:hbrecorder`. |
| **`Surveys`** | 6 | 98 | 20 | Android has extensive native survey layouts; iOS handles mostly via webviews. |
| **`Help`** | 7 | 30 | 3 | FAQ, contact support, version information. |
| **Total** | **1,017** | **1,260** | **618** | Complete cross-platform coverage. |

---

## 5. Duplicate Candidate Resolution

The mobile audits revealed substantial intra-platform duplication:
- **iOS Duplicates**: 238 duplicate candidate groups.
- **Android Duplicates**: 339 duplicate candidate groups.

### Consolidation Strategy
In the proposed catalog:
1. **Shared Utility Consolidations**: Universal strings like `"Cancel"`, `"OK"`, `"Submit"`, `"Save"` are consolidated under canonical keys with `review_required=true` (e.g., `common.btn.cancel`), while preserving their multi-screen reference chains.
2. **Context-Specific Disambiguation**: Where strings appear in distinct functional modules (e.g., `"Delete"` in chat vs `"Delete"` in task entry), the reconciliation engine assigned module-scoped keys to avoid conflating different semantic contexts.

---

## 6. Dynamic Placeholders & Formatting Syntax

Three primary template placeholder matches were reconciled across platform-specific formatters:

| Baseline English Text | iOS Format Specifier | Android Format Specifier | Proposed Canonical Placeholder |
| :--- | :--- | :--- | :--- |
| `"Page {var_1} of {var_2}"` | `Page %d of %d` | `Page %1$d of %2$d` | `{var_1}: int`, `{var_2}: int` |
| `"{var_1} remaining"` | `%@ remaining` | `%1$s remaining` | `{var_1}: string` |
| `"Uploaded {var_1} of {var_2}"` | `Uploaded %@ of %@` | `Uploaded %1$s of %2$s` | `{var_1}: string`, `{var_2}: string` |

The central localization schemas enforce placeholder parity so that translations preserve variable counts and type safety across platforms.

---

## 7. Next Actions

1. Review flagged ambiguous mappings in [`reports/semantic-key-review-required.md`](file:///Users/shivvaishnav/Documents/Projects/ethos/ethos-localization/reports/semantic-key-review-required.md).
2. Human / team approval of proposed semantic keys.
3. Transition approved keys to `catalog/master-catalog.json`.
