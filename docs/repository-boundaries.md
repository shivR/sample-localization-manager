# EthOS Repository Boundaries & Governance

This document establishes the official governance rules, resource ownership, and operational boundaries governing the three independent repositories within the EthOS mobile ecosystem.

---

## 1. Ownership Matrix

| Domain / Asset | `ethos-localization` (Central) | `iosv2` (iOS Application) | `androidv2` (Android Application) |
| :--- | :---: | :---: | :---: |
| **Semantic Localization Keys** | **Primary Owner** | Consumer | Consumer |
| **Cross-Platform Localization Catalog** | **Primary Owner** | Read-Only Consumer | Read-Only Consumer |
| **Source References & Mapping** | **Primary Owner** | Source Provider | Source Provider |
| **Translation Records (`en`, `id`, `vi`, `th`, `pl`)** | **Primary Owner** | Runtime Consumer | Runtime Consumer |
| **Translation History & Changelogs** | **Primary Owner** | — | — |
| **Glossary & Language Style Guidelines** | **Primary Owner** | — | — |
| **Bundle Schemas & Contracts** | **Primary Owner** | Implementation Spec | Implementation Spec |
| **Translation Validation & Linting** | **Primary Owner** | — | — |
| **Translation Generation Pipeline** | **Primary Owner** | — | — |
| **Publishing & Distribution Scripts** | **Primary Owner** | — | — |
| **Localization Documentation** | **Primary Owner** | App-specific Docs | App-specific Docs |
| **Application Source Code** | Prohibited | **Primary Owner** | Prohibited |
| **Application Localization Runtime** | Prohibited | **Primary Owner** | Prohibited |
| **Native Fallback Resources** | Compilation Target | **Primary Owner** | Prohibited |
| **Native Fallback Resources (Android)** | Compilation Target | Prohibited | **Primary Owner** |
| **Mobile Integration & UI Tests** | Prohibited | **Primary Owner** | **Primary Owner** |

---

## 2. Central Repository Responsibilities (`ethos-localization`)

The central repository is exclusively responsible for the lifecycle of strings, translations, and metadata prior to mobile consumption:

1. **Semantic Key Architecture**:
   - Defining and maintaining canonical keys using hierarchical dot-notation (e.g., `survey.question.btn_continue`).
   - Maintaining bidirectional mapping between semantic keys and native platform keys (iOS `.strings` entries / Swift symbols and Android `strings.xml` IDs).
2. **Catalog Integrity**:
   - Storing master catalog files (`catalog/master-catalog.json`).
   - Ensuring deduplication across screens and platforms.
3. **Linguistic Assets**:
   - Curating the product terminology glossary (`glossary/terms.json`).
   - Preserving translation records for all target locales: English (`en`), Indonesian (`id`), Vietnamese (`vi`), Thai (`th`), and Polish (`pl`).
4. **Validation & Quality Assurance**:
   - Enforcing strict JSON Schema compliance for all catalog and bundle files.
   - Validating placeholder symmetry (`%@` vs `%s`, token count parity).
   - Validating pluralization rules against target locale linguistic standards.
5. **Publishing & Artifact Generation**:
   - Generating production-ready JSON runtime payloads for OTA delivery (Firebase Remote Config / Storage).
   - Generating synchronized native fallback files (`Localizable.strings` for iOS, `strings.xml` for Android) for static embedding during release builds.

---

## 3. iOS Repository Responsibilities (`iosv2`)

The iOS repository owns the end-user application execution and runtime string resolution on Apple platforms:

1. **Application Codebase**:
   - Swift and Objective-C implementation files, ViewModels, Controllers, Views, Storyboards, XIBs.
2. **iOS Localization Runtime Engine**:
   - Dynamic translation manager / service fetching OTA bundles from Firebase.
   - Local in-memory caching and persistent cache (UserDefaults, Keychain, or Realm).
   - Runtime string lookup mechanisms (e.g., `LocalizationManager.shared.string(for: "key", fallback: "default")`).
   - Observers responding to runtime locale changes without requiring application restart.
3. **Native Embedded Fallbacks**:
   - Maintaining `.strings` and `.stringsdict` resource files bundled inside the compiled `.app` bundle.
   - Providing instantaneous, zero-latency string resolution when offline or during initial startup.
4. **Integration Testing**:
   - Unit tests for the iOS localization runtime engine.
   - Snapshot and UI automation tests verifying text rendering, RTL layout adjustments, and clipping prevention across device sizes.

---

## 4. Android Repository Responsibilities (`androidv2`)

The Android repository owns the end-user application execution and runtime string resolution on Android platforms:

1. **Application Codebase**:
   - Kotlin and Java source code, XML layouts, custom views, and Android Manifests across `:app` and `:hbrecorder`.
2. **Android Localization Runtime Engine**:
   - Context wrapper / string provider resolving dynamic strings from Firebase Remote Config or local cache.
   - Coroutine-driven background sync service checking for translation bundle updates.
   - Support for dynamic `LocaleHelper` / `Configuration.setLocale` for in-app language switching.
3. **Native Embedded Fallbacks**:
   - Maintaining `res/values/strings.xml` and localized variant qualifiers (e.g. `res/values-in/strings.xml`, `res/values-vi/strings.xml`).
   - Serving as compile-time defaults for Android build tools and offline resilience.
4. **Integration Testing**:
   - Instrumentation and Espresso tests for locale switching.
   - Layout regression tests ensuring no UI truncation with longer translated text.

---

## 5. Strict Governance & Safety Invariants

To maintain safety and independence across repositories:

- **Zero Monorepo Coupling**: No build script, Gradle task, or Xcode build phase in either mobile app may depend on relative file paths reaching into `ethos-localization` during regular development builds.
- **Read-Only Ingestion**: Tools in `ethos-localization/scripts/extract/` must only perform non-destructive read operations on `iosv2` and `androidv2`. They must never rewrite or modify source files without human intervention.
- **Explicit Deployment Boundaries**: Generated fallback files are exported to a designated output directory in `ethos-localization/publish/` or applied to native repositories only upon explicit manual trigger or PR review.
- **Git Isolation**:
  - Each repository has its own distinct Git origin and remote settings.
  - Commits, pushes, or branch creations must never be performed across multiple repositories in an automated, unapproved batch.
  - Uncommitted developer work in any repository must always be preserved.
