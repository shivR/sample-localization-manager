# EthOS Translation Lifecycle and State Transition Specification

**Workspace:** `EthOS-Workspace/ethos-localization`  
**Document Version:** 1.0.0  
**Phase:** 3.3 Translation Governance & Review Architecture  
**Date:** November 2026

---

## 1. Executive Summary

This document defines the authoritative lifecycle, transition rules, and governance constraints for human-provided translations in the EthOS Central Localization Platform.

The lifecycle guarantees that:
1. **Linguistic Accountability:** Every approved translation is attributable to a verified human reviewer.
2. **Separation of Duties:** Translators cannot approve their own translation submissions.
3. **Audit Trail Integrity:** No translation is ever silently overwritten; all revisions, feedback, and rejections are preserved in an append-only change history.
4. **Lifecycle Independence:** The lifecycle of a semantic key in the master catalog (`draft` → `reviewed` → `approved` → `deprecated`) remains strictly independent of the translation lifecycle of individual locale strings (`NOT_TRANSLATED` → `DRAFT` → `IN_REVIEW` → `APPROVED` → `PUBLISHED`).
5. **AI Isolation:** Synthetic or AI-generated drafts (such as Phase 3.2 pilot test fixtures) are strictly quarantined and prohibited from entering the production approval pipeline.

---

## 2. Translation Lifecycle States

```mermaid
stateDiagram-v2
    [*] --> NOT_TRANSLATED
    NOT_TRANSLATED --> DRAFT: Translator enters initial translation
    DRAFT --> IN_REVIEW: Translator submits for linguistic review
    IN_REVIEW --> REJECTED: Reviewer requests corrections with feedback
    REJECTED --> DRAFT: Translator revises based on comments
    IN_REVIEW --> APPROVED: Reviewer/Admin approves translation
    APPROVED --> PUBLISHED: Release pipeline packages bundle
    APPROVED --> STALE: Source English text/hash drifts
    PUBLISHED --> STALE: Source English text/hash drifts
    STALE --> DRAFT: Translator updates translation for new source
    APPROVED --> DRAFT: Human translator creates new revision
```

### State Definitions

| State | Role & Description | Publishing Eligible | Translated Text |
| :--- | :--- | :---: | :---: |
| **`NOT_TRANSLATED`** | Key declared in master catalog; no localized text supplied yet. Present in pending queues. | No | `null` |
| **`DRAFT`** | Work-in-progress translation authored by a translator; not yet submitted for linguistic QA. | No | Non-empty string |
| **`IN_REVIEW`** | Translation submitted by translator; awaiting independent verification by a qualified reviewer. | No | Non-empty string |
| **`APPROVED`** | Linguistically verified, terminology-checked, and approved by a reviewer or administrator. | **Yes** | Non-empty string |
| **`PUBLISHED`** | Translation compiled into an immutable production release bundle distributed via CDN/Firebase. | **Yes** | Non-empty string |
| **`REJECTED`** | Reviewer rejected translation with mandatory comments/rejection reason; returned to translator. | No | Non-empty string |
| **`STALE`** | Source English text or source hash changed in master catalog; translation requires re-verification. | No | Non-empty string |
| **`EXISTING_TRANSLATION`** | Legacy translation ingested from mobile repository (`iosv2` / `androidv2`) with full provenance. | Pending human approval | Non-empty string |
| **`NEEDS_REVIEW`** | Legacy translation with detected text drift or context ambiguity requiring review. | No | Non-empty string |

---

## 3. Transition Rules and Invariants

### 3.1 Allowed State Transitions

| Transition ID | From State | To State | Allowed Roles | Mandatory Required Fields |
| :--- | :--- | :--- | :--- | :--- |
| `TR-01` | `NOT_TRANSLATED` | `DRAFT` | `translator`, `administrator` | `translated_text`, `translator_identity` |
| `TR-02` | `DRAFT` | `IN_REVIEW` | `translator`, `administrator` | `translated_text`, `translator_identity` |
| `TR-03` | `IN_REVIEW` | `APPROVED` | `reviewer`, `administrator` | `reviewer_identity`, `approval_timestamp`, `reviewer_notes` |
| `TR-04` | `IN_REVIEW` | `REJECTED` | `reviewer`, `administrator` | `reviewer_identity`, `rejection_reason` |
| `TR-05` | `REJECTED` | `DRAFT` | `translator`, `administrator` | `translated_text`, `translator_identity` |
| `TR-06` | `APPROVED` | `PUBLISHED` | `administrator`, `system` | `publication_version`, `bundle_sha256` |
| `TR-07` | `APPROVED` | `STALE` | `system` (drift detection) | `drift_timestamp`, `prior_source_hash` |
| `TR-08` | `PUBLISHED` | `STALE` | `system` (drift detection) | `drift_timestamp`, `prior_source_hash` |
| `TR-09` | `STALE` | `DRAFT` | `translator`, `administrator` | `translated_text`, `source_hash` |
| `TR-10` | `APPROVED` | `DRAFT` | `translator`, `administrator` | New revision counter increment |
| `TR-11` | `EXISTING_TRANSLATION` | `APPROVED` | `reviewer`, `administrator` | `reviewer_identity`, `approval_timestamp` |
| `TR-12` | `NEEDS_REVIEW` | `DRAFT` / `APPROVED` | `reviewer`, `administrator` | Resolution notes |

---

## 4. Architectural Invariants

1. **Separation of Author and Approver:**  
   A translator cannot approve their own submission (`record.translator_identity.id != record.reviewer_identity.id`). Self-approvals are rejected by the validation engine.
2. **Mandatory Human Attribution:**  
   Every transition to `APPROVED` must include a non-empty `reviewer_identity.id`, a valid ISO 8601 `approval_timestamp`, and an entry in `change_history`.
3. **Rejection Feedback Requirement:**  
   Transitioning to `REJECTED` strictly requires a populated `rejection_reason` explaining why the translation failed linguistic or technical checks.
4. **Stale Source Drift Protection:**  
   When the canonical English source text is updated in the master catalog, any previously approved or published translation whose `source_hash` mismatches the catalog is automatically marked `STALE`. Stale records cannot be re-published without linguist review.
5. **No Blind Overwriting:**  
   Modifying an approved or published translation increments the `revision` counter (e.g. Revision 1 → Revision 2) and preserves the prior text, author, and timestamp in `change_history`.
6. **Publication Gating:**  
   Only records with `translation_status == "APPROVED"` or `translation_status == "PUBLISHED"` are eligible for inclusion in runtime distribution bundles. `NOT_TRANSLATED`, `DRAFT`, `IN_REVIEW`, and `REJECTED` records are strictly filtered out.
