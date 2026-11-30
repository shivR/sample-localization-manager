# Phase 3.1: Translation Store Architecture and Baseline Initialization Report

**Repository**: `ethos-localization`  
**Base Commit**: `57302c4`  
**Execution Timestamp**: `2026-11-06T22:30:00Z`  
**Master Catalog Reference**: `catalog/master-catalog.json` (`26da2a657d1cdf991a7a36cdebae35daf7a66a253e24126df1542889d4f0a495`)  
**Total Approved Semantic Keys**: 604  

---

## 1. Executive Summary

Phase 3.1 establishes the centralized, project-independent translation store architecture for EthOS within the independent `ethos-localization` repository. 

All 604 approved semantic keys established in Phase 2.2.4 have been ingested into the canonical English source baseline bundle and initialized across four target language bundles (Indonesian, Vietnamese, Thai, Polish). Target bundles have been initialized with rigorous structural metadata and `NOT_TRANSLATED` lifecycle states, without generating synthetic or machine translations in this phase.

Neither mobile application repository (`iosv2/` or `androidv2/`) has been modified. No connection to Firebase or remote Git push was performed.

---

## 2. Supported Languages & Pluralization Framework

The translation store architecture initializes 5 active languages and defines the roadmap specification for future Arabic expansion:

| Locale | Language | Native Name | Role | Status | Direction | Script | CLDR Cardinal Plural Forms |
|---|---|---|---|---|---|---|---|
| **en** | English | English | Source | Active | LTR | Latin | `one`, `other` |
| **id** | Indonesian | Bahasa Indonesia | Target | Active | LTR | Latin | `other` (single invariant form) |
| **vi** | Vietnamese | Tiếng Việt | Target | Active | LTR | Latin | `other` (single invariant form) |
| **th** | Thai | ไทย | Target | Active | LTR | Thai | `other` (classifier-based, no noun inflections) |
| **pl** | Polish | Polski | Target | Active | LTR | Latin | `one`, `few`, `many`, `other` (Slavic tri-form declension) |
| **ar** | Arabic | العربية | Roadmap | Planned | RTL | Arabic | `zero`, `one`, `two`, `few`, `many`, `other` (6-form system) |

### Linguistic & Plural Rules:
1. **Polish (`pl`) Plural Logic**:
   - `one`: $n = 1$
   - `few`: $n \pmod{10} \in [2, 4]$ and $n \pmod{100} \notin [12, 14]$
   - `many`: $n \ne 1$ and ($n \pmod{10} \in [0, 1]$ or $n \pmod{10} \in [5, 9]$ or $n \pmod{100} \in [12, 14]$)
   - `other`: fractions and decimals
2. **Thai (`th`) Characteristics**:
   - Noun phrases do not decline for plurality. Classifiers indicate quantity.
   - Text layout requires dictionary-based word breaking algorithms for mobile rendering.
3. **Arabic (`ar`) Roadmap**:
   - Registered in `metadata/languages.json`.
   - Requires bidirectional layout mirroring (RTL), isolation markers, and 6 CLDR plural forms.

---

## 3. Translation Store Structure

```
translation-store/
├── locales/
│   ├── en/bundle.json           # Canonical English source baseline (604 keys, APPROVED)
│   ├── id/bundle.json           # Indonesian target bundle (604 keys, NOT_TRANSLATED)
│   ├── vi/bundle.json           # Vietnamese target bundle (604 keys, NOT_TRANSLATED)
│   ├── th/bundle.json           # Thai target bundle (604 keys, NOT_TRANSLATED)
│   └── pl/bundle.json           # Polish target bundle (604 keys, NOT_TRANSLATED)
├── metadata/
│   ├── languages.json            # Global language registry & CLDR specifications
│   ├── translation-status.json   # Real-time localization metrics & coverage
│   ├── glossary.json             # 20 standardized domain terms & prohibited terms
│   └── translation-memory.json   # 603 contextual TM segments with strict semantic scoping
├── manifests/
│   └── development.json          # Distribution manifest ready for Firebase delivery
└── README.md                     # Architecture & operational guide
```

---

## 4. Key Metrics and Bundle Checksums

| Locale | Role | Total Keys | Approved | Translated | Untranslated | Coverage | Bundle Payload SHA-256 | Bundle File SHA-256 |
|---|---|---|---|---|---|---|---|---|
| **en** | Source | 604 | 604 | 604 | 0 | 100.0% | `6d915a2b9c48dd28fcdaed99fb937a7c7df204576a2ec3d757bca207ea649e09` | `75308aa3e8f7f0f1c1fe8e29cf6b22c6fb3bff46bcf2b5b4e7734e3810ec1b76` |
| **id** | Target | 604 | 0 | 0 | 604 | 0.0% | `fb55b75c82eac5027b8a0759021bcbf06f0f3556527f81398dd1cd3d8d15494d` | `b60239f5ab20a2705126d72e802c441478adb31ee4f274552009989e4047aea5` |
| **vi** | Target | 604 | 0 | 0 | 604 | 0.0% | `490655ee29d55aabff305378c560e8d66959e6fe6bdb97ae4a54872dfac37331` | `0592d2f726eb6032d1be10121ae02eeea63c3d8935636007620d84ffc77c7b5e` |
| **th** | Target | 604 | 0 | 0 | 604 | 0.0% | `bd1d55e476b53c388224d0f52f79d371634731a6fcdea605af94b01ab0d4823d` | `df96f2a150e13e10adb548308668153d9b37acba02f6b2d9a50ea5279ed12886` |
| **pl** | Target | 604 | 0 | 0 | 604 | 0.0% | `cfc0ec701cd62baf7894ce69962debfa746b3db4b817f4c2adb9ecf00994276c` | `03cdddac965d664348fed771471f79174e2f911a5572dcbcc2cdfccba8147de6` |

---

## 5. Architectural Invariants Enforced

1. **Strict Key Accounting**:
   - Exactly 604 semantic keys in every bundle matching `catalog/master-catalog.json`.
   - 0 extra keys, 0 missing keys, 0 duplicate keys.
2. **Project-ID Independence**:
   - Global bundles are completely agnostic of client project IDs. No project-specific namespaces or paths.
3. **Runtime Value Exclusion**:
   - `desktop_login_url`, `completed_count`, and `total_count` are preserved as declared `runtime_arguments` and are excluded from translation content.
4. **Researcher Study Content Isolation**:
   - Study prompts and template strings are tagged with `content_classification.researcher_study_content: true` to separate dynamic survey templates from core UI chrome.
5. **High-Impact Protection**:
   - Permissions, legal terms, error alerts, and consent strings are marked `high_impact: true`, requiring mandatory human linguistic sign-off.
6. **Contextual Translation Memory (TM)**:
   - 603 segments initialized in `metadata/translation-memory.json`.
   - Governed by policy `require_semantic_context_match: true` to prevent improper cross-domain reuse based solely on surface English text.
7. **Firebase Remote Delivery Compatibility**:
   - Schemas are designed for immutable Firebase Storage bundle delivery and Realtime Database manifest metadata.
   - Client access uses Firebase App Check and authenticated participant tokens; zero service-account credentials exist in mobile apps.

---

## 6. Validation and Drift Verification

Two standalone automation scripts have been implemented and executed:

### A. `scripts/translation/validate_bundles.py`
- Validated all JSON schemas against Draft-07.
- Verified schema conformance for `languages.json`, `translation-status.json`, `glossary.json`, `translation-memory.json`, and `development.json`.
- Validated all 604 keys per bundle against key completeness, payload hash, plural forms, and lifecycle invariants.
- **Result**: `PASSED` (0 errors).

### B. `scripts/translation/check_source_hashes.py`
- Checked 3,020 records across all 5 bundles against the master catalog source hashes.
- **Result**: `100% Hash Parity` (0 hash mismatches, 0 drift).

---

## 7. Deliverables Checklist

- [x] `schemas/translation-bundle.schema.json`
- [x] `schemas/language-metadata.schema.json`
- [x] `schemas/translation-memory.schema.json`
- [x] `translation-store/locales/en/bundle.json`
- [x] `translation-store/locales/id/bundle.json`
- [x] `translation-store/locales/vi/bundle.json`
- [x] `translation-store/locales/th/bundle.json`
- [x] `translation-store/locales/pl/bundle.json`
- [x] `translation-store/metadata/languages.json`
- [x] `translation-store/metadata/translation-status.json`
- [x] `translation-store/metadata/glossary.json`
- [x] `translation-store/metadata/translation-memory.json`
- [x] `translation-store/manifests/development.json`
- [x] `translation-store/README.md`
- [x] `scripts/translation/initialize_store.py`
- [x] `scripts/translation/validate_bundles.py`
- [x] `scripts/translation/check_source_hashes.py`
- [x] `reports/phase-3.1-translation-store-report.md`
- [x] `reports/translation-coverage-baseline.json`
