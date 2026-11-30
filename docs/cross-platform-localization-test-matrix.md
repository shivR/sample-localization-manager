# EthOS Cross-Platform Localization Test Matrix

**Version:** 1.0.0  
**Status:** Approved Test Specification  
**Classification:** Cross-Platform QA & Verification  
**Applies To:** EthOS iOS (`iosv2`) & EthOS Android (`androidv2`)  

---

## 1. Overview and Quality Gates

This test matrix establishes the shared verification criteria for mobile localization integration. Both platforms must execute identical verification scenarios against the same remote Firebase distribution contracts.

### Quality Invariants
1. **Never Display Raw Keys:** A user must never see `auth.btn.sign_in` or `chat.composer.send`.
2. **Never Block Startup:** App launch must render in `< 30ms` using cached or native bundled strings; manifest fetches must remain background operations.
3. **Never Mutate Device Settings:** Switching languages in-app must not modify the OS-level system locale.
4. **Resilience to Failure:** Checksum mismatches, schema errors, or network outages must fail silently to the next fallback tier without crashing.

---

## 2. Shared Test Scenarios (17 Comprehensive Test Cases)

### Scenario 1: First Launch (Clean Install, Default Device Locale)
- **Pre-conditions:** Fresh application install (no disk cache). Device locale is set to `en_US`. Network is connected.
- **Actions:** Launch application for the first time.
- **Expected Behavior:**
  - Client reads native bundled English strings immediately (zero launch delay).
  - Background task fetches `/localization` manifest from the environment's isolated Firebase project.
  - Client downloads and caches `ethos_bundle_en_v1.0.0.json`.
  - In-memory table swaps to remote bundle transparently.
- **iOS Acceptance Criteria:** `Bundle.main.path(forResource: "Localizable", ofType: "strings")` renders initial UI; `EthOSLocalizationManager` initializes and swaps without layout jump.
- **Android Acceptance Criteria:** `R.string` resources render initial UI; `EthOSLocalizationManager` populates `AtomicReference` without activity recreation.

---

### Scenario 2: Supported Device Language Pre-Login
- **Pre-conditions:** Clean install or cleared cache. Device system language is set to Polish (`pl_PL`). Network connected.
- **Actions:** Launch app to login screen.
- **Expected Behavior:**
  - `LanguageResolver` identifies device language `pl`.
  - Manifest queries locale `pl`.
  - In Phase 3.4/3.5, `pl` has 0% approved translations (`PENDING_TRANSLATION`), so client resolves unapproved keys to Tier 2 English remote bundle.
  - Polish native fallback strings (if present in app binary) or English strings render cleanly.
- **iOS Acceptance Criteria:** Polish locale code `pl` resolved; UI displays English fallback for unapproved keys.
- **Android Acceptance Criteria:** `LocaleListCompat` resolves `pl`; UI displays English fallback.

---

### Scenario 3: Unsupported Device Language
- **Pre-conditions:** Device system language is set to Japanese (`ja_JP`) or German (`de_DE`) (languages not currently active in remote manifest).
- **Actions:** Launch app.
- **Expected Behavior:**
  - `LanguageResolver` detects that `ja` / `de` is not active in remote manifest.
  - Gracefully falls back to canonical default locale `en`.
  - All UI renders using English remote bundle or native English strings.
- **Acceptance Criteria:** Zero crashes, zero blank labels; English strings render universally.

---

### Scenario 4: Entering Project with Different Language
- **Pre-conditions:** User is logged in. Device language is English (`en`). User selects a project configured with Thai (`th`).
- **Actions:** Tap project in project list; navigate to Project Detail screen.
- **Expected Behavior:**
  - `LanguageResolver` transitions state from `DeviceLanguage (en)` to `ProjectLanguage (th)`.
  - Manifest is checked for `th`. Remote bundle downloaded/loaded.
  - Project UI renders in Thai (or English fallback for unapproved keys).
- **iOS Acceptance Criteria:** `Notification.Name.ethosLanguageDidChange` fires; `ProjectDetailViewController` re-binds strings without popping view controller.
- **Android Acceptance Criteria:** `localizationState` StateFlow emits new locale; `ProjectDetailActivity` updates text views without `recreate()` restart.

---

### Scenario 5: Switching Projects Across Different Languages
- **Pre-conditions:** User is inside a Thai project (`th`).
- **Actions:** User navigates back to Project List, then immediately opens an Indonesian project (`id`).
- **Expected Behavior:**
  - Navigating back to Project List resets language to device locale (`en`).
  - Selecting Indonesian project switches language to `id`.
  - Client loads `id` bundle from cache (or fetches from CDN).
- **Acceptance Criteria:** Clean, rapid transitions; zero memory leaks; correct locale active on each screen.

---

### Scenario 6: Leaving a Project / Logout
- **Pre-conditions:** User is inside a foreign-language project (e.g. `th`).
- **Actions:** User logs out via Settings or taps Back to exit project.
- **Expected Behavior:**
  - `LanguageResolver` detects project is `nil`.
  - Immediately restores system/device language.
  - Login screen / Project List renders in device language.
- **Acceptance Criteria:** `MMLocalization` table or `LocaleHelper` does not stay pinned to the previous study language.

---

### Scenario 7: Offline First Launch (Airplane Mode on Clean Install)
- **Pre-conditions:** Clean install. Device in Airplane Mode (no internet connection).
- **Actions:** Launch app.
- **Expected Behavior:**
  - Manifest fetch fails immediately / times out.
  - Client detects absence of cached manifest and cached bundle.
  - Falls back completely to Tier 3 native bundled strings (`Localizable.strings` / `strings.xml`).
  - App launches successfully without blocking or crashing.
- **Acceptance Criteria:** Login screen renders completely using bundled strings; error logged internally; no alert banner displayed to user.

---

### Scenario 8: Offline Subsequent Launch (Airplane Mode with Warm Cache)
- **Pre-conditions:** App was previously launched online and cached `bundle-en-v1.0.0.json`. Device switched to Airplane Mode.
- **Actions:** Launch app.
- **Expected Behavior:**
  - Client reads `ethos_manifest_{env}.json` and `ethos_bundle_en_v1.0.0.json` from disk cache.
  - Renders UI using remote bundle strings within `< 15ms`.
  - Background network refresh attempts fail gracefully in background.
- **Acceptance Criteria:** Instantaneous startup; zero UI freeze; cached version `1.0.0` stays active.

---

### Scenario 9: New Remote Bundle Available (Seamless Over-the-Air Update)
- **Pre-conditions:** App is running with bundle `v1.0.0` active. Publisher updates manifest to `v1.1.0` in Firebase.
- **Actions:** App enters foreground or triggers scheduled background sync.
- **Expected Behavior:**
  - Background fetch queries manifest; detects `version: "1.1.0"` differs from active `1.0.0`.
  - Downloads `v1.1.0` bundle in background.
  - Computes SHA-256 and verifies match with manifest checksum.
  - Atomically swaps in-memory dictionary.
  - Dispatches UI refresh notification; visible strings update seamlessly.
- **Acceptance Criteria:** User experience is uninterrupted; active video/audio recordings are not terminated; new strings appear immediately.

---

### Scenario 10: Failed Bundle Download (Network Dropped Mid-Flight)
- **Pre-conditions:** Manifest reports `v1.1.0` available. User's network connection drops during bundle download.
- **Actions:** Download times out or terminates with connection reset.
- **Expected Behavior:**
  - Partial download file is deleted.
  - Manifest cache remains pointing to active `v1.0.0`.
  - App continues running uninterrupted using existing active bundle.
- **Acceptance Criteria:** Zero crash; zero string corruption; client retries on next resume.

---

### Scenario 11: Invalid Checksum (Tampered / Incomplete Bytes)
- **Pre-conditions:** Bundle download completes, but bytes were corrupted in transit (simulated byte flip).
- **Actions:** Client computes SHA-256 of downloaded file.
- **Expected Behavior:**
  - Gate 1 detects: `computed_sha != manifest.checksum`.
  - File is discarded and permanently deleted from temporary storage.
  - Version `v1.1.0` is **rejected** and never loaded into memory.
  - Existing bundle remains active.
- **Acceptance Criteria:** Security violation logged to telemetry; zero untrusted code execution.

---

### Scenario 12: Invalid Schema (Malformed JSON Payload)
- **Pre-conditions:** Downloaded bundle has valid checksum, but JSON content violates `published-bundle.schema.json` (e.g. `strings` object missing).
- **Actions:** Client parses JSON and runs Draft-07 validator.
- **Expected Behavior:**
  - Gate 2 schema validation fails.
  - Bundle is rejected and deleted from cache.
  - Client preserves current active bundle.
- **Acceptance Criteria:** App does not throw `NullPointerException` or `JSONDecodeError`; current bundle stays active.

---

### Scenario 13: Missing Translation Key in Target Bundle (Tier 2 Fallback)
- **Pre-conditions:** Thai bundle `th` is active. A newly added key `auth.btn.biometric_login` exists in English bundle but is missing from Thai bundle.
- **Actions:** Screen requests string for `auth.btn.biometric_login`.
- **Expected Behavior:**
  - Tier 1 lookup in Thai bundle misses.
  - Tier 2 lookup checks English remote bundle.
  - Key is found in English bundle -> returns `"Sign in with Face ID / Fingerprint"`.
- **Acceptance Criteria:** English string renders cleanly; raw key string is never displayed.

---

### Scenario 14: Missing English Key in Remote Bundle (Tier 3 Fallback)
- **Pre-conditions:** Remote bundle misses a legacy key entirely.
- **Actions:** UI requests string.
- **Expected Behavior:**
  - Tier 1 misses; Tier 2 misses.
  - Tier 3 queries native `Localizable.strings` (iOS) or `strings.xml` (Android).
  - Native string renders.
- **Acceptance Criteria:** Native bundled string renders cleanly.

---

### Scenario 15: Corrupted Cache on Disk
- **Pre-conditions:** Device storage experiences filesystem corruption; cached bundle JSON contains truncated bytes.
- **Actions:** App launches.
- **Expected Behavior:**
  - Client attempts to parse cached file; detects JSON corruption.
  - Discards corrupted file from disk.
  - Falls back to native bundled strings.
  - Initiates fresh background download of valid bundle from CDN.
- **Acceptance Criteria:** App recovers automatically from disk corruption without requiring user re-install.

---

### Scenario 16: Rollback Initiated by Administrator
- **Pre-conditions:** Locale `en` was running `v1.0.1`. Administrator executes rollback to `v1.0.0` in Firebase manifest.
- **Actions:** Mobile app performs background manifest sync.
- **Expected Behavior:**
  - Client detects manifest version reverted to `1.0.0`.
  - Manifest reports `rollback_metadata.is_rollback: true`.
  - Client loads cached `1.0.0` bundle from disk (retained per cache policy).
  - Atomically swaps active table back to `1.0.0`.
  - Dispatches UI refresh.
- **Acceptance Criteria:** Instantaneous rollback; zero network download required if `1.0.0` was retained in cache; UI updates cleanly.

---

### Scenario 17: Concurrent Rapid Language Changes (Stress / Thread Safety)
- **Pre-conditions:** User rapidly toggles between projects with different languages in rapid succession.
- **Actions:** 10 rapid project selection events dispatched within 2 seconds.
- **Expected Behavior:**
  - Concurrency barrier / StateFlow serializes requests.
  - Obsolete mid-flight downloads are cancelled.
  - Final settling state matches the last selected project language.
- **Acceptance Criteria:** Zero race conditions; zero deadlocks; zero crashes; memory usage remains constant.
