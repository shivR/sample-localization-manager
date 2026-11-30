# EthOS Centralized Translation Store

## 1. Overview

The `translation-store/` directory serves as the authoritative, project-independent repository for localized application bundles across the EthOS ecosystem (iOS, Android, Web).

Following the **Phase 3.1.1 Architecture Audit**, the store enforces strict architectural separation between **Global Application UI Chrome** (`GLOBAL_UI`), **Researcher-Authored Study Content** (`RESEARCHER_CONTENT`), **Runtime Parameters** (`RUNTIME_PARAMETER`), and **Technical Records** (`TECHNICAL`).

---

## 2. Directory Layout

```
translation-store/
├── locales/
│   ├── en/bundle.json           # Canonical English UI baseline (509 keys, APPROVED, 100% coverage)
│   ├── id/bundle.json           # Indonesian target UI bundle (509 keys, NOT_TRANSLATED, 0% coverage)
│   ├── vi/bundle.json           # Vietnamese target UI bundle (509 keys, NOT_TRANSLATED, 0% coverage)
│   ├── th/bundle.json           # Thai target UI bundle (509 keys, NOT_TRANSLATED, 0% coverage)
│   └── pl/bundle.json           # Polish target UI bundle (509 keys, NOT_TRANSLATED, 0% coverage)
├── researcher-content/
│   ├── catalog.json             # 80 segregated researcher-authored keys (surveys, guides, moderator prompts)
│   └── README.md                # Dynamic study delivery & versioning architecture design
├── metadata/
│   ├── languages.json            # Global language registry & CLDR plural definitions
│   ├── translation-status.json   # Real-time localization progress & coverage metrics (509 UI keys)
│   ├── glossary.json             # Standardized domain terminology & prohibited terms
│   └── translation-memory.json   # 509 contextual TM segments (strictly scoped to Global UI)
├── manifests/
│   └── development.json          # Deployment distribution manifest (Firebase Storage/DB compatible)
└── README.md                     # Architectural documentation
```

---

## 3. Content Classification & Bundle Eligibility (Phase 3.1.1 Audit)

The 604 approved semantic keys in `catalog/master-catalog.json` are classified as follows:

| Classification | Key Count | In Global UI Bundles? | Purpose & Description |
|---|---|---|---|
| **`GLOBAL_UI`** | **509** | **YES** (All 5 Locales) | System navigation, chrome buttons, fixed dialogs, system alerts, generic control accessibility labels. |
| **`RESEARCHER_CONTENT`** | **80** | **NO** (Segregated) | Survey questions/options, Likert scales, moderator greetings, participant tour guides, study mock descriptions. |
| **`RUNTIME_PARAMETER`** | **11** | **NO** (Excluded) | Injected parameters (`desktop_login_url`, counts), hardcoded runtime counters, timers (`00:00`), badges (`9+`, `+1`, `M`). |
| **`TECHNICAL`** | **4** | **NO** (Excluded) | Non-translatable tokens (Material lorem ipsum, Xcode storyboard dummy titles, raw format specifiers `"%@: %@"`). |
| **Total Master Catalog Keys** | **604** | — | Fully accounted for in `reports/content-classification-audit.json`. |

---

## 4. Supported Languages & Pluralization Specifications

| Locale | Language | Native Name | Role | Direction | Script | CLDR Plural Forms |
|---|---|---|---|---|---|---|
| **en** | English | English | Source | LTR | Latin | `one`, `other` |
| **id** | Indonesian | Bahasa Indonesia | Target | LTR | Latin | `other` (no grammatical plural inflection) |
| **vi** | Vietnamese | Tiếng Việt | Target | LTR | Latin | `other` (no grammatical plural inflection) |
| **th** | Thai | ไทย | Target | LTR | Thai | `other` (no grammatical plural inflection; classifiers used) |
| **pl** | Polish | Polski | Target | LTR | Latin | `one`, `few`, `many`, `other` (Slavic tri-form declension) |
| **ar** | Arabic | العربية | Roadmap | RTL | Arabic | `zero`, `one`, `two`, `few`, `many`, `other` (6 forms) |

### Polish CLDR Cardinal Plural Rule:
- `one`: $n = 1$
- `few`: $n \pmod{10} \in [2, 4]$ and $n \pmod{100} \notin [12, 14]$
- `many`: $n \ne 1$ and ($n \pmod{10} \in [0, 1]$ or $n \pmod{10} \in [5, 9]$ or $n \pmod{100} \in [12, 14]$)
- `other`: fractions / decimals

### Thai Linguistic Rules:
- Thai lacks noun plural declensions; classifiers specify quantity.
- Word segmentation is dictionary-based; layout rendering engines must support Thai complex line-breaking.

---

## 5. Translation Lifecycle & Governance

Translation records maintain an explicit lifecycle state independent of the catalog key's lifecycle:

```
[ Master Catalog (Approved) ]
             │
             ▼
      NOT_TRANSLATED ──────────────┐ (Manual / Direct)
             │                     │
             ▼ (Phase 3.2 AI Draft)│
       AI_TRANSLATED               │
             │                     │
             ▼ (Automated QA)      │
       NEEDS_REVIEW ◄──────────────┘
             │
             ▼ (Human Linguistic Sign-off)
         APPROVED
             │
             ▼ (Release Deployment)
        PUBLISHED
             │
             ▼ (English Source Text Modified)
           STALE
```

### Architectural Safeguards:
1. **Zero Bleed of Source Approval**: English baseline approval does NOT mark target locales as approved. Target locales remain `NOT_TRANSLATED` with `translated_text: null`.
2. **Contextual TM Isolation**: `translation-memory.json` contains precisely 509 segments for `GLOBAL_UI`. Zero researcher content or runtime parameters are present. Reuse strictly requires matching semantic module context (`require_semantic_context_match: true`).
3. **Distinct Action Keys**: Semantic actions with distinct contexts (e.g. `chat.composer.send` vs `chat.btn.next_step`) maintain isolated TM segments to prevent cross-action contamination.
4. **Firebase Delivery Model**: Bundles are formatted for immutable content-addressed storage on Firebase Storage with App Check client token verification; zero service-account credentials exist in mobile apps.

---

## 6. Verification Tooling

Run the Phase 3.1.1 validation suite:
```bash
python3 scripts/translation/validate_bundles.py
```

Run source hash parity and drift detection:
```bash
python3 scripts/translation/check_source_hashes.py
```
