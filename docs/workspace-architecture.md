# EthOS Workspace Architecture

## 1. Tripartite Workspace Topology

The EthOS mobile ecosystem is organized into three independent Git repositories co-located under a shared parent directory:

```text
ethos/ (Workspace Parent Directory)
├── iosv2/                          # Independent Git Repo (origin: ethoslabs/iosv2.git)
├── androidv2/                      # Independent Git Repo (origin: ethoslabs/androidv2.git)
└── ethos-localization/             # Independent Git Repo (origin: central localization)
```

### Architectural Principles

1. **Independent Lifecycle**: Each repository maintains its own commit history, branch topology, continuous integration pipelines, and release cadences.
2. **Decoupled Builds**: Neither mobile application repository requires `ethos-localization` to be cloned into its tree to build, compile, or test.
3. **No Git Submodules**: Repositories are not linked via Git submodules or git-tree overlays, avoiding fragile pointer updates and recursive checkout overhead.
4. **Clean Boundary Synchronization**: Cross-repo interaction is restricted to deterministic, versioned tooling contracts (extraction inputs, validated schema outputs, generated fallback bundles).

---

## 2. Directory & Component Architecture

```
ethos-localization/
│
├── catalog/                        # Semantic Source of Truth
│   ├── master-catalog.json         # Unified key registry with metadata & mappings
│   └── modules/                    # Per-module semantic key partitions
│
├── source/                         # Ingested Platform Audit & Extraction Feeds
│   ├── ios/                        # String inventories, references, and audit outputs
│   └── android/                    # String inventories, XML declarations, and audit outputs
│
├── translations/                   # Localized String Records
│   ├── en/                         # Canonical English baseline text
│   ├── id/                         # Indonesian localization records
│   ├── vi/                         # Vietnamese localization records
│   ├── th/                         # Thai localization records
│   └── pl/                         # Polish localization records
│
├── glossary/                       # Terminology & Linguistic Rules
│   ├── terms.json                  # Brand terms, do-not-translate tokens, nouns
│   └── style-guides/               # Tone, formatting, and cultural guidelines
│
├── schemas/                        # Formal JSON Schemas
│   ├── semantic-key.schema.json    # Schema for catalog key definitions
│   ├── translation.schema.json     # Schema for localized records
│   └── distribution.schema.json    # Schema for exported runtime bundles
│
├── scripts/                        # Automation & Pipeline Engine
│   ├── extract/                    # Native string extraction scripts
│   ├── reconcile/                  # Platform key matching and deduplication
│   ├── translate/                  # Machine translation & translator bridge
│   ├── validate/                   # Format string, placeholder, and schema checks
│   └── publish/                    # Remote config upload & fallback generation
│
├── workflows/                      # GitHub Actions & Automation Workflows
│   ├── reconcile-catalog.yml       # Periodic audit & parity verification
│   └── publish-bundles.yml         # Validation and deployment pipeline
│
├── docs/                           # Architecture, guidelines, and governance
└── reports/                        # Audit logs, parity diffs, and validation summaries
```

---

## 3. End-to-End Localization Data Flow

```mermaid
flowchart TD
    subgraph iOS_Repo["iOS Repository (iosv2)"]
        IOS_Code["Swift / Obj-C Source"]
        IOS_Strings["Localizable.strings / XIBs"]
        IOS_Audit["ethos-localization-audit/"]
    end

    subgraph Android_Repo["Android Repository (androidv2)"]
        AND_Code["Kotlin / Java Source"]
        AND_XML["res/values/strings.xml"]
        AND_Audit["ethos-localization-audit/"]
    end

    subgraph Central_Repo["EthOS Central Localization (ethos-localization)"]
        subgraph Ingestion["1. Ingestion Layer"]
            SRC_IOS["source/ios/"]
            SRC_AND["source/android/"]
        end

        subgraph Core_Catalog["2. Reconciliation & Catalog"]
            CATALOG["catalog/master-catalog.json"]
            GLOSSARY["glossary/terms.json"]
        end

        subgraph Translation_Store["3. Translation Management"]
            TRANS_EN["translations/en/"]
            TRANS_ID["translations/id/"]
            TRANS_VI["translations/vi/"]
            TRANS_TH["translations/th/"]
            TRANS_PL["translations/pl/"]
        end

        subgraph Validation_Engine["4. Quality & Format Verification"]
            SCHEMAS["schemas/*.schema.json"]
            VAL_SCRIPTS["scripts/validate/"]
        end

        subgraph Compilation["5. Publishing & Artifact Generation"]
            PUB_SCRIPTS["scripts/publish/"]
            BUNDLE_REMOTE["Runtime Distribution Bundles (JSON)"]
            BUNDLE_FALLBACK["Native Fallback Bundles"]
        end
    end

    subgraph Runtime_Infrastructure["Runtime Distribution"]
        FB_STAGING["Firebase Remote Config / Storage (ethos-chat)"]
        FB_PROD["Firebase Remote Config / Storage (ethosapp-11363)"]
    end

    IOS_Audit -->|Sync / Ingest| SRC_IOS
    AND_Audit -->|Sync / Ingest| SRC_AND

    SRC_IOS --> CATALOG
    SRC_AND --> CATALOG
    GLOSSARY --> CATALOG

    CATALOG --> TRANS_EN
    CATALOG --> TRANS_ID
    CATALOG --> TRANS_VI
    CATALOG --> TRANS_TH
    CATALOG --> TRANS_PL

    TRANS_EN & TRANS_ID & TRANS_VI & TRANS_TH & TRANS_PL --> VAL_SCRIPTS
    SCHEMAS --> VAL_SCRIPTS

    VAL_SCRIPTS --> PUB_SCRIPTS
    PUB_SCRIPTS --> BUNDLE_REMOTE
    PUB_SCRIPTS --> BUNDLE_FALLBACK

    BUNDLE_REMOTE --> FB_STAGING
    BUNDLE_REMOTE --> FB_PROD

    BUNDLE_FALLBACK -.->|Local Build Fallback| IOS_Strings
    BUNDLE_FALLBACK -.->|Local Build Fallback| AND_XML
```

---

## 4. Cross-Platform Reconciliation Strategy

The fundamental challenge in unifying iOS and Android localization is disparate naming, formatting, and structural paradigms:

| Feature Dimension | iOS Paradigm (`iosv2`) | Android Paradigm (`androidv2`) | EthOS Central Standard |
| :--- | :--- | :--- | :--- |
| **Native Storage** | `.strings` (key-value UTF-16/UTF-8) | `strings.xml` (XML `<string name="...">`) | Standardized JSON with typed metadata |
| **Code Key Syntax** | PascalCase / Mixed strings (`"Login"`, `"Submit"`) | snake_case identifier (`login_submit_btn`) | Semantic dot-notation: `domain.feature.role` |
| **String Formatting** | `%@`, `%d`, `%ld`, `%f` | `%s`, `%d`, `%1$s`, `%2$d` | Canonical `%s` / `{index}` mapped per platform |
| **Pluralization** | `.stringsdict` (plural rules) | `<plurals>` in XML | ICU plural rules in JSON catalog |
| **Quotation & Escaping** | Escaped quotes `\"` | Escaped apostrophes `\'` & quotes `\"` | Normalized JSON Unicode escaping |

### Semantic Key Structure
Keys in `catalog/master-catalog.json` follow a three-part hierarchical structure:
```text
<module>.<feature>.<identifier_or_role>
```
*Examples:*
- `auth.login.title`
- `auth.login.button_submit`
- `chat.bubble.action_reply`
- `survey.mcq.validation_missing_answer`
- `media.recording.error_permission_denied`

Each entry links both:
- `ios_keys`: List of corresponding iOS resource keys or hardcoded occurrences.
- `android_keys`: List of corresponding Android resource names or layout strings.

---

## 5. Dual-Delivery Architecture

To achieve rapid localization updates without requiring App Store or Google Play store releases for every text fix, the architecture supports **Dual-Mode Delivery**:

1. **Over-The-Air (OTA) Dynamic Runtime**:
   - Translations are packaged into versioned, lightweight JSON payloads per locale (e.g., `bundle_id_v1.0.json`).
   - Delivered to mobile clients via Firebase Remote Config parameters or Firebase Storage CDN.
   - Mobile clients cache the bundle locally in SQLite/Realm/SharedPreferences/UserDefaults with an ETag or version timestamp check.
2. **Native Embedded Fallback**:
   - If a device is offline on first launch, or if network retrieval fails, the app instantly falls back to compiled native resources:
     - iOS: `en.lproj/Localizable.strings`, `id.lproj/...`, etc.
     - Android: `res/values/strings.xml`, `res/values-in/strings.xml`, etc.
   - The publishing pipeline generates these native files during release preparation to ensure fallback resources are 100% synchronized with the remote catalog.

---

## 6. Firebase Infrastructure Alignment

EthOS uses dual Firebase project environments:
- **Staging / QA**: `ethos-chat`
  - Android package: `com.pcg.ethos` (Staging build)
  - iOS bundle: `com.pcg.ethos.internal`
- **Production**: `ethosapp-11363`
  - Android package: `com.pcg.ethos` (Release build)
  - iOS bundle: `com.pcg.ethos`

The publishing scripts in `ethos-localization/scripts/publish/` interface with Firebase services using service account credentials securely provided via environment variables, ensuring zero credential leak into source repositories.
