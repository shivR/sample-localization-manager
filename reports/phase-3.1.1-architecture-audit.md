# Phase 3.1.1: Translation Store Architecture Audit Report

**Workspace Root**: `/Users/shivvaishnav/Documents/Projects/ethos/`  
**Repository**: `ethos-localization`  
**Baseline Commit**: `a2dcb6d`  
**Execution Timestamp**: `2026-11-06T22:50:00Z`  
**Master Catalog Reference**: `catalog/master-catalog.json` (SHA-256: `26da2a657d1cdf991a7a36cdebae35daf7a66a253e24126df1542889d4f0a495`)  
**Audit Deliverables**:
- [`reports/phase-3.1.1-architecture-audit.md`](file:///Users/shivvaishnav/Documents/Projects/ethos/ethos-localization/reports/phase-3.1.1-architecture-audit.md)
- [`reports/content-classification-audit.json`](file:///Users/shivvaishnav/Documents/Projects/ethos/ethos-localization/reports/content-classification-audit.json)
- [`reports/phase-3.1.1-validation.json`](file:///Users/shivvaishnav/Documents/Projects/ethos/ethos-localization/reports/phase-3.1.1-validation.json)

---

## 1. Executive Summary

Phase 3.1.1 performs a comprehensive architectural audit of the translation store established in Phase 3.1 prior to starting AI translation generation.

### Primary Audit Finding & Correction:
In Phase 3.1, all 604 approved semantic keys from `catalog/master-catalog.json` were placed directly into the global client translation bundles (`locales/*/bundle.json`), tagged with a metadata flag. The Phase 3.1.1 audit establishes that **researcher-authored study content, runtime parameters, and technical placeholders must not be bundled into static global UI language bundles**. 

Every one of the 604 master catalog keys has been audited against its original source code references, layouts, and contextual usages, and classified into four mutually exclusive categories:
- **`GLOBAL_UI`**: **509 keys** (Eligible for global UI bundles)
- **`RESEARCHER_CONTENT`**: **80 keys** (Segregated into dedicated researcher content storage)
- **`RUNTIME_PARAMETER`**: **11 keys** (Excluded from translation values)
- **`TECHNICAL`**: **4 keys** (Excluded from translation values)

All five locale bundles (`en`, `id`, `vi`, `th`, `pl`) have been corrected to contain **precisely the 509 eligible `GLOBAL_UI` keys**, while the 80 researcher content keys have been safely preserved in `translation-store/researcher-content/catalog.json` under an independent dynamic study delivery design.

Neither mobile repository (`iosv2/` or `androidv2/`) has been modified. No Firebase deployment or remote Git push was performed.

---

## 2. Content Classification Audit

All 604 records in `catalog/master-catalog.json` were inspected and mapped to exactly one category:

```
[ Master Catalog: 604 Approved Keys ]
  ├── GLOBAL_UI: 509 keys (84.3%) ───────► translation-store/locales/*/bundle.json
  ├── RESEARCHER_CONTENT: 80 keys (13.2%) ─► translation-store/researcher-content/catalog.json
  ├── RUNTIME_PARAMETER: 11 keys (1.8%) ──► Excluded from translation values
  └── TECHNICAL: 4 keys (0.7%) ───────────► Excluded from translation values
```

### Classification Breakdown:

| Category | Count | Bundle Eligible | Description & Typical Source Usage |
|---|---|---|---|
| **`GLOBAL_UI`** | **509** | **YES** | Application chrome, navigation tabs (`My Tasks`, `Workspaces`), action buttons (`Submit`, `Cancel`, `New Entry`, `View Entry`), system alert dialogs (`Error`, `Please enter a valid email`), media controls (`Camera`, `Record`, `Play`), and control accessibility labels. |
| **`RESEARCHER_CONTENT`** | **80** | **NO** | Study content authored by researchers/moderators: survey question templates, Likert scales, option choices (`Other (please specify)`, `None of the above`), moderator welcome/pause dialogs, participant tour guides (`guide1`–`guide20`), and mock study descriptions. |
| **`RUNTIME_PARAMETER`** | **11** | **NO** | Dynamic values and templates supplied by application logic: injected runtime URL templates (`heat_map_desktop_notice`, `screen_recording_desktop_notice`), counter templates (`%1$d of %2$d completed`), and hardcoded layout placeholders (`00:00:00`, `00:00`, `1.0x`, `9+`, `+1`, `RS`, `M`). |
| **`TECHNICAL`** | **4** | **NO** | Non-user-facing or non-translatable records: Android Material Design sample text (`large_text`), Xcode storyboard placeholder text (`lorem_ipsum_dolor_sit`), default storyboard title (`root_view_controller`), and raw format pattern string (`%@: %@`). |
| **Total** | **604** | — | **100% of master catalog keys accounted for.** |

The detailed key-by-key audit and rationale is persisted in [`reports/content-classification-audit.json`](file:///Users/shivvaishnav/Documents/Projects/ethos/ethos-localization/reports/content-classification-audit.json).

---

## 3. Bundle Eligibility & Segregation Architecture

### A. Global UI Bundles (`locales/*/bundle.json`)
The five active language bundles now contain **precisely 509 keys**:
- **English (`en`)**: 509 keys, status `APPROVED`, `revision: 1`, 100.0% coverage.
- **Indonesian (`id`)**: 509 keys, status `NOT_TRANSLATED`, `translated_text: null`, `revision: 0`, 0.0% coverage.
- **Vietnamese (`vi`)**: 509 keys, status `NOT_TRANSLATED`, `translated_text: null`, `revision: 0`, 0.0% coverage.
- **Thai (`th`)**: 509 keys, status `NOT_TRANSLATED`, `translated_text: null`, `revision: 0`, 0.0% coverage.
- **Polish (`pl`)**: 509 keys, status `NOT_TRANSLATED`, `translated_text: null`, `revision: 0`, 0.0% coverage.

### B. Segregated Researcher Content Storage (`researcher-content/`)
The 80 researcher content keys are preserved with complete source references in [`translation-store/researcher-content/catalog.json`](file:///Users/shivvaishnav/Documents/Projects/ethos/ethos-localization/translation-store/researcher-content/catalog.json).

#### Architectural Design for Researcher Content:
1. **Dynamic Delivery**: Decoupled from static mobile client builds. Delivered dynamically at runtime via the EthOS Study API (`/api/v1/studies/{study_id}/locales/{locale}/content.json`).
2. **Study-Scoped Versioning**: Versioned independently per `study_id` or `survey_id` rather than monolithic mobile app release versions.
3. **Researcher Workflow**: Study creators author questions in their native language in the EthOS Web CMS; market translations are managed per study campaign rather than embedded in client binaries.
4. **Safety Invariant**: Zero researcher content translations are generated in this phase.

---

## 4. Lifecycle Separation Verification

The audit confirms strict independence between key lifecycle, translation lifecycle, and English approval:

1. **Catalog Key Lifecycle**: All 604 keys in the master catalog remain `approved`.
2. **Translation Lifecycle**:
   - English source strings are marked `APPROVED` as the baseline.
   - Target languages (`id`, `vi`, `th`, `pl`) remain `NOT_TRANSLATED`.
   - Target `translated_text` is `null` across all 2,036 target records.
   - Target `reviewer_status` is `NOT_REVIEWED`.
   - **Zero Bleed**: English baseline approval does not cause target-language records to be marked approved.
3. **Hash Integrity & Stale-State Mechanism**:
   - Every record carries the 64-character SHA-256 `source_hash` matching the master catalog.
   - Any modification to English source text triggers hash mismatch, transitioning translations to `STALE` without silent overwrite.

---

## 5. Translation Memory (TM) Audit

The translation memory store ([`metadata/translation-memory.json`](file:///Users/shivvaishnav/Documents/Projects/ethos/ethos-localization/translation-store/metadata/translation-memory.json)) was inspected:

1. **Scope Filtering**: Filtered from 603 segments down to **precisely 509 segments** corresponding strictly to the eligible `GLOBAL_UI` keys.
2. **Zero Contamination**: 0 researcher content, 0 runtime parameters, and 0 technical placeholders exist in global UI translation memory.
3. **Semantic Disambiguation**:
   - `chat.composer.send` ("Send" - chat composer action)
   - `chat.btn.next_step` ("Send" - proceed to next step in workflow)
   These two keys are maintained in separate, distinct TM segments to enforce the authoritative Phase 2.2.4 human decision and prevent cross-action contamination.
4. **Policy Enforcement**: `require_semantic_context_match: true` is enforced across all segments.

---

## 6. Language & Pluralization Framework

The language metadata ([`metadata/languages.json`](file:///Users/shivvaishnav/Documents/Projects/ethos/ethos-localization/translation-store/metadata/languages.json)) was reviewed and validated:

1. **English (`en`)**: Source locale. CLDR cardinal forms: `one`, `other`.
2. **Indonesian (`id`)**: Target locale. Single invariant form (`other`). Reduplication or numeral classifiers used when context requires plural emphasis.
3. **Vietnamese (`vi`)**: Target locale. Single invariant form (`other`).
4. **Thai (`th`)**: Target locale. Invariant noun forms (`other`). Layout engines verified to require dictionary-based word segmentation for line-breaking.
5. **Polish (`pl`)**: Target locale. Slavic tri-form declension verified:
   - `one`: $n = 1$
   - `few`: $n \pmod{10} \in [2, 4]$ and $n \pmod{100} \notin [12, 14]$
   - `many`: $n \ne 1$ and ($n \pmod{10} \in [0, 1]$ or $n \pmod{10} \in [5, 9]$ or $n \pmod{100} \in [12, 14]$)
   - `other`: fractions/decimals
6. **Arabic (`ar`) Roadmap**: Preserved in `roadmap_locales` with RTL bidirectional isolation and 6 CLDR plural forms (`zero`, `one`, `two`, `few`, `many`, `other`). Zero Arabic translations generated.

---

## 7. Updated Checksums & Manifest Metrics

| Locale | Role | Total Keys | Approved | Untranslated | Coverage | Payload SHA-256 Checksum | Bundle File SHA-256 Checksum |
|---|---|---|---|---|---|---|---|
| **`en`** | Source | 509 | 509 | 0 | 100.0% | `b5aa283dfa219d23124eb552149a6e3a4569a43c675f2f6b4cc54b1f96c831b2` | `e03c4ed9192ac189091c6112a0557eccdb08eb55ad5c73bac99780664bc4f894` |
| **`id`** | Target | 509 | 0 | 509 | 0.0% | `0baa25e850bb86af4e7a60e0702770987e57e201c8e2585a0910d8c6347de267` | `44bdb492410a3da0e9ab017cc3ef77c1ae7ae16c0041d307b49c4c38c92b553d` |
| **`vi`** | Target | 509 | 0 | 509 | 0.0% | `4a6b6a377a6876e9a5c8082853b360b935804df83971ddfaf00432628eade2af` | `e87e6af78da94a43fbfc1b2c66b57946d89716f476d460595f7fe152c44a2574` |
| **`th`** | Target | 509 | 0 | 509 | 0.0% | `27e849d4caee8286dde488217557528bc112ff6e5471f1be1bc13c24dd1b0581` | `441ab2d6aaa1f80b1fb2c932fadfcf5319cf75a95406d12c950eae0ec35b8bef` |
| **`pl`** | Target | 509 | 0 | 509 | 0.0% | `a4c3999cfca4c125d0b4c5073f3de333471d6834f91ed5842e0c5850e0dca07a` | `108c72f796726c858a3932136913767831198458da64f8cbd6bd32176b8412ef` |

The distribution manifest ([`manifests/development.json`](file:///Users/shivvaishnav/Documents/Projects/ethos/ethos-localization/translation-store/manifests/development.json)) and coverage report ([`reports/translation-coverage-baseline.json`](file:///Users/shivvaishnav/Documents/Projects/ethos/ethos-localization/reports/translation-coverage-baseline.json)) have been updated with these audited metrics.

---

## 8. Validation Suite Results

Both verification engines were updated and executed:

```bash
python3 scripts/translation/validate_bundles.py
python3 scripts/translation/check_source_hashes.py
```

### Results Summary:
- **Master Catalog Integrity**: Verified (SHA-256 `26da2a657d1cdf991a7a36cdebae35daf7a66a253e24126df1542889d4f0a495`, 604 keys, 0 drift).
- **Classification Accounting**: 509 `GLOBAL_UI`, 80 `RESEARCHER_CONTENT`, 11 `RUNTIME_PARAMETER`, 4 `TECHNICAL` (100% accounted for).
- **Bundle Purity**: Verified that all 5 locale bundles contain strictly the 509 eligible `GLOBAL_UI` keys with 0 forbidden keys.
- **Draft-07 Schemas**: All schemas validated.
- **Source Hash Parity**: 2,625 records checked (2,545 bundle records + 80 researcher content records). **0 mismatches, 100% parity**.

---

## 9. Phase 3.1.1 Deliverables Checklist

- [x] [`reports/phase-3.1.1-architecture-audit.md`](file:///Users/shivvaishnav/Documents/Projects/ethos/ethos-localization/reports/phase-3.1.1-architecture-audit.md)
- [x] [`reports/content-classification-audit.json`](file:///Users/shivvaishnav/Documents/Projects/ethos/ethos-localization/reports/content-classification-audit.json)
- [x] [`reports/phase-3.1.1-validation.json`](file:///Users/shivvaishnav/Documents/Projects/ethos/ethos-localization/reports/phase-3.1.1-validation.json)
- [x] [`reports/translation-coverage-baseline.json`](file:///Users/shivvaishnav/Documents/Projects/ethos/ethos-localization/reports/translation-coverage-baseline.json)
- [x] [`translation-store/locales/*/bundle.json`](file:///Users/shivvaishnav/Documents/Projects/ethos/ethos-localization/translation-store/locales/) (509 eligible keys each)
- [x] [`translation-store/researcher-content/catalog.json`](file:///Users/shivvaishnav/Documents/Projects/ethos/ethos-localization/translation-store/researcher-content/catalog.json) (80 segregated keys)
- [x] [`translation-store/researcher-content/README.md`](file:///Users/shivvaishnav/Documents/Projects/ethos/ethos-localization/translation-store/researcher-content/README.md)
- [x] [`translation-store/metadata/translation-memory.json`](file:///Users/shivvaishnav/Documents/Projects/ethos/ethos-localization/translation-store/metadata/translation-memory.json) (509 UI segments)
- [x] [`translation-store/metadata/translation-status.json`](file:///Users/shivvaishnav/Documents/Projects/ethos/ethos-localization/translation-store/metadata/translation-status.json)
- [x] [`translation-store/manifests/development.json`](file:///Users/shivvaishnav/Documents/Projects/ethos/ethos-localization/translation-store/manifests/development.json)
- [x] [`translation-store/README.md`](file:///Users/shivvaishnav/Documents/Projects/ethos/ethos-localization/translation-store/README.md)
- [x] [`scripts/translation/validate_bundles.py`](file:///Users/shivvaishnav/Documents/Projects/ethos/ethos-localization/scripts/translation/validate_bundles.py)
- [x] [`scripts/translation/check_source_hashes.py`](file:///Users/shivvaishnav/Documents/Projects/ethos/ethos-localization/scripts/translation/check_source_hashes.py)
- [x] [`scripts/translation/initialize_store.py`](file:///Users/shivvaishnav/Documents/Projects/ethos/ethos-localization/scripts/translation/initialize_store.py)
