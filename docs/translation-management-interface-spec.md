# EthOS Translation Management & Review Interface Specification

**Workspace:** `EthOS-Workspace/ethos-localization`  
**Document Version:** 1.0.0  
**Phase:** 3.3 Translation Governance & Review Architecture  
**Date:** November 2026

---

## 1. Executive Summary

This document specifies the functional requirements, user experience workflows, and technology-independent data contracts for the EthOS Translation Management & Review Interface.

The interface supports translators, linguistic reviewers, and project administrators working across web, desktop, or command-line clients. It decouples the presentation layer from the central translation store through standardized JSON REST/CLI data contracts.

---

## 2. Functional Requirements & Capabilities

### 2.1 Navigation & Filtering
- **Language Selector:** Switch between canonical English (`en`) and target locales (`id`, `vi`, `th`, `pl`).
- **Module Filter:** Filter keys by functional domain (`Chat`, `Authentication`, `Tasks`, `MediaCapture`, `Navigation`, `Common`, `Workspace`, `Profile`, etc.).
- **Screen & View Filter:** Filter by UI screen identifier (e.g. `LoginView`, `TaskListViewModel`, `ChatComposer`).
- **Status Filter:** Filter records by lifecycle state:
  - `NOT_TRANSLATED` (pending translation)
  - `DRAFT` (in-progress drafts)
  - `IN_REVIEW` (awaiting linguistic sign-off)
  - `EXISTING_TRANSLATION` (legacy mobile repo translations awaiting approval)
  - `NEEDS_REVIEW` (flagged text drift or context ambiguity)
  - `APPROVED` (production-ready)
  - `REJECTED` (returned for revisions)
  - `STALE` (source hash changed)
- **Search:** Real-time substring and regex search against `semantic_key`, `source_text` (English), or `translated_text`.
- **Assignment View:** "My Tasks" filter showing keys assigned to the authenticated user.

### 2.2 Translation & Review Workbench (Side-by-Side View)
The primary editor presents a two-column comparison layout:
1. **Left Column (Source Context):**
   - Canonical English source text with highlighted placeholder tokens (e.g. `%@`, `%1$s`, `{0}`).
   - Semantic key and module badge.
   - Screen context and descriptive instructions.
   - Associated registered glossary terms with definitions and non-translation badges.
   - Native source code references (file path, line number, native key, iOS/Android tags).
2. **Right Column (Target Translation Editor / Reviewer Panel):**
   - Translation input area with character count and length expansion indicator.
   - Active placeholder token pills (clickable to insert at cursor position).
   - Validation badge (syntax validity, placeholder matching, glossary compliance).
   - Translator notes field.
   - Reviewer comments and feedback history.
   - Action buttons dependent on role:
     - **Translator:** "Save Draft", "Submit for Review".
     - **Reviewer:** "Approve", "Request Revisions (Reject)".
     - **Administrator:** "Approve", "Reject", "Reassign", "Resolve Conflict".

### 2.3 Revision & Audit History Panel
- Chronological timeline of all revisions.
- Visual diff between consecutive translations.
- Attribution metadata: Author/reviewer identity, UTC timestamp, previous state, and reason for change.

---

## 3. Technology-Independent Data Contracts (REST / JSON-RPC)

### 3.1 `GET /api/v1/locales`
Retrieves available languages, roles, and real-time coverage statistics.

**Response Contract:**
```json
{
  "locales": [
    {
      "locale": "id",
      "language_name": "Indonesian",
      "native_name": "Bahasa Indonesia",
      "role": "target",
      "total_keys": 509,
      "approved_count": 0,
      "translated_count": 3,
      "untranslated_count": 506,
      "coverage_percent": 0.59
    },
    {
      "locale": "pl",
      "language_name": "Polish",
      "native_name": "Polski",
      "role": "target",
      "total_keys": 509,
      "approved_count": 0,
      "translated_count": 48,
      "untranslated_count": 461,
      "coverage_percent": 9.43
    }
  ]
}
```

### 3.2 `GET /api/v1/translations`
Query translation records with filtering, pagination, and sorting.

**Query Parameters:**
- `locale` (required): e.g. `pl`
- `status`: e.g. `IN_REVIEW`, `NOT_TRANSLATED`
- `module`: e.g. `Chat`
- `search`: string
- `limit`: integer (default 50)
- `offset`: integer (default 0)

**Response Contract:**
```json
{
  "total_records": 1,
  "limit": 50,
  "offset": 0,
  "records": [
    {
      "semantic_key": "chat.composer.send",
      "locale": "pl",
      "source_text": "Send",
      "translated_text": "Wyślij",
      "source_hash": "f6f4688ff23d50c67053963c251fa0ce64a925cf283537cf066b1f362cb9b778",
      "translation_status": "EXISTING_TRANSLATION",
      "reviewer_status": "NOT_REVIEWED",
      "module": "Chat",
      "description": "Send action button in chat and entry conversation composers",
      "placeholders": [],
      "glossary_references": [],
      "references_summary": { "ios_count": 6, "android_count": 4 },
      "provenance": {
        "platform": "ios",
        "source_file": "EthOS/Utilities/JSQMessage/JSQMessagesViewController/Assets/JSQMessagesAssets.bundle/pl.lproj/JSQMessages.strings",
        "native_key": "send"
      },
      "revision": 1
    }
  ]
}
```

### 3.3 `POST /api/v1/translations/{semantic_key}/transition`
Execute a validated lifecycle state transition.

**Request Contract:**
```json
{
  "locale": "pl",
  "action": "submit_for_review",
  "actor": {
    "id": "usr_linguist_pl_01",
    "name": "Ewa Kowalska",
    "role": "translator"
  },
  "payload": {
    "translated_text": "Wyślij wiadomość",
    "translator_notes": "Updated phrasing for clarity in chat composer."
  }
}
```

**Approval Request Contract:**
```json
{
  "locale": "pl",
  "action": "approve",
  "actor": {
    "id": "usr_reviewer_pl_01",
    "name": "Marek Nowak",
    "role": "reviewer"
  },
  "payload": {
    "review_comments": "Verified context, placeholders, and terminology. Approved."
  }
}
```

**Rejection Request Contract:**
```json
{
  "locale": "pl",
  "action": "reject",
  "actor": {
    "id": "usr_reviewer_pl_01",
    "name": "Marek Nowak",
    "role": "reviewer"
  },
  "payload": {
    "rejection_reason": "Placeholder %1$s was omitted from the translation string."
  }
}
```

---

## 4. Client Integration Strategy

1. **CLI Client:** Provided by `scripts/translation/exchange_translations.py` and `scripts/translation/apply_human_translations.py`.
2. **File-Based Workflow:** Translators without direct portal access can export pending keys to structured CSV/JSON, translate in professional CAT tools (e.g. Trados, memoQ, Crowdin), and re-import via the exchange CLI.
3. **Web Portal Ready:** The REST data contracts above can be hosted as local FastAPI/Node.js endpoints or serverless functions when an interactive web UI is deployed.
