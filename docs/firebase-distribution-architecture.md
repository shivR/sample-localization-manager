# EthOS Firebase Localization Distribution and Publishing Architecture

**Version:** 1.0.0  
**Status:** Approved Architecture Specification  
**Classification:** Core Distribution Architecture  
**Central Repository:** `ethos-localization`  

---

## 1. Architectural Principles

The EthOS localization architecture strictly separates the **Source of Truth** from the **Delivery & Distribution Layer**:

```
+-------------------------------------------------------+
|                CENTRAL GIT REPOSITORY                 |
|                  (ethos-localization)                 |
|                                                       |
|  * Master Catalog (Approved Semantic Keys)            |
|  * Translation Store (Human Linguist Bundles)         |
|  * Governance (Roles, Permissions, Audit Log)         |
|  * Release History & Immutable Metadata               |
+---------------------------+---------------------------+
                            |
           [Deterministic Release Pipeline]
        (Validate -> Compile -> Verify -> Sign)
                            |
                            v
+-------------------------------------------------------+
|              FIREBASE DISTRIBUTION LAYER              |
|             (Delivery & Edge Caching Only)            |
|                                                       |
|  +--------------------------+  +-------------------+  |
|  |  Firebase Realtime DB    |  |  Firebase Storage |  |
|  |  (Dynamic Manifest)      |  |  (Immutable       |  |
|  |  * Active locale version |  |   Version Bundles)|  |
|  |  * SHA-256 Checksums     |  |  * bundle.json    |  |
|  |  * Rollback pointers     |  |  * Cache: 1 year  |  |
|  +--------------------------+  +-------------------+  |
+-------------------------------------------------------+
                            |
           [Authenticated Read-Only App Check]
                            |
                            v
+-------------------------------------------------------+
|                  MOBILE APPLICATIONS                  |
|                   (iOS & Android)                     |
|                                                       |
|  * Local embedded fallback bundles (compile-time)     |
|  * Dynamic manifest polling on launch / resume        |
|  * Immutable bundle caching (ETag / SHA-256 verified) |
|  * Real-time localized UI rendering                   |
+-------------------------------------------------------+
```

### Invariants

1. **Git is Sovereign:** No translation is ever authored, modified, or approved inside Firebase. All changes originate in `ethos-localization` via audited human review.
2. **Delivery-Only Firebase:** Firebase Realtime Database and Cloud Storage serve solely as an edge-distribution CDN. If the Firebase layer is entirely wiped, it can be regenerated deterministically from Git.
3. **Zero Secrets in Clients:** Mobile applications receive no publishing, administrative, or service account credentials. Mobile clients authenticate using Firebase App Check and participant session tokens for read-only access.
4. **Environment Isolation:** Development, staging, and production environments utilize separate Firebase projects (`ethos-dev-cb87f`, `ethos-chat`, `ethosapp-11363`) as the sole isolation boundary. Redundant environment tokens in storage and database paths have been eliminated. Client applications connect to identical resource paths (`/localization` in Realtime Database and `localization/locales/...` in Cloud Storage) within their target project.

---

## 2. Environment Architecture

Three discrete tiers ensure that developmental changes, linguist previews, and production releases never collide:

| Attribute | Development (`development`) | Staging (`staging`) | Production (`production`) |
|---|---|---|---|
| **Purpose** | Pipeline integration & testing | QA verification & linguistic validation | Live end-user delivery |
| **Firebase Project** | `ethos-dev-cb87f` | `ethos-chat` | `ethosapp-11363` |
| **Storage Bucket** | `ethos-dev-cb87f.appspot.com` | `ethos-chat.appspot.com` | `ethosapp-11363.appspot.com` |
| **Database URL** | `https://ethos-dev-cb87f.firebaseio.com` | `https://ethos-chat.firebaseio.com` | `https://ethosapp-11363.firebaseio.com` |
| **Storage Root** | `localization/locales/` | `localization/locales/` | `localization/locales/` |
| **Database Path** | `/localization` | `/localization` | `/localization` |
| **Publisher Role** | `ci_publisher`, `administrator` | `administrator` | `administrator` (Dual-Control) |
| **Manifest State** | `translation-store/releases/development/` | `translation-store/releases/staging/` | `translation-store/releases/production/` |

---

## 3. Bundle Generation Engine

The release compiler (`scripts/publish/generate_release_bundle.py`) deterministically transforms audited translation store records into client-optimized runtime bundles.

### Compilation Rules

1. **Strict Approval Gating:**
   - Only keys with `translation_status == "APPROVED"` (or `"PUBLISHED"`) are included in target translations.
   - Keys in `NOT_TRANSLATED`, `DRAFT`, `IN_REVIEW`, `EXISTING_TRANSLATION`, `NEEDS_REVIEW`, `REJECTED`, or `STALE` states are strictly excluded.
2. **Zero AI Translations:**
   - Any record with `translator_type == "AI_LLM"` is rejected with an assertion error.
3. **Content Classification Enforcement:**
   - Only the 509 approved `GLOBAL_UI` semantic keys are eligible for global bundles.
   - All 80 `RESEARCHER_CONTENT` keys remain segregated in `researcher-content/catalog.json`.
   - Runtime parameters (11 keys) and technical identifiers (4 keys) are excluded.
4. **Placeholder & Format Preservation:**
   - Positional placeholders (`{0}`, `{1}`), printf specifiers (`%@`, `%d`), and named ICU parameters are verified against English source text.
5. **Coverage Integrity:**
   - Accurate calculation of `approved_keys_count` and `coverage_percent`.
   - When target keys are missing, the generator never invents filler text or duplicates English source text into target fields. Missing keys fall back to English at runtime.

---

## 4. Independent Semantic Versioning

Version numbers are tracked independently per locale:

```
locales/en/1.0.0/bundle.json
locales/id/1.0.0/bundle.json
locales/vi/1.0.0/bundle.json
locales/th/1.0.0/bundle.json
locales/pl/1.0.0/bundle.json
```

### SemVer Increment Rules

- **PATCH (`X.Y.Z+1`):** Typographical corrections, punctuation fixes, or wording refinements that preserve original meaning and key associations.
- **MINOR (`X.Y+1.0`):** New translations added to the bundle, resolving previously pending or untranslated keys in a backward-compatible manner.
- **MAJOR (`X+1.0.0`):** Breaking structural changes, renamed semantic keys, or schema modifications requiring mobile client updates.

---

## 5. Firebase Database Manifest Architecture

The manifest residing at `/localization` acts as the lightweight pointer table that mobile applications query on startup.

### Database JSON Structure

```json
{
  "schema_version": "1.0.0",
  "environment": "production",
  "default_locale": "en",
  "updated_at": "2026-11-09T19:00:00Z",
  "source_catalog_version": "1.0.0",
  "source_catalog_sha256": "26da2a657d1cdf991a7a36cdebae35daf7a66a253e24126df1542889d4f0a495",
  "locales": {
    "en": {
      "locale": "en",
      "version": "1.0.0",
      "path": "localization/locales/en/1.0.0/bundle.json",
      "checksum": "e03c4ed9192ac189091c6112a0557eccdb08eb55ad5c73bac99780664bc4f894",
      "payload_hash": "b5aa283dfa219d23124eb552149a6e3a4569a43c675f2f6b4cc54b1f96c831b2",
      "status": "ACTIVE",
      "coverage_percent": 100.0,
      "approved_keys_count": 509,
      "total_catalog_keys": 509,
      "published_at": "2026-11-09T19:00:00Z",
      "publisher_id": "service-account-ci",
      "min_client_version": "2.0.0",
      "previous_version": null,
      "rollback_metadata": {
        "is_rollback": false,
        "rolled_back_at": null,
        "rolled_back_from": null,
        "reason": null,
        "actor": null
      }
    },
    "th": {
      "locale": "th",
      "version": "1.0.0",
      "path": "localization/locales/th/1.0.0/bundle.json",
      "checksum": "d25eb29cf0678fdf9c3b6ff587eb439a0cbf5dcc7d78ddb2458163cdad236a54",
      "payload_hash": "2eff8bf938b5437e55a793f587f40a550d0b4bffe039252b5047bfa6e79e59da",
      "status": "ACTIVE",
      "coverage_percent": 0.0,
      "approved_keys_count": 0,
      "total_catalog_keys": 509,
      "published_at": "2026-11-09T19:00:00Z",
      "publisher_id": "service-account-ci",
      "min_client_version": "2.0.0",
      "previous_version": null,
      "rollback_metadata": {
        "is_rollback": false,
        "rolled_back_at": null,
        "rolled_back_from": null,
        "reason": null,
        "actor": null
      }
    }
  }
}
```

---

## 6. Atomic Publishing Sequence (10-Step Invariant)

To guarantee that corrupt, unverified, or mismatched bundles are never served to clients, the publisher CLI executes this exact sequential protocol:

```mermaid
flowchart TD
    S1["1. Validate Source Catalog\n(SHA-256 & 604 keys)"] --> S2["2. Validate Approval Status\n(Only APPROVED/PUBLISHED)"]
    S2 --> S3["3. Generate Locale Bundles\n(Deterministic JSON compilation)"]
    S3 --> S4["4. Validate JSON Schemas\n(Draft-07 Conformance)"]
    S4 --> S5["5. Validate Placeholders & Plurals\n(ICU & printf integrity)"]
    S5 --> S6["6. Calculate Checksums\n(SHA-256 Payload & Bundle)"]
    S6 --> S7["7. Upload Immutable Bundle\n(Firebase Cloud Storage)"]
    S7 --> S8["8. Read-Back Verification\n(Download & verify SHA-256 match)"]
    S8 -->|Match Verified| S9["9. Atomic Manifest Update\n(Firebase Database write)"]
    S8 -->|Mismatch / Failure| ABORT["ABORT PUBLISH\n(Manifest unchanged, version inactive)"]
    S9 --> S10["10. Record Audit & History\n(Append to release history ledger)"]
```

If any step fails, execution halts immediately. The database manifest remains untouched, ensuring zero downtime and preventing client crashes.

---

## 7. Rollback Architecture

If an unexpected linguistic or rendering issue occurs post-publication:

1. **Safety Guarantee:** Existing immutable storage objects are **never deleted**.
2. **Version Selection:** The administrator selects a previously verified semantic version from release history.
3. **Storage Pre-Verification:** The rollback tool downloads the target previous version from Storage and recalculates its SHA-256 digest to confirm integrity.
4. **Atomic Pointer Switch:** Only the affected locale entry in the database manifest is updated:
   - `version` reverts to target version.
   - `path` points to target version bundle.
   - `checksum` updated to target version checksum.
   - `status` set to `"ACTIVE"`.
   - `rollback_metadata.is_rollback` set to `true`.
   - `rollback_metadata.rolled_back_from` records the rolled-back version.
   - `rollback_metadata.reason` and `actor` recorded.
5. **Audit Logging:** The rollback event is appended to `translation-store/releases/history.json` and `governance/audit-log.json`.

---

## 8. Security Architecture & Access Control

### Firebase App Check Enforcement
All client reads to Realtime Database and Cloud Storage require a valid **Firebase App Check** token (DeviceCheck / App Attest on iOS, Play Integrity on Android). This blocks unauthorized web scraping, DDoS attacks, and API abuse.

### Least-Privilege Publisher Identities
- **Mobile Applications:** Authenticated read-only access. Write permission is blocked by security rules (`.write: false` or `write: if false`).
- **CI / Publishing Agents:** Restricted service identities authenticated via Google Cloud Workload Identity Federation or secured environment variables. Writes are allowed only to the designated environment path.
- **Dual-Control Admin:** In staging and production, publication requires dual-control administrator review.

---

## 9. Current Translation Coverage Handling

Based on the Phase 3.2.1 consolidation:
- **English (`en`):** 509 approved source keys (100% coverage).
- **Indonesian (`id`):** 3 existing translations (`EXISTING_TRANSLATION`), 506 untranslated. Approved: 0 (0.0%).
- **Vietnamese (`vi`):** 3 existing translations (`EXISTING_TRANSLATION`), 506 untranslated. Approved: 0 (0.0%).
- **Thai (`th`):** 40 existing translations, 8 requiring review (`NEEDS_REVIEW`), 461 untranslated. Approved: 0 (0.0%).
- **Polish (`pl`):** 40 existing translations, 8 requiring review (`NEEDS_REVIEW`), 461 untranslated. Approved: 0 (0.0%).

### Policy Enforcement
- Existing translations from legacy repos are **not assumed to be approved**.
- The 8 `NEEDS_REVIEW` items per Thai and Polish are strictly excluded.
- Target locale bundles are generated with `approved_keys_count: 0`, `coverage_percent: 0.0`, and empty `strings: {}`.
- Mobile clients load the bundle, see `fallback_locale: "en"`, and smoothly fall back to English strings for all unapproved keys.
- Once human linguists review and approve target keys through the Phase 3.3 workflow, new minor releases (e.g. `1.1.0`) will automatically incorporate the approved strings.
