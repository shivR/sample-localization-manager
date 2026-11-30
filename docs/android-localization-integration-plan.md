# EthOS Android Mobile Localization Integration Plan

**Version:** 1.0.0  
**Status:** Approved Technical Plan  
**Target Repository:** `androidv2`  
**Min SDK:** 24 (Android 7.0 Nougat)  
**Target / Compile SDK:** 36 (Android 16 / Latest)  
**Language:** Kotlin (Primary) & Java (Interoperability)  

---

## 1. Existing Architecture & Baseline Analysis

An in-depth read-only inspection of `androidv2` reveals the following existing localization mechanisms:

### Existing Localization Mechanisms
1. **The `LocaleHelper.java` Utility:**
   - Located at `com.pcg.ethos.utils.LocaleHelper`.
   - Modifies Android `Configuration.locale` / `Configuration.setLocale(locale)` via `updateResources(context, language)` and `updateResourcesLegacy()`.
   - Persists selected language to `SharedPreferences` (`Locale.Helper.Selected.Language`).
2. **Context Wrapping in Base Activities:**
   - Activities override `attachBaseContext(LocaleHelper.setLocale(base))` (e.g. `MultiChatSingleImageActivity`, `DescriptionActivity`, `WorkspaceEntriesChatActivity`, `EthosCameraActivity`).
   - `LocaleHelper.setLocale()` checks `PreferenceService.getSharedPreferenceService(context).getSelectedProject()`. If a project is selected, it extracts `project.getLanguage()`; otherwise it falls back to `getDefaultLocale().getLanguage()`.
3. **Hardcoded Static Strings in XML:**
   - Shipped inside `app/src/main/res/values/strings.xml` and various locale folders (`values-es`, `values-fr`, `values-de`, `values-it`, `values-ja`, `values-ko`, `values-nl`, `values-pt`, `values-zh`, `values-hi`).
   - Legacy backups stored in `app/src/Language Backup/`.
   - Code calls `getString(R.string.xxx)` or `LocaleHelper.getStringByProjectLanguage(context, lang, R.string.xxx)`.
4. **Limitations of Current Approach:**
   - **Static Resource System:** Android's native `R.string` IDs are compiled into `resources.arsc` at build time. Remote JSON strings delivered over Firebase cannot be directly queried through standard `R.string` references without an explicit runtime bridge.
   - **Activity Recreation Disruption:** Calling `recreate()` on an Activity to reload native locale resources disrupts long-running tasks, terminates video/audio recording pipelines (`CustomCameraActivity`, `HbRecorder`), and clears unsaved user input.
   - **No Semantic Hierarchy:** Strings use arbitrary snake_case resource names with no cross-platform alignment with iOS keys.

---

## 2. Target Android Localization Architecture

```mermaid
flowchart TD
    subgraph UI ["UI Layer (Views & Compose)"]
        ACT["Activity / Fragment"]
        COMPOSE["Composable (EthOSText)"]
        EXT["Context.localize(key, defaultResId)"]
        STATE["StateFlow<LocaleState>"]
    end

    subgraph MGR ["Core Localization Manager"]
        ALM["EthOSLocalizationManager (Singleton)"]
        RESOLVER["LanguageResolver\n(Device vs. Project)"]
        MEM["ConcurrentHashMap<String, String>\n(Atomic Reference Table)"]
    end

    subgraph REPO ["Data & Network Layer"]
        ATR["TranslationRepository (Kotlin Coroutines)"]
        RTDB["Firebase Realtime Database SDK\n(Manifest ChildEventListener)"]
        STORAGE["OkHttp / Cloud Storage CDN\n(Bundle Downloader)"]
    end

    subgraph CACHE ["Persistence Layer"]
        ATC["TranslationCache"]
        DISK["Context.filesDir / localization/\n(ethos_bundle_{locale}_v{ver}.json)"]
        PREF["EncryptedSharedPreferences\n(Manifest Metadata)"]
    end

    ACT --> EXT
    COMPOSE --> EXT
    EXT --> ALM
    ALM --> MEM
    ALM --> RESOLVER
    ALM --> ATR
    ATR --> RTDB
    ATR --> STORAGE
    ATR --> ATC
    ATC --> DISK
    ATC --> PREF
    ALM -.->|Emits Updates| STATE
    STATE -.->|Collects & Rerenders| ACT
    STATE -.->|State Recomposition| COMPOSE
```

### Component Design

1. **`TranslationProvider` (Kotlin Interface):**
   ```kotlin
   interface TranslationProvider {
       fun getString(key: String, defaultText: String? = null): String
       fun getString(key: String, @StringRes defaultResId: Int): String
       fun getString(key: String, vararg formatArgs: Any): String
       val currentLocale: StateFlow<String>
   }
   ```

2. **`EthOSLocalizationManager` (Thread-Safe Singleton):**
   - Holds an `AtomicReference<Map<String, String>>` representing the active bundle table.
   - Reads take 0ms lock-free memory access: `activeMap.get()[key] ?: fallbackMap.get()[key] ?: nativeString(resId)`.
   - Exposes `val localizationState: StateFlow<LocalizationState>` so Compose screens automatically recompose and Activities update view headers without calling `activity.recreate()`.

3. **`EthOSLanguageResolver`:**
   - Evaluates:
     - `selectedProject == null`: Uses `LocaleListCompat.getAdjustedDefault()[0]` (device language).
     - `selectedProject != null`: Uses `selectedProject.language`.
   - Fallback to `"en"` if requested locale is unsupported or unapproved.

4. **`EthOSTranslationRepository` (Coroutines & Flow):**
   - Employs Kotlin Coroutines with `Dispatchers.IO`.
   - Listens to `/localization` via `FirebaseDatabase.getInstance().reference` (connecting to the build variant's isolated Firebase project).
   - Downloads bundles with `OkHttpClient` streaming directly into a temporary file from `localization/locales/{locale}/{version}/bundle.json`.
   - Computes SHA-256 using `java.security.MessageDigest.getInstance("SHA-256")`.

5. **`EthOSTranslationCache`:**
   - Stores validated bundles in `context.filesDir.resolve("localization")`.
   - Naming convention: `ethos_bundle_${locale}_v${version}.json`.
   - Strictly omits project IDs from bundle file paths.
   - Implements automated cache grooming (retains active + previous version).

6. **View Binding & Non-Recreating UI Updates:**
   - Extension functions: `Context.ethosString(key: String, @StringRes defaultResId: Int): String`.
   - `TextView.bindLocalizedText(key: String, @StringRes defaultResId: Int, lifecycleOwner: LifecycleOwner)`: observes `StateFlow` and updates `text` in-place, eliminating visual flashing and activity restarts.

---

## 3. Backward Compatibility with Native `R.string`

To bridge existing Android layouts and activities seamlessly:

```kotlin
// Convenience Kotlin Extension
fun Context.localize(key: String, @StringRes defaultRes: Int): String {
    return EthOSLocalizationManager.getInstance(this).getString(key, defaultRes)
}

fun View.localize(key: String, @StringRes defaultRes: Int) {
    if (this is TextView) {
        this.text = context.localize(key, defaultRes)
    }
}
```

- **Lookup Priority:**
  1. If `key` exists in the remote active bundle, return remote string.
  2. If `key` is missing, return string from remote English bundle.
  3. If remote bundles miss, call `context.resources.getString(defaultRes)`.
  4. Never throw `Resources.NotFoundException`.

---

## 4. Phased Implementation Roadmap

### Phase 4.1: Foundation & Data Layer (Kotlin Coroutines)
- [ ] Create `com.pcg.ethos.localization` package in `androidv2`.
- [ ] Implement `TranslationProvider` interface.
- [ ] Implement `EthOSLanguageResolver` handling device vs. project language transitions.
- [ ] Implement `EthOSTranslationCache` with SHA-256 stream verification and cleanup.
- [ ] Implement `EthOSTranslationRepository` using Firebase Realtime Database listener and OkHttp bundle downloader.
- [ ] Write JVM unit tests for checksum validation, cache retention, and fallback resolution.

### Phase 4.2: Manager & Context/View Extensions
- [ ] Implement `EthOSLocalizationManager` with `AtomicReference` and `MutableStateFlow`.
- [ ] Implement `Context.localize(key, defaultResId)` and `TextView.bindLocalizedText()` helpers.
- [ ] Hook `LocaleHelper.java` to route through `EthOSLocalizationManager`.
- [ ] Connect `PreferenceService.setSelectedProject()` to update `LanguageResolver`.
- [ ] Connect project exit / logout to revert to device language.

### Phase 4.3: Screen Integration & Comprehensive Verification
- [ ] Integrate Authentication screens (`LoginActivity`, `ForgotPasswordActivity`).
- [ ] Integrate Navigation & Dashboard (`MainActivity`, `ProjectDetailActivity`).
- [ ] Integrate Video Recording & Chat (`CustomCameraActivity`, `WorkspaceEntriesChatActivity`).
- [ ] Execute Cross-Platform Test Matrix across Android API 24, 28, 33, 35, 36 emulators and physical devices.

---

## 5. Affected Android Codebase Inventory (Read-Only Audit)

The following files in `androidv2` will be modified or added during Phase 4 implementation (no modifications made in Phase 3.5):

### New Files to Create:
1. `app/src/main/java/com/pcg/ethos/localization/TranslationProvider.kt`
2. `app/src/main/java/com/pcg/ethos/localization/EthOSLocalizationManager.kt`
3. `app/src/main/java/com/pcg/ethos/localization/EthOSLanguageResolver.kt`
4. `app/src/main/java/com/pcg/ethos/localization/EthOSTranslationRepository.kt`
5. `app/src/main/java/com/pcg/ethos/localization/EthOSTranslationCache.kt`
6. `app/src/main/java/com/pcg/ethos/localization/LocalizationExtensions.kt`

### Existing Files to Modify:
1. `app/src/main/java/com/pcg/ethos/utils/LocaleHelper.java` *(bridge existing calls to `EthOSLocalizationManager`)*
2. `app/src/main/java/com/pcg/ethos/EthOSApplication.java` *(initialize localization manager on app launch)*
3. `app/src/main/java/com/pcg/ethos/services/PreferenceService.java` *(project selection/deselection hooks)*
4. `app/src/main/java/com/pcg/ethos/activities/BaseActivity.java` *(bind localization state flow)*
5. `app/src/main/java/com/pcg/workspace/WorkspaceEntriesChatActivity.java` *(chat string lookups)*
6. `app/src/main/java/com/pcg/custom_cam/CustomCameraActivity.java` *(camera overlay strings without activity restart)*
