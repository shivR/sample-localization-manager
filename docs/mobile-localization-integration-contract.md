# EthOS Mobile Localization Integration Contract

**Version:** 1.0.0  
**Status:** Approved Architectural Contract  
**Classification:** Cross-Platform Client Specification  
**Target Clients:** EthOS iOS (`iosv2`) & EthOS Android (`androidv2`)  

---

## 1. Architectural Scope & Operating Principles

This document establishes the platform-independent contract for dynamic localization delivery in EthOS mobile applications.

### Core Architectural Principles
1. **Source of Truth vs. Delivery Layer:**
   - The central Git repository (`ethos-localization`) is the sole authoring, review, and governance authority.
   - Firebase Realtime Database and Cloud Storage operate strictly as a read-only edge distribution CDN.
   - Mobile applications are **read-only consumers**. Mobile clients have zero publishing authority and hold zero administrative or service account credentials.
2. **Deterministic & Safe Invariants:**
   - Mobile clients must boot instantaneously using cached or native bundled strings; network retrieval must never block the main UI thread.
   - Corrupted or unverified network bundles are discarded; clients safely fall back to English and native resources.
   - Raw semantic keys (e.g., `auth.btn.sign_in`) must **never** be rendered to an end user under any error condition.

---

## 2. Language Resolution Contract

The application UI language is determined dynamically by the user's navigational state across the application lifecycle.

```mermaid
stateDiagram-v2
    [*] --> DeviceLanguage: App Launch (Unauthenticated / Project List)
    DeviceLanguage --> ProjectLanguage: Project Selected
    ProjectLanguage --> DeviceLanguage: Leave Project / Project Deselected / Logout
    ProjectLanguage --> ProjectLanguage: Switch Project (New Language)
    DeviceLanguage --> [*]: App Terminated
```

### Resolution Rules

1. **Pre-Project / Global Context:**
   - Before a project is selected (e.g., splash, authentication, onboarding, project list, account settings), the client must use the **device/system language**.
   - If the device language matches one of the supported EthOS locales (`en`, `id`, `vi`, `th`, `pl`), that locale is activated.
   - If the device language is unsupported (e.g., German, French, Japanese), the client must resolve safely to English (`en`).
2. **Project / Study Context:**
   - Once a user selects and enters an EthOS research study/project, the client must resolve the **project's configured UI language** (`project.language`).
   - If the project language is supported and active in the manifest, the corresponding locale bundle is loaded.
   - If the project language is unsupported or has 0% translation coverage, the client resolves to English (`en`).
3. **Project Deselection / Exit:**
   - When the participant leaves the project (navigates back to project list, closes study, or logs out), the client must **immediately revert to the device/system language**.
4. **Device Language Invariant:**
   - Activating a project language in-app must **never** mutate or request to change the operating system device language.
5. **Fallback Safety:**
   - Any unresolvable locale must cleanly and deterministically resolve to `en`.

---

## 3. Translation Lookup Hierarchy

When a UI component requests the localized string for a canonical semantic key, the client runtime executes the following strict 3-tier lookup chain:

```mermaid
flowchart TD
    KEY["Requested Semantic Key\n(e.g., 'auth.btn.sign_in')"] --> T1{"Tier 1:\nActive Remote Locale Bundle?"}
    T1 -->|Found & Non-Empty| R1["Return Localized String"]
    T1 -->|Miss / Untranslated| T2{"Tier 2:\nRemote English Bundle?"}
    T2 -->|Found & Non-Empty| R2["Return English Remote String"]
    T2 -->|Miss| T3{"Tier 3:\nNative Embedded Resource?\n(Localizable.strings / strings.xml)"}
    T3 -->|Found| R3["Return Native Bundled String"]
    T3 -->|Miss| R4["Return Approved Catalog Default Text\n(NEVER display raw key)"]
```

### Lookup Invariants
- **Tier 1 (Active Remote Bundle):** The active language bundle downloaded and cached from Firebase Storage. If the key exists and the translation status is valid, return the localized string.
- **Tier 2 (Remote English Bundle):** The versioned canonical English bundle (`bundle-en-v1.0.0.json`). If the target locale has partial coverage (or is `PENDING_TRANSLATION`), the English bundle supplies the string.
- **Tier 3 (Native Bundled Strings):** The static compile-time localization files shipped inside the application binary (`Localizable.strings` on iOS, `strings.xml` on Android). This guarantees resilience if remote manifests are unreachable on first launch.
- **Terminal Fallback:** If all tiers miss, the system returns the canonical English default text. Under no circumstances may a raw key string like `chat.composer.send` be exposed in the UI.

---

## 4. Bundle Lifecycle & Client State Machine

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> LoadingCache: App Launch / Resume
    LoadingCache --> ActiveMemory: Cache Hit (Instant UI Render)
    LoadingCache --> NativeFallback: Cache Miss (Render Native Strings)
    ActiveMemory --> FetchManifest: Background Sync Triggered
    NativeFallback --> FetchManifest: Background Sync Triggered
    
    FetchManifest --> CompareVersion: Remote Manifest Received
    FetchManifest --> Idle: Network Error / Offline (Keep Current)
    
    CompareVersion --> Idle: Remote Version == Active Version
    CompareVersion --> DownloadingBundle: Remote Version != Active Version
    
    DownloadingBundle --> ValidatingBundle: Download Completed
    DownloadingBundle --> Idle: Download Failed (Keep Current)
    
    ValidatingBundle --> ActivateNewBundle: Checksum & Schema Valid
    ValidatingBundle --> DiscardCorrupted: Checksum Mismatch / Schema Error
    
    DiscardCorrupted --> Idle: Log Telemetry & Keep Current
    ActivateNewBundle --> ActiveMemory: In-Memory Swap & Notify UI
```

### Step-by-Step Lifecycle Behaviors

1. **Initial Manifest Retrieval:**
   - On application launch, the client reads the locally cached manifest (`ethos_manifest.json`).
   - If present, the active locale bundle is loaded into memory within `< 15ms`.
   - A non-blocking background task queries Firebase Realtime Database at `/localization`.
2. **Background Manifest Comparison:**
   - The client inspects the remote entry for the current target locale.
   - It checks: `remote.version != local.version` OR `remote.checksum != local.checksum`.
   - If identical, the client takes no action and remains idle.
3. **Bundle Download:**
   - If a new version is active, the client fetches the bundle from Cloud Storage CDN:
     `localization/locales/{locale}/{version}/bundle.json`
4. **Integrity & Schema Verification (The Dual-Gate):**
   - **Gate 1 (Checksum Match):** Compute SHA-256 over downloaded raw bytes. Compare against `manifest.locales[locale].checksum`. If mismatch, **abort and delete downloaded file**.
   - **Gate 2 (Schema Validation):** Parse JSON and verify conformance to `schemas/published-bundle.schema.json` (required properties: `bundle_id`, `version`, `locale`, `strings`, `payload_hash`).
5. **Atomic In-Memory Activation:**
   - Once Gates 1 & 2 pass, save file to disk cache: `bundle_{locale}_{version}.json`.
   - Atomically swap the in-memory string map reference (`AtomicReference` / Swift concurrent barrier).
   - Broadcast notification (`.ethosLanguageDidChange` on iOS, `StateFlow<Locale>` on Android) so active screens refresh without restart.
6. **Rollback Handling:**
   - If an administrator rolls back a locale (e.g., from `1.0.1` to `1.0.0`), the remote manifest updates to point to `1.0.0` with `is_rollback: true`.
   - The client detects that `remote.version (1.0.0) != active.version (1.0.1)`.
   - The client immediately loads the cached `1.0.0` bundle from disk (or downloads it if missing) and executes an atomic in-memory swap.
7. **Offline Behavior:**
   - If network is unavailable on startup, the client runs entirely from the cached bundle.
   - If the app is launched for the first time offline (clean install), it boots using Tier 3 native bundled strings.

---

## 5. Cache Policy & Disk Specifications

### Cache Keys & Paths
- **Bundle File Identity:** Must be strictly derived from **locale** and **semantic version**:
  `ethos_bundle_{locale}_v{version}.json`
  *(Example: `ethos_bundle_en_v1.0.0.json`, `ethos_bundle_th_v1.0.0.json`)*
- **Strict Prohibition:** Project IDs must **NEVER** be incorporated into global UI bundle filenames, cache directories, or memory keys. Global UI strings are project-independent application assets.
- **Manifest File Identity:**
  `ethos_manifest_{environment}.json`

### Eviction & Retention Policy
- The client retains:
  1. The **currently active bundle** for each visited locale.
  2. The **immediately preceding verified bundle** for that locale (to allow instantaneous offline rollbacks).
- Any bundle versions older than `active - 1` are purged during background maintenance to conserve disk space.
- Maximum persistent disk footprint for localization cache is bounded at `< 5 MB`.

---

## 6. Content Segregation Contract

EthOS strictly segregates four types of string content. Mobile clients must never mix these pipelines:

| Classification | Key Count | Storage / Pipeline | Invalidation Cycle | Client Rendering Path |
|---|---|---|---|---|
| **`GLOBAL_UI`** | 509 | Centralized Firebase Storage & Manifest | Versioned Bundle Release (`1.0.0`, `1.1.0`) | `LocalizationManager.getString(key)` |
| **`RESEARCHER_CONTENT`** | 80 | EthOS Study Backend / Survey API | Per-Study / Activity Lifecycle | `ActivityDataModel.promptText` |
| **`RUNTIME_PARAMETER`** | 11 | Injected dynamically by Application Logic | Ephemeral / In-Memory | Interpolated into placeholders (`{count}`) |
| **`TECHNICAL`** | 4 | Hardcoded / Developer Logging | App Binary Release | System Logs / Crashlytics only |

### Strict Boundary Rule
- Researcher survey questions, study titles, consent forms, and protocol instructions are authored by study researchers in the web portal and distributed via the Study API.
- They **must never be packaged into global UI language bundles**.
