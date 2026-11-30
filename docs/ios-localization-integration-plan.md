# EthOS iOS Mobile Localization Integration Plan

**Version:** 1.0.0  
**Status:** Approved Technical Plan  
**Target Repository:** `iosv2`  
**Deployment Target:** iOS 14.0+  
**Swift Version:** Swift 5.0  

---

## 1. Existing Architecture & Baseline Analysis

An in-depth read-only inspection of `iosv2` reveals the following existing localization mechanisms:

### Existing Localization Mechanisms
1. **Ad-Hoc `MMLocalization` Dependency:**
   - Shipped via CocoaPods (`pod 'MMLocalization'`).
   - Uses runtime method swizzling on `UILabel.setText`, `UIButton.setTitle`, and `UINavigationItem.setTitle`.
   - Reads static tables from `EthOS/Files/Localized String File/ILocalizable_{CODE}.strings`.
   - In `AppDelegate.swift:172-182`, `MMLocalization.start()` is invoked on launch, loading `ILocalizable_EN` as the default table.
2. **Project-Driven Language Switching:**
   - In `EthOSHelper.swift:1942-1952`, when a user selects a project:
     `EthOSHelper.sharedInstance.loadLanguageFile(for: project)`
     maps `project.language` to a filename (e.g. `ILocalizable_ES`) and calls `MMLocalization.set(type: .custom(tableName: language))`.
3. **Dispersed `NSLocalizedString` & `localString` Calls:**
   - ~480 call sites across ViewControllers, ViewModels, and Utilities use `NSLocalizedString("...", comment: "")`.
   - Some modules call `localString("...")` or `LocalizationHelper.sharedInstance.getLocaleFor(text: "...")`.
   - Objective-C modules (`JSQMessagesViewController`) call `NSLocalizedStringFromTableInBundle(..., @"JSQMessages", ...)`.
4. **Limitations of Current Approach:**
   - **No Dynamic Remote Updates:** All strings are hardcoded in static `.strings` files embedded in the app bundle. Fixing a typo requires a full App Store release.
   - **Fragile Swizzling:** `MMLocalization` swizzles UI getters/setters, causing edge-case rendering glitches with multiline labels, attributed text, and custom table cells.
   - **No Semantic Keys:** Strings are keyed by English prose rather than structured semantic identifiers (e.g. `NSLocalizedString("Login", comment: "")` instead of `auth.btn.sign_in`).

---

## 2. Target iOS Localization Architecture

```mermaid
flowchart TD
    subgraph UI ["UI Layer (UIKit & SwiftUI)"]
        VC["UIViewController / UIView"]
        MACRO["EthOSLocalize(key, default)"]
        NOTIF["NotificationCenter\n.ethosLanguageDidChange"]
    end

    subgraph MGR ["Core Localization Manager"]
        LM["EthOSLocalizationManager (Singleton)"]
        RESOLVER["LanguageResolver\n(Device vs. Project)"]
        MEM["Thread-Safe In-Memory Table\n(Concurrent Queue with Barrier)"]
    end

    subgraph REPO ["Data & Network Layer"]
        TR["TranslationRepository"]
        RTDB["Firebase Realtime DB SDK\n(Manifest Listener)"]
        STORAGE["URLSession / Storage CDN\n(Bundle Downloader)"]
    end

    subgraph CACHE ["Persistence Layer"]
        TC["TranslationCache"]
        DISK["Application Support / Caches Directory\n(ethos_bundle_{locale}_v{ver}.json)"]
        DEF["UserDefaults\n(Active Locale Metadata)"]
    end

    VC --> MACRO
    MACRO --> LM
    LM --> MEM
    LM --> RESOLVER
    LM --> TR
    TR --> RTDB
    TR --> STORAGE
    TR --> TC
    TC --> DISK
    TC --> DEF
    LM -.->|Broadcast UI Update| NOTIF
    NOTIF -.->|Refresh Views| VC
```

### Component Design

1. **`EthOSTranslationProvider` (Protocol):**
   Defines the contract for string lookup:
   ```swift
   public protocol EthOSTranslationProvider: AnyObject {
       func string(for key: String, default defaultText: String?) -> String
       func string(for key: String, arguments: [CVarArg]) -> String
       var currentLocale: String { get }
       var isLoaded: Bool { get }
   }
   ```

2. **`EthOSLocalizationManager` (Actor / Concurrent Singleton):**
   - Coordinates active locale selection, repository synchronization, and in-memory string tables.
   - Uses `DispatchQueue(label: "com.ethos.localization.barrier", attributes: .concurrent)` to allow lock-free concurrent reads and synchronized barrier writes.
   - Provides public accessor: `EthOSLocalizationManager.shared.localized(key: "auth.btn.sign_in", default: "Sign In")`.

3. **`EthOSLanguageResolver`:**
   - Evaluates active navigation state:
     - `project == nil`: Returns normalized BCP 47 device locale (`Locale.current.languageCode`), fallback `en`.
     - `project != nil`: Returns `project.language`, fallback `en`.
   - Reverts immediately to device locale when `project` becomes `nil`.

4. **`EthOSTranslationRepository`:**
   - Listens to Firebase Realtime Database path `/localization` using existing `FirebaseDatabase` SPM dependency (connecting to the target environment's isolated Firebase project).
   - Downloads bundles over HTTPS using `URLSession` with background priority from `localization/locales/{locale}/{version}/bundle.json`.
   - Validates SHA-256 checksum over raw bytes using Apple's `CryptoKit` (`SHA256.hash(data:)`).

5. **`EthOSTranslationCache`:**
   - Stores immutable bundle JSON files in `FileManager.default.urls(for: .applicationSupportDirectory, in: .userDomainMask)`.
   - File naming: `ethos_bundle_\(locale)_v\(version).json`.
   - Retains current version + previous version; prunes older files.

6. **UI Refresh & Notification Pattern:**
   - Posts `Notification.Name.ethosLanguageDidChange`.
   - Custom `EthOSLocalizable` protocol for `UIViewController` providing default implementation of `bindLocalization()` to re-render visible text without activity/view controller re-instantiation.

---

## 3. Backward Compatibility & Swizzling Decommissioning

To avoid breaking hundreds of existing UI views overnight, a 3-stage migration bridge will be implemented:

```swift
// Global Convenience Bridge
@inline(__always)
public func EthOSLocalize(_ key: String, _ defaultText: String? = nil) -> String {
    return EthOSLocalizationManager.shared.localized(key: key, default: defaultText)
}
```

- **Stage 1 (Coexistence):** `EthOSLocalizationManager` runs alongside `MMLocalization`. New screens use `EthOSLocalize(key)`.
- **Stage 2 (Bridge Swizzling):** Replace `MMLocalization` internals with a redirect to `EthOSLocalizationManager`, querying remote strings before falling back to `ILocalizable_XX.strings`.
- **Stage 3 (Complete Decommissioning):** Remove `pod 'MMLocalization'` and swizzled methods entirely, migrating all remaining screens to explicit `EthOSLocalize`.

---

## 4. Phased Implementation Roadmap

### Phase 4.1: Foundation & Infrastructure (Non-UI)
- [ ] Create `EthOS/Core/Localization/` directory structure.
- [ ] Implement `EthOSTranslationProvider` protocol.
- [ ] Implement `EthOSLanguageResolver` with device/project state logic.
- [ ] Implement `EthOSTranslationCache` with CryptoKit SHA-256 validation.
- [ ] Implement `EthOSTranslationRepository` with Firebase Realtime Database manifest listener and Storage bundle downloader.
- [ ] Write unit tests for cache eviction, checksum mismatch rejection, and fallback resolution.

### Phase 4.2: Manager & UI Integration Bridge
- [ ] Implement `EthOSLocalizationManager` with thread-safe barrier dispatch queue.
- [ ] Add `Notification.Name.ethosLanguageDidChange` broadcasting.
- [ ] Implement `EthOSLocalize(key, default)` helper macro.
- [ ] Connect `AppDelegate.setUpLocalization()` to initialize `EthOSLocalizationManager`.
- [ ] Connect `EthOSHelper.loadLanguageFile(for: project)` to update `LanguageResolver`.
- [ ] Connect project deselection/logout in `EthOSHelper.clearCache()` to revert to device language.

### Phase 4.3: Screen Migration & Quality Verification
- [ ] Migrate Authentication & Onboarding modules (`LoginViewController`, `ForgotPasswordViewController`).
- [ ] Migrate Navigation & Shell chrome (`MainViewController`, side menu).
- [ ] Migrate Study & Chat modules (`WorkspaceEntriesChatActivity`, task lists).
- [ ] Execute Cross-Platform Test Matrix on iOS 14, 16, 18 devices and simulators.

---

## 5. Affected iOS Codebase Inventory (Read-Only Audit)

The following files in `iosv2` will be modified or added during Phase 4 implementation (no modifications made in Phase 3.5):

### New Files to Create:
1. `EthOS/Core/Localization/EthOSTranslationProvider.swift`
2. `EthOS/Core/Localization/EthOSLocalizationManager.swift`
3. `EthOS/Core/Localization/EthOSLanguageResolver.swift`
4. `EthOS/Core/Localization/EthOSTranslationRepository.swift`
5. `EthOS/Core/Localization/EthOSTranslationCache.swift`
6. `EthOS/Core/Localization/EthOSLocalizable.swift`

### Existing Files to Modify:
1. `EthOS/Core/AppDelegate.swift` *(initialize manager, background refresh hook)*
2. `EthOS/Utilities/EthOSHelper/EthOSHelper.swift` *(project language selection hook, logout reset)*
3. `EthOS/Utilities/Utility.swift` *(alert and standard dialog localization bridge)*
4. `EthOS/ViewController/AppLaunch/AppLaunchViewController.swift` *(initial splash screen language bind)*
5. `EthOS/ViewController/Project List/ProjectsViewController.swift` *(project selection and return to device language)*
6. `Podfile` *(eventual removal of `MMLocalization` in Stage 3)*
