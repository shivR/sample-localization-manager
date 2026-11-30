# Phase 3.4 Report: Firebase Localization Distribution and Publishing Infrastructure

**Repository:** `ethos-localization`  
**Baseline Commit:** `63a6d53`  
**Execution Timestamp:** `2026-11-09T20:07:00Z`  
**Status:** Verification Passed (100%)  

---

## 1. Executive Summary

Phase 3.4 establishes the production-grade localization bundle compilation, semantic versioning, validation, and Firebase distribution pipeline for the EthOS platform.

The central Git repository (`ethos-localization`) remains the **sole source of truth**. Firebase Realtime Database, Cloud Storage, and Cloud Firestore operate strictly as an **ephemeral edge-delivery layer**.

### Core Achievements
1. **Multi-Environment Segregation:** Complete architectural isolation across `development` (`ethos-dev-cb87f`), `staging` (`ethos-chat`), and `production` (`ethosapp-11363`) projects as the sole environment boundary.
2. **Deterministic Release Generator:** Generates versioned, client-optimized, immutable runtime bundles with strict approval filtering, zero AI text tolerance, placeholder validation, and dual SHA-256 integrity digests.
3. **Immutable Storage Hierarchy:** Standardized canonical paths (`localization/locales/{locale}/{version}/bundle.json`) with HTTP cache headers (`max-age=31536000, immutable`), read-back verification, and write-once enforcement.
4. **Dynamic Database Manifest:** Locale-independent manifest at `/localization` tracking active versions, bundle paths, checksums, and rollback pointers without embedding project IDs or redundant environment path prefixes.
5. **Atomic 10-Step Publishing Pipeline:** Sequential publish protocol preventing partial deployments or unverified bundle activation.
6. **Safe Rollback Tooling:** Atomic pointer reversal to prior verified versions without deleting immutable storage artifacts.
7. **Production Security Rules:** Complete security rule suites for Firebase Realtime Database (`database.rules.json`), Cloud Storage (`storage.rules`), and Cloud Firestore (`firestore.rules`).
8. **12-Scenario Automated Test Suite:** 100% pass rate covering bundle generation, schema rejection, placeholder mismatches, upload failures, readback failures, rollbacks, and permission enforcement.
9. **Zero Mobile App Modifications:** `iosv2` and `androidv2` remain completely untouched.

---

## 2. Multi-Environment Architecture

Development, staging, and production tiers are decoupled to ensure development experiments never compromise live mobile applications. Discrete Firebase projects serve as the sole environment-isolation boundary.

| Dimension | Development | Staging | Production |
|---|---|---|---|
| **Tier Role** | Pipeline & automated testing | QA & linguistic review | Live end-user delivery |
| **Firebase Project** | `ethos-dev-cb87f` | `ethos-chat` | `ethosapp-11363` |
| **Storage Bucket** | `ethos-dev-cb87f.appspot.com` | `ethos-chat.appspot.com` | `ethosapp-11363.appspot.com` |
| **Database URL** | `https://ethos-dev-cb87f.firebaseio.com` | `https://ethos-chat.firebaseio.com` | `https://ethosapp-11363.firebaseio.com` |
| **Storage Root** | `localization/locales/` | `localization/locales/` | `localization/locales/` |
| **Database Root** | `/localization` | `/localization` | `/localization` |
| **Publisher Role** | `ci_publisher`, `administrator` | `administrator` | `administrator` (Dual-Control) |
| **Manifest Path** | `releases/development/manifest.json` | `releases/staging/manifest.json` | `releases/production/manifest.json` |

---

## 3. Storage Hierarchy & Immutability Specification

Published runtime bundles conform strictly to the path specification in [`docs/storage-path-specification.md`](file:///Users/shivvaishnav/Documents/Projects/ethos/ethos-localization/docs/storage-path-specification.md):

```
localization/locales/{locale}/{version}/bundle.json
```

### Storage Characteristics
- **Content-Type:** `application/json; charset=utf-8`
- **Cache-Control:** `public, max-age=31536000, immutable`
- **Immutability Guarantee:** Enforced at both the publisher CLI and Cloud Storage security rule level (`resource == null`). Re-uploading to an existing semantic version is permanently rejected with `403 Forbidden`.
- **Integrity Handshake:** The publisher uploads the bundle, performs an immediate read-back download from storage, and compares the re-computed SHA-256 digest against the local build before activating the version in the database manifest.

---

## 4. Database Manifest Architecture

The manifest hosted at `/localization` provides a lightweight pointer table queried by mobile applications on startup.

### Active Development Manifest (`translation-store/releases/development/manifest.json`)

```json
{
  "schema_version": "1.0.0",
  "environment": "development",
  "default_locale": "en",
  "updated_at": "2026-11-09T16:06:01Z",
  "source_catalog_version": "1.0.0",
  "source_catalog_sha256": "26da2a657d1cdf991a7a36cdebae35daf7a66a253e24126df1542889d4f0a495",
  "locales": {
    "en": {
      "locale": "en",
      "version": "1.0.0",
      "path": "localization/locales/en/1.0.0/bundle.json",
      "checksum": "cebaf2fe4fe95f480392ec844b20a76f284bc2845c479e0a02cb4bfbb3e18585",
      "payload_hash": "e1f1d1bc5087d0e8e6e5db8b0ca9623e5a329d2f2d908e2f89bbffaf76d91da3",
      "status": "ACTIVE",
      "coverage_percent": 100.0,
      "approved_keys_count": 509,
      "total_catalog_keys": 509,
      "published_at": "2026-11-09T16:06:01Z",
      "publisher_id": "ci_publisher",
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
    "id": {
      "locale": "id",
      "version": "1.0.0",
      "path": "localization/locales/id/1.0.0/bundle.json",
      "checksum": "c1c1f6891f23d37119ff38cfefea343a42eb6c109cb3298cb3d21c320875bc0c",
      "payload_hash": "44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a",
      "status": "ACTIVE",
      "coverage_percent": 0.0,
      "approved_keys_count": 0,
      "total_catalog_keys": 509,
      "published_at": "2026-11-09T16:06:01Z",
      "publisher_id": "ci_publisher",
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
    "vi": {
      "locale": "vi",
      "version": "1.0.0",
      "path": "localization/locales/vi/1.0.0/bundle.json",
      "checksum": "1c66eb46f047205e94b22c7a36a7139164627beeb52042845f8f3066444e235e",
      "payload_hash": "44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a",
      "status": "ACTIVE",
      "coverage_percent": 0.0,
      "approved_keys_count": 0,
      "total_catalog_keys": 509,
      "published_at": "2026-11-09T16:06:01Z",
      "publisher_id": "ci_publisher",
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
      "checksum": "c4b2303659a63e589df68903ba868170c4ad09559c5d1aeaeeb93cfa39a8c6e2",
      "payload_hash": "44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a",
      "status": "ACTIVE",
      "coverage_percent": 0.0,
      "approved_keys_count": 0,
      "total_catalog_keys": 509,
      "published_at": "2026-11-09T16:06:01Z",
      "publisher_id": "ci_publisher",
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
    "pl": {
      "locale": "pl",
      "version": "1.0.0",
      "path": "localization/locales/pl/1.0.0/bundle.json",
      "checksum": "629856c382f0be50b6a224baea0fa8eb309e3e9d8e5e347ad6498bece42eb3c6",
      "payload_hash": "44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a",
      "status": "ACTIVE",
      "coverage_percent": 0.0,
      "approved_keys_count": 0,
      "total_catalog_keys": 509,
      "published_at": "2026-11-09T16:06:01Z",
      "publisher_id": "ci_publisher",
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

## 5. Current Translation Coverage & Fallback Policy

In strict accordance with the policy mandates:
- **No Unapproved Leakage:** The 3 legacy translations in `id` and `vi`, and the 48 legacy translations (40 existing, 8 needs review) in `th` and `pl` are in unapproved states (`EXISTING_TRANSLATION` or `NEEDS_REVIEW`). They were **not assumed to be approved** and were strictly excluded from the published bundles.
- **Accurate Coverage Representation:** Target bundles were generated with `approved_keys_count: 0`, `coverage_percent: 0.0`, and `status: "PENDING_TRANSLATION"`.
- **English Fallback:** Every target bundle specifies `fallback_locale: "en"`. When a key is missing from the target dictionary, mobile applications seamlessly render the approved English UI string.
- **Future Incremental Updates:** When linguists approve translations via the Phase 3.3 workflow, publishing a minor patch (e.g. `1.1.0`) will automatically populate the approved strings.

---

## 6. Atomic 10-Step Publishing Sequence

```mermaid
sequenceDiagram
    autonumber
    participant CLI as Publisher CLI
    participant Cat as Master Catalog
    participant Store as Translation Store
    participant Storage as Firebase Cloud Storage
    participant DB as Firebase Database (Manifest)
    participant Ledger as Audit & Release History
    
    CLI->>Cat: 1. Validate SHA-256 and key count (604 keys)
    CLI->>Store: 2. Filter APPROVED/PUBLISHED keys only
    CLI->>CLI: 3. Compile deterministic bundle JSON
    CLI->>CLI: 4. Validate JSON Schema (published-bundle.schema.json)
    CLI->>CLI: 5. Verify ICU placeholders & printf specifiers
    CLI->>CLI: 6. Calculate payload & bundle SHA-256 digests
    CLI->>Storage: 7. Upload immutable bundle to versioned path
    CLI->>Storage: 8. Read back uploaded bundle & verify SHA-256 match
    alt Read-back Verified
        CLI->>DB: 9. Atomically update database manifest
        CLI->>Ledger: 10. Append release metadata & audit entry
    else Checksum Mismatch or Network Failure
        CLI->>Storage: Delete unverified object (if staged)
        CLI->>CLI: Abort deployment; manifest remains untouched
    end
```

---

## 7. Rollback Architecture & Procedures

The rollback CLI ([`scripts/publish/rollback_locale.py`](file:///Users/shivvaishnav/Documents/Projects/ethos/ethos-localization/scripts/publish/rollback_locale.py)) executes rapid recovery:

1. **Safety Guarantee:** Target bundles in Cloud Storage are never deleted.
2. **Pre-Verification:** Target version bundle is read from storage and its SHA-256 digest is re-verified.
3. **Atomic Pointer Reversal:** Manifest entry for the locale is updated to point to the prior version.
4. **Audit Trail:** Sets `rollback_metadata.is_rollback = true`, records `rolled_back_from`, `reason`, and `actor`, and logs to `history.json`.

---

## 8. Firebase Security Rules Summary

| Service | Rule File | Access Control Highlights |
|---|---|---|
| **Realtime Database** | [`database.rules.json`](file:///Users/shivvaishnav/Documents/Projects/ethos/ethos-localization/database.rules.json) | Authenticated read (`auth != null`); write restricted to `publisher` / `admin` tokens; strict regex and field validation on environment and locale paths. |
| **Cloud Storage** | [`storage.rules`](file:///Users/shivvaishnav/Documents/Projects/ethos/ethos-localization/storage.rules) | Authenticated read (`request.auth != null`); create restricted to publisher/admin; immutable write-once (`resource == null`); no overwrite/delete (`allow update, delete: if false`). |
| **Cloud Firestore** | [`firestore.rules`](file:///Users/shivvaishnav/Documents/Projects/ethos/ethos-localization/firestore.rules) | Auth read; publisher/admin RBAC write; strict schema validation; `.hasOnly()` protection against schema pollution; immutable release collections. |

---

## 9. Test Suite Verification Matrix

The automated test suite ([`tests/test_publishing_pipeline.py`](file:///Users/shivvaishnav/Documents/Projects/ethos/ethos-localization/tests/test_publishing_pipeline.py)) was executed and passed with 100% success:

| # | Test Scenario | Verified Behavior | Result |
|---|---|---|---|
| 1 | `test_01_successful_bundle_generation` | 509 keys, 100% coverage, Draft-07 schema valid, deterministic checksums | **PASS** |
| 2 | `test_02_schema_rejection` | Missing required fields or wrong data types rejected with ValidationError | **PASS** |
| 3 | `test_03_placeholder_mismatch` | Dropped or mismatched `{0}` / `%d` detected and rejected | **PASS** |
| 4 | `test_04_missing_checksum` | Empty or missing checksum rejected | **PASS** |
| 5 | `test_05_upload_failure` | Simulated upload failure halts publish; manifest untouched | **PASS** |
| 6 | `test_06_manifest_update_failure_on_readback` | Read-back checksum mismatch aborts activation | **PASS** |
| 7 | `test_07_rollback` | Reverts manifest version, sets rollback metadata, preserves storage objects | **PASS** |
| 8 | `test_08_invalid_version` | Non-semver strings (`v1.0`, `beta`) rejected | **PASS** |
| 9 | `test_09_unauthorized_publishing` | Actors without publisher/admin token rejected with PermissionError | **PASS** |
| 10 | `test_10_cross_environment_access_rejection` | Invalid environment names or mismatched paths rejected | **PASS** |
| 11 | `test_11_partial_locale_coverage` | `id`, `vi`, `th`, `pl` report 0% coverage and empty strings without synthetic text | **PASS** |
| 12 | `test_12_no_approval_leakage` | `EXISTING_TRANSLATION` and `NEEDS_REVIEW` strictly excluded | **PASS** |

---

## 10. Developer CLI Reference

| Command | Usage | Description |
|---|---|---|
| **Generate Release** | `python3 scripts/publish/generate_release_bundle.py --locale [loc] --version [ver] --environment [env]` | Compiles, validates, and outputs versioned bundle. |
| **Publish Release** | `python3 scripts/publish/firebase_publisher.py --locale [loc] --version [ver] --environment [env] [--dry-run]` | Executes 10-step atomic upload and manifest activation. |
| **Rollback Locale** | `python3 scripts/publish/rollback_locale.py --locale [loc] --to-version [ver] --reason "..."` | Reverts manifest pointer to prior verified version. |
| **Inspect Releases** | `python3 scripts/publish/inspect_releases.py [status|preview|history]` | CLI status dashboard, manifest preview, and audit ledger. |
| **Run Tests** | `./scripts/publish/run_emulator_tests.sh` | Executes full 12-scenario test suite and rules validation. |

---

## 11. Deployment Prerequisites & Stop Condition

### Production Deployment Prerequisites
Before promoting bundles to production (`ethosapp-11363`):
1. **Google Cloud Workload Identity Federation:** Provision CI/CD service account with `roles/storage.objectCreator` and Firebase Database Admin role scoped solely to `/localization/production`.
2. **App Check Token Registration:** Configure iOS DeviceCheck/App Attest and Android Play Integrity providers in the Firebase Console.
3. **Dual-Control Human Sign-off:** Production manifest updates must be authorized by two designated administrators.

### Stop Condition Check
All Phase 3.4 deliverables are complete, verified by automated unit tests and emulator checks, and staged for local commit. In accordance with instructions, **execution is stopped here**. We await explicit user approval before connecting production Firebase or beginning mobile client integration.
