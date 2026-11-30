# EthOS Translation Governance: Roles and Permissions Specification

**Workspace:** `EthOS-Workspace/ethos-localization`  
**Document Version:** 1.0.0  
**Phase:** 3.3 Translation Governance & Review Architecture  
**Date:** November 2026

---

## 1. Executive Summary

This document specifies the role-based access control (RBAC) model, capability matrix, and governance policies governing human translation workflows in EthOS.

The authorization rules are decoupled from any specific authentication backend (such as Firebase Auth, Okta, or LDAP). The system validates actions against a normalized authorization token containing an `actor_id`, `role`, and assigned `locales`/`modules`.

---

## 2. Defined Roles

```mermaid
flowchart TD
    subgraph Roles["Translation Governance Roles"]
        TR["Translator"]
        RV["Reviewer"]
        AD["Administrator"]
    end

    subgraph Capabilities["Allowed Actions"]
        Draft["Draft Translations & Save Work"]
        Submit["Submit for Linguistic Review"]
        Review["Review & Compare Source/Target"]
        Reject["Reject with Feedback Comments"]
        Approve["Approve for Production Bundle"]
        Publish["Control Publishing Eligibility"]
        Assign["Manage Assignments & Glossaries"]
    end

    TR --> Draft
    TR --> Submit
    RV --> Review
    RV --> Reject
    RV --> Approve
    AD --> Review
    AD --> Reject
    AD --> Approve
    AD --> Publish
    AD --> Assign
```

### 2.1 Translator (`translator`)
- **Scope:** Assigned target locale(s) and assigned module(s).
- **Core Responsibilities:**
  - View assigned pending keys in queue (`NOT_TRANSLATED`, `REJECTED`, `STALE`).
  - Read canonical English source text, screen context, module information, and source code references.
  - Inspect declared format placeholders and registered glossary terms.
  - Enter and edit translations in `DRAFT` state.
  - Submit drafted translations for formal review (`DRAFT → IN_REVIEW`).
- **Explicit Restrictions:**
  - Cannot approve translations (including their own).
  - Cannot publish bundles or alter publication versions.
  - Cannot modify master catalog definitions or source hashes.

### 2.2 Reviewer (`reviewer`)
- **Scope:** Assigned target locale(s) and assigned module(s).
- **Core Responsibilities:**
  - Review translations in `IN_REVIEW`, `EXISTING_TRANSLATION`, or `NEEDS_REVIEW` states.
  - Perform bilingual side-by-side comparison of source and target strings.
  - Verify formatting tokens, placeholder specifiers, and syntax integrity.
  - Verify brand and terminology compliance against `glossary.json`.
  - Accept and approve translations for production (`IN_REVIEW → APPROVED`).
  - Reject inadequate translations with mandatory constructive feedback (`IN_REVIEW → REJECTED`).
- **Explicit Restrictions:**
  - Cannot approve their own translation submissions (dual-role separation).
  - Cannot publish release bundles to production infrastructure.

### 2.3 Administrator (`administrator`)
- **Scope:** Global (all locales, all modules, all governance records).
- **Core Responsibilities:**
  - Assign translators and reviewers to specific languages, modules, or semantic keys.
  - Manage and update terminology in `glossary.json`.
  - Resolve cross-platform discrepancies, source drift, and ambiguous legacy translations.
  - Override or adjudicate disputed linguistic reviews.
  - Grant approval sign-off on behalf of project leadership.
  - Inspect audit logs and revision histories.
  - Control release eligibility and trigger bundle publication.
- **Explicit Restrictions:**
  - Cannot bypass deterministic validation rules (e.g. empty strings or missing placeholders).

---

## 3. Capability Matrix

| Action / Capability | Description | Translator | Reviewer | Administrator |
| :--- | :--- | :---: | :---: | :---: |
| `queue.view_assigned` | View assigned pending translation tasks | Yes | Yes | Yes |
| `queue.view_all` | View unassigned or system-wide queues | No | Yes | Yes |
| `translation.draft` | Enter or modify work-in-progress draft | Yes | Yes | Yes |
| `translation.submit` | Submit translation for formal review | Yes | Yes | Yes |
| `translation.review` | Access review workbench and side-by-side diff | No | Yes | Yes |
| `translation.reject` | Reject submission with required comments | No | Yes | Yes |
| `translation.approve` | Approve reviewed translation for release | **No** | **Yes** (not self) | **Yes** |
| `translation.edit_approved` | Revise already-approved translation (new rev) | No | Yes | Yes |
| `export.assignments` | Export pending assignment batches (JSON/CSV) | Yes (own) | Yes | Yes |
| `import.translations` | Import batch human translations (JSON/CSV) | Yes | Yes | Yes |
| `governance.assign` | Assign translators and reviewers to tasks | No | No | Yes |
| `governance.glossary` | Add, edit, or deprecate glossary terms | No | No | Yes |
| `governance.audit_log` | Inspect immutable governance audit logs | No | Yes | Yes |
| `bundle.publish` | Authorize and package production bundle | **No** | **No** | **Yes** |

---

## 4. Enforcement and Dual-Control Policies

1. **Self-Approval Prevention:**  
   Every approval transaction requires checking that `actor_id != record.translator_identity.id`. If a translator attempts to approve their own work, the API/CLI returns error code `ERR_GOV_SELF_APPROVAL_PROHIBITED`.
2. **Reviewer Attribution:**  
   Anonymous or automated approvals are prohibited. The reviewer's full identifier (`id`, `name`, `role`) is stamped directly into `reviewer_metadata` and recorded in `change_history`.
3. **Audit Immutability:**  
   All state transitions, rejections, overrides, and approvals are recorded in `translation-store/governance/audit-log.json` with UTC timestamps and action details.
