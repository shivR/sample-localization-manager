# EthOS Central Localization Repository (`ethos-localization`)

Centralized single-source-of-truth workspace for localization assets, semantic keys, translation pipelines, validation schemas, and distribution artifacts across all EthOS mobile applications.

---

## 1. Overview & Objectives

EthOS operates dual native mobile applications:
- **iOS (`iosv2`)**: Swift / Objective-C native application (`EthOSApp.xcodeproj`)
- **Android (`androidv2`)**: Kotlin / Java native application (`Ethos_Android`)

Historically, string resources and localized keys evolved independently in each mobile repository. The `ethos-localization` repository establishes a unified, cross-platform localization framework that:
1. **Unifies Semantic Keys**: Maps divergent platform strings to unified, canonical semantic keys (e.g., `auth.login.button_submit`).
2. **Maintains Platform Source References**: Tracks exactly where and how strings are referenced in both iOS and Android codebases.
3. **Automates Translation & QA**: Validates string formatting, plural rules, placeholders, and terminology consistency across target languages.
4. **Enables Dual-Mode Delivery**: Prepares translation bundles for both dynamic over-the-air updates (via Firebase Remote Config / CDN) and static compiled native fallbacks (`.strings` / `strings.xml`).

---

## 2. Target Locales

The localization system supports the following initial tier of locales:

| Locale Code | Language | Role | Status |
| :---: | :--- | :--- | :--- |
| **`en`** | English | Base / Reference Locale | Primary canonical source |
| **`id`** | Indonesian (Bahasa Indonesia) | Target Locale | Tier 1 Rollout |
| **`vi`** | Vietnamese (Tiếng Việt) | Target Locale | Tier 1 Rollout |
| **`th`** | Thai (ภาษาไทย) | Target Locale | Tier 1 Rollout |
| **`pl`** | Polish (Polski) | Target Locale | Tier 1 Rollout |

*(Additional legacy target locales discovered during Android audit—de, es, fr, hi, it, ja, ko, nl, pt, zh—can be incrementally reconciled into this framework).*

---

## 3. Directory Structure

```text
ethos-localization/
├── README.md                           # Central repository overview and guide
├── catalog/                            # Canonical cross-platform semantic string catalog
├── source/                             # Ingested raw source inventories and extractions
│   ├── ios/                            # iOS string inventories, native keys, and code references
│   └── android/                        # Android string inventories, XML resources, and usages
├── translations/                       # Master translation records by target locale
│   ├── en/                             # Base English master records and descriptions
│   ├── id/                             # Indonesian translations and verification state
│   ├── vi/                             # Vietnamese translations and verification state
│   ├── th/                             # Thai translations and verification state
│   └── pl/                             # Polish translations and verification state
├── glossary/                           # Brand glossary, reserved terms, and style rules
├── schemas/                            # JSON schemas for catalog, bundles, and translation records
├── scripts/                            # Operational automation tooling
│   ├── extract/                        # Scripts to scan and ingest from mobile repositories
│   ├── reconcile/                      # Scripts to match iOS/Android strings to semantic keys
│   ├── translate/                      # Translation generation and MT/LLM automation hooks
│   ├── validate/                       # Schema, placeholder (%@, %s), and completeness checks
│   └── publish/                        # Compilation to platform bundles and remote distributions
├── workflows/                          # CI/CD automation pipeline definitions (GitHub Actions)
├── docs/                               # Architecture, boundary definitions, and roadmaps
│   ├── workspace-architecture.md       # Multi-repo architecture and data flows
│   ├── repository-boundaries.md        # Governance and strict ownership boundaries
│   └── implementation-roadmap.md       # Phased delivery plan
└── reports/                            # Parity audits, coverage analysis, and drift reports
```

---

## 4. Operational Lifecycle

```
[iosv2 Codebase]       [androidv2 Codebase]
       │                       │
       ▼ (extract)             ▼ (extract)
[source/ios/]           [source/android/]
       │                       │
       └───────────┬───────────┘
                   ▼ (reconcile)
          [catalog/master.json]  ◄─── [glossary/]
                   │
                   ▼ (translate)
         [translations/{locale}/]
                   │
                   ▼ (validate)
               [schemas/]
                   │
                   ▼ (publish)
        ┌─────────────────────┐
        ▼                     ▼
[Dynamic Remote Config]   [Native Fallbacks]
(Firebase / Storage CDN)  (iosv2 & androidv2)
```

1. **Extract**: Scans mobile codebases to capture newly added native string resources, code-level localization invocations, and hardcoded candidate strings.
2. **Reconcile**: Matches extracted strings across iOS and Android against existing semantic keys in `catalog/`, flagging new keys or semantic duplications.
3. **Translate**: Populates `translations/{locale}/` records adhering to terminology constraints defined in `glossary/`.
4. **Validate**: Enforces schema compliance, detects missing keys, and prevents variable placeholder mismatches (e.g., verifying `%1$s` matches `%1$@`).
5. **Publish**: Generates runtime JSON payloads for dynamic cloud distribution (e.g., Firebase Remote Config) and platform-specific fallback resources for local packaging.

---

## 5. Repository Safety Invariants

- **Independent Repositories**: This repository is an independent Git repository operating alongside `iosv2` and `androidv2` under the common parent workspace root.
- **No Git Submodules / Nesting**: Neither application repository is a submodule or parent of this repository.
- **Read-Only Inspection**: Ingestion workflows inspect mobile repositories non-destructively. Application source code is never altered by localization tooling without explicit approval.
- **Zero Accidental Commits**: No commits or pushes are made automatically.

---

## 6. Documentation References

- [Workspace Architecture](docs/workspace-architecture.md)
- [Repository Ownership Boundaries](docs/repository-boundaries.md)
- [Implementation Roadmap](docs/implementation-roadmap.md)
