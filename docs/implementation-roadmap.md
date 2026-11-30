# EthOS Localization Implementation Roadmap

This document outlines the phased roadmap for building, operationalizing, and rolling out the EthOS Central Localization Framework across iOS and Android platforms.

---

## Roadmap Phases Overview

```mermaid
flowchart LR
    P1["Phase 1: Workspace & Audit Ingestion"] --> P2["Phase 2: Reconciliation & Master Catalog"]
    P2 --> P3["Phase 3: Translation Engine & QA"]
    P3 --> P4["Phase 4: Runtime & Publishing"]
    P4 --> P5["Phase 5: CI/CD & Drift Prevention"]
```

---

## Phase 1: Workspace Foundation & Audit Ingestion (Current Phase)

**Goal:** Establish the independent central repository, define directory topology, document boundaries, and ingest audit baselines.

- [x] **Task 1.1**: Establish `ethos-localization` repository alongside `iosv2` and `androidv2`.
- [x] **Task 1.2**: Initialize directory hierarchy (`catalog/`, `source/`, `translations/`, `glossary/`, `schemas/`, `scripts/`, `workflows/`, `docs/`, `reports/`).
- [x] **Task 1.3**: Author initial architectural documentation (`workspace-architecture.md`, `repository-boundaries.md`, `implementation-roadmap.md`).
- [ ] **Task 1.4**: Ingest existing audit artifacts:
  - Ingest `iosv2/ethos-localization-audit/` into `ethos-localization/source/ios/`.
  - Ingest `androidv2/ethos-localization-audit/` into `ethos-localization/source/android/`.
- [ ] **Task 1.5**: Author baseline JSON Schemas for semantic keys, catalog, and distribution bundles.

---

## Phase 2: Cross-Platform Reconciliation & Canonical Catalog

**Goal:** Merge iOS and Android string inventories into a unified, deduplicated semantic key catalog.

- [ ] **Task 2.1: Semantic Matching Engine**:
  - Implement reconciliation script (`scripts/reconcile/match_platforms.py`).
  - Match strings by exact text equivalence, normalized token similarity, and screen/module affinity.
- [ ] **Task 2.2: Canonical Key Architecture**:
  - Map iOS keys (e.g. `kSubmitButton`, `Login`) and Android keys (e.g. `login_submit_btn`) to semantic dot-notation keys (e.g. `auth.login.btn_submit`).
  - Document bidirectional lookup tables in `catalog/master-catalog.json`.
- [ ] **Task 2.3: Duplicate & Conflict Resolution**:
  - Reconcile 238 duplicate candidate groups on iOS and 339 duplicate groups on Android into shared semantic entries.
  - Establish disambiguation rules for identical text with different UI context (e.g., `"Cancel"` button vs `"Cancel"` subscription action).
- [ ] **Task 2.4: Glossary & Terminology Baseline**:
  - Author `glossary/terms.json` capturing brand names, trademarks, non-translatable tokens (e.g., `EthOS`, `V2`, token variables).
  - Define style guidelines for punctuation, capitalization, and tone.

---

## Phase 3: Translation Pipeline & Quality Assurance

**Goal:** Establish translation records for all target locales with comprehensive validation and quality gating.

- [ ] **Task 3.1: Locale Record Storage**:
  - Structure `translations/` directory with records for:
    - English (`en`) — Canonical baseline
    - Indonesian (`id`) — Target tier 1
    - Vietnamese (`vi`) — Target tier 1
    - Thai (`th`) — Target tier 1
    - Polish (`pl`) — Target tier 1
- [ ] **Task 3.2: Translation Generation Pipeline**:
  - Implement automated translation hook (`scripts/translate/generate_translations.py`) using LLM / Translation APIs.
  - Apply glossary restrictions to avoid translating protected terms.
- [ ] **Task 3.3: Strict Validation Engine**:
  - Implement `scripts/validate/lint_translations.py` validating:
    - **Placeholder symmetry**: Ensure variable tokens (`%@`, `%s`, `%1$s`, `{count}`) match across baseline and translation.
    - **Character encoding**: UTF-8 validation, unescaped character checks.
    - **Length variance**: Flag translations exceeding 150% of English length to avoid mobile UI clipping.
    - **Completeness**: Assert 100% key coverage for each target locale.

---

## Phase 4: Runtime Integration & Dual-Mode Publishing

**Goal:** Package translations for dynamic over-the-air delivery via Firebase and compile native fallback bundles.

- [x] **Task 4.1: Distribution Packaging**:
  - Implement `scripts/publish/generate_release_bundle.py` generating optimized JSON bundles per locale.
- [x] **Task 4.2: Firebase Remote Config / CDN Integration**:
  - Configure Storage upload scripts and Realtime Database manifest publishing targeting:
    - Development environment: `ethos-dev-cb87f`
    - Staging environment: `ethos-chat`
    - Production environment: `ethosapp-11363`
- [x] **Task 4.3: Native Fallback Exporters**:
  - Implement export to iOS format: `Localizable.strings` (`scripts/publish/export_native_fallbacks.py`).
  - Implement export to Android format: `strings_ethos.xml` with proper Android XML escaping (`\'`, `\"`, `&amp;`).
- [x] **Task 4.4: Mobile Client Runtime Specifications**:
  - Formalize SDK / Manager integration guide for iOS (`EthOSLocalizationManager`).
  - Formalize SDK / Manager integration guide for Android (`EthOSLocalizationProvider`).

---

## Phase 5: CI/CD Automation & Ongoing Drift Detection

**Goal:** Automate synchronization, PR gating, and release bundle publishing.

- [x] **Task 5.1: Automated PR Gating (`.github/workflows/validate-pr.yml`)**:
  - Run schema validation, source hash checks, and bundle linters on every pull request to `ethos-localization`.
- [x] **Task 5.2: Platform Drift Detection (`.github/workflows/detect-drift.yml`)**:
  - Scheduled workflow scanning comparing newly added strings in `iosv2` and `androidv2` against `master-catalog.json`.
- [x] **Task 5.3: Automated Publishing Workflow (`.github/workflows/publish.yml`)**:
  - Workflow dispatch publishing pipeline validating, compiling, and deploying remote bundles to Firebase Staging and Production.
