# EthOS iOS Localization Validation & Reconciliation Findings

**Document:** Data Validation, Discrepancy Reconciliation & Defect Classification  
**Auditor:** Senior iOS Architect & Localization Engineer  
**Date:** March 2025  
**Artifact Directory:** `ethos-localization-audit/`  
**Target Repository:** `ethos-ios` (Git Commit SHA: `4befed0373354b07ee77da921e27fa3ca78d320b`)

---

## 1. Overview & Verification Objective

This document provides a granular technical validation of the EthOS iOS localization extraction artifacts. It reconciles numerical discrepancies between initial summary drafts and the finalized machine-readable inventory (`ios-string-inventory.json`), classifies identified extraction errors, documents internal resource anomalies, and establishes the exact data integrity baseline for cross-platform consolidation.

---

## 2. Reconciliation of Summary Counts vs Actual Inventory JSON

### 2.1 Source Type Reconciliation

An audit comparison between the preliminary draft summary (`ios-localization-summary.md`) and the verified JSON inventory (`ios-string-inventory.json`) revealed minor reporting variances in the draft markdown text. The underlying JSON and CSV data files are identical and have remained stable at **1,017 records**.

| Source Type (`sourceType`) | Preliminary Summary Draft | Reconciled Inventory JSON | Net Variance | Root Cause Analysis |
| :--- | :---: | :---: | :---: | :--- |
| **`swift_source`** | 456 | **463** | +7 | Preliminary draft excluded 7 `NSLocalizedString` calls in helper categories; JSON includes all 463 calls (354 `localString` + 109 `NSLocalizedString`). |
| **`strings_resource`** | 462 | **462** | 0 | Exact match across all native `.strings` files. |
| **`swift_hardcoded`** | 67 | **60** | -7 | 7 hardcoded items originally counted under Swift code were correctly attributed to XML attributes in unlocalized XIBs/Storyboards. |
| **`plist_resource`** | 15 | **15** | 0 | Exact match (`Languages.plist`: 12, `PopMenu.plist`: 3). |
| **`storyboard_resource`** | 10 | **6** | -4 | 4 dummy Interface Builder labels (`"Label"`, `"1"`, etc.) filtered out as non-user-facing test data. |
| **`xib_resource`** | 2 | **6** | +4 | Reclassified unlocalized base XIB labels from `GroupViewTableCell`, `TaskTableViewCell`, and `JSQMultiPhotoLayoutCell`. |
| **`objc_source`** | 1 | **0** | -1 | Commented-out `NSLocalizedString` call in `JSQMessagesViewController.m:162` was excluded from active code calls. |
| **`objc_hardcoded`** | 4 | **5** | +1 | Reconciled 5 VoiceOver accessibility labels in JSQMessages components. |
| **Total Inventory Records** | **1,017** | **1,017** | **0** | **Total record count remained invariant at 1,017.** |

---

### 2.2 Localization Mechanism Reconciliation

| Mechanism (`localizationMechanism`) | Draft Summary Count | Actual JSON Records | Unique Keys | Discrepancy & Reconciliation Details |
| :--- | :---: | :---: | :---: | :--- |
| **`localString`** | 354 | **354** | **170** | Exact match. 354 call sites reference 170 distinct keys in Swift code. |
| **`Localizable.strings`** | 176 | **176** | **176** | Exact match. 176 static entries in `en.lproj/Localizable.strings`. |
| **`ILocalizable_EN.strings`** | 170 | **170** | **168** | **Reconciled:** 170 resource entries, but **2 keys are duplicates**, yielding 168 unique keys. |
| **`NSLocalizedString`** | 103 | **109** | **59** | **Reconciled:** Draft summary omitted 6 helper call sites; actual JSON contains 109 call sites referencing 59 unique keys. |
| **`Main.strings`** | 89 | **89** | **89** | Exact match. 89 localized Interface Builder entries. |
| **`hardcoded`** | 77 | **77** | **0** | Exact match. 77 hardcoded strings (no existing keys). |
| **`plist`** | 15 | **15** | **3** | Exact match. 12 language values + 3 menu keys. |
| **`JSQMessages.strings`** | 7 | **7** | **7** | Exact match. 7 chat bundle strings. |
| **`InfoPlist.strings`** | 6 | **6** | **6** | Exact match. 6 privacy permission descriptions. |
| **`Release-InfoPlist.strings`** | 6 | **6** | **6** | Exact match. 6 release privacy descriptions. |
| **`TaskDescriptionOverlayView.strings`** | 5 | **5** | **5** | Exact match. 5 task overlay interface strings. |
| **`LaunchScreen.strings`** | 2 | **2** | **2** | Exact match. 2 launch screen strings. |
| **`Eth_MultiplePhotoMediaView.strings`** | 1 | **1** | **1** | Exact match. 1 photo media view string. |
| **Total** | **1,017** | **1,017** | **364** | **Total unique keys across all records: 364** |

---

## 3. Total Records vs Unique Localization Keys

A critical distinction for cross-platform consolidation is separating **record count (usage frequency)** from **unique semantic keys (translation assets)**:

- **Total Inventory Records (1,017):** Represents every source-code call site, interface attribute, and resource entry. Preserving multiple usages is mandatory for traceability.
- **Total Unique Keys (364):** Represents the distinct keys currently defined across all tables and code calls:
  - **345 keys** are defined in native `.strings` files (`Localizable.strings`: 176, `ILocalizable_EN.strings`: 168 unique, `Main.strings`: 89, `JSQMessages.strings`: 7, `InfoPlist.strings`: 6, `TaskDescriptionOverlayView.strings`: 5, `LaunchScreen.strings`: 2, `Eth_MultiplePhotoMediaView.strings`: 1, accounting for overlaps).
  - **3 keys** are defined in `PopMenu.plist` (`popup_entries`, `popup_tasks`, `popup_workspaces`).
  - **16 keys** are invoked in source code via `localString` / `NSLocalizedString` but **have no corresponding entry in any English `.strings` resource file** (relying on runtime fallback).

---

## 4. Evaluation and Classification of Extraction Errors

The three items cataloged in `ios-extraction-errors.json` were investigated and classified according to the audit framework:

### Error 1: `err-defective-key-popmenudict`
- **Location:** `en.lproj/Localizable.strings`, Line 19
- **Literal Text:** `"\((popMenuDict[Constants.KeyName.kMenuTitle] as? String)!)"  = "\((popMenuDict[Constants.KeyName.kMenuTitle] as? String)!)";`
- **Classification:** **Application Localization Defect**
- **Analysis:**  
  A previous automated script or manual copy-paste operation improperly extracted a Swift string interpolation statement from `PopMenuViewController.swift` and inserted it literally into `Localizable.strings`. The iOS runtime evaluates this key as a literal string starting with backslash and parenthesis.
- **Consolidation Action:**  
  Mark for exclusion. Do not translate or migrate this key into the cross-platform catalog.

### Error 2: `err-dynamic-localstring-l485`
- **Location:** `EthOS/ViewController/Chat Screens/Chat/ChatViewModel.swift`, Line 485
- **Source Code:**  
  ```swift
  description: localString("You must complete this Heat Map task on a laptop or desktop computer. Please go to \(Constants.EthOSAPI.kDesktopLoginUrl) on your laptop or desktop computer and log in with the username and password you received via email at the start of this project (this email also includes a link to the desktop portion of the project). If you changed the default password, you will use the new one you created.")
  ```
- **Classification:** **Application Localization Defect**
- **Analysis:**  
  The application code dynamically interpolates `Constants.EthOSAPI.kDesktopLoginUrl` inside the argument to `localString(...)`. Because `localString` performs a literal key lookup against `ILocalizable_*.strings`, the presence of a dynamic URL guarantees that the lookup will fail at runtime in all languages. The app silently falls back to the English string, making this alert permanently untranslatable in non-English projects.
- **Consolidation Action:**  
  In the cross-platform catalog, consolidate this string with the existing key `DesktopRecordingAlertMesssage` (which already uses a parameterized `%@` format). Refactor the iOS call site during migration to `String(format: localString("DesktopRecordingAlertMesssage"), Constants.EthOSAPI.kDesktopLoginUrl)`.

### Error 3: `uncertain-ios-localizable-l19-popmenudict-constants-ke-389176cd`
- **Location:** `en.lproj/Localizable.strings`, Line 19
- **Classification:** **Ambiguous Item Requiring Manual Review**
- **Analysis:**  
  This inventory record corresponds to the corrupt entry in Line 19 of `Localizable.strings`. The parser correctly captured it because it is an active line in a production `.strings` resource file, but flagged its classification as `UNCERTAIN` with a confidence score of `0.50`.
- **Consolidation Action:**  
  Requires formal human sign-off from the iOS engineering lead to verify that no legacy code dynamically constructs this exact key before it is purged from the shared localization repository.

---

## 5. Internal Resource Inconsistencies & Duplication

### 5.1 Internal Key Duplication in `ILocalizable_EN.strings`
The file `EthOS/Files/Localized String File/ILocalizable_EN.strings` contains **170 lines of key-value pairs**, but two keys appear twice with identical English translations:

1. **`"Your device could not send e-mail.Please check e-mail configuration and try again."`**
   - Line 96: `"Your device could not send e-mail.Please check e-mail configuration and try again."`
   - Line 270: `"Your device could not send e-mail.Please check e-mail configuration and try again."`
2. **`"Contact Tech Support"`**
   - Line 211: `"Contact Tech Support"`
   - Line 288: `"Contact Tech Support"`

**Technical Impact:** In iOS `.strings` parsing, when a key is duplicated within the same table, the last entry overwrites previous entries in the memory dictionary. While harmless in English, this creates ambiguity during translator handoff.

---

### 5.2 Key Drift Between `Localizable.strings` and `ILocalizable_EN.strings`

The application maintains two primary English translation files that have drifted significantly:
- `Localizable.strings` (Root Bundle): **176 keys**
- `ILocalizable_EN.strings` (Dynamic In-Project): **168 unique keys**
- **Common Shared Keys:** **109 keys**
- **Keys Exclusive to `Localizable.strings` (67 keys):**
  - Pre-login flows: `"A new password reset code has been sent..."`, `"Enter a valid email"`, `"Enter an email"`, `"Forgot Password"`, `"Login"`.
  - Media picker (Paparazzo): `"Allow EthOS to access your photo library"`, `"Allow access to camera"`, `"Album is empty"`, `"Photo"`.
  - App updates: `"EthOS App Update"`, `"EthOS has a required update. Please click Update Now below."`.
- **Keys Exclusive to `ILocalizable_EN.strings` (59 keys):**
  - Screen recording: `"recordingReadyToUpload"`, `"audioError"`, `"DesktopRecordingAlertMesssage"`.
  - Permissions: `"cameraPermissionTitle"`, `"cameraPermissionMessage"`, `"openSettings"`, `"OpenMicrophoneSettingsTitle"`.
  - Chat & Workspace: `"groupChat"`, `"noGroupsAvailable"`, `"enterChat"`, `"VIEW ENTRIES"`.

**Architectural Defect:** If a developer in a project screen calls `localString("Enter an email")`, lookup fails because the key only exists in `Localizable.strings`. The app falls back to the English key.

---

### 5.3 The 16 Keys Missing from Native English Resources

The audit identified **16 unique keys** that are actively invoked in Swift source code via `localString(...)` or `NSLocalizedString(...)` but **do not exist in either `Localizable.strings` or `ILocalizable_EN.strings`**:

```mermaid
flowchart LR
    A["Code Calls: localString('Next')"] --> B{"MMLocalization.localize()"}
    B -->|Lookup Table| C["ILocalizable_EN.strings"]
    C -->|Key Missing!| D["Fallback: Return Key Itself ('Next')"]
    D --> E["English UI: Displays 'Next' (Appears to work)"]
    D --> F["Spanish UI: Displays 'Next' (FAILED TRANSLATION)"]
```

| Missing Key Invoked in Code | Call Site File | Mechanism | Failure Mode in Non-English Project |
| :--- | :--- | :---: | :--- |
| **`"Desktop Screen Recording"`** | `ChatViewController.swift`, `TaskListViewModel.swift` | `localString` | Untranslated; displays English |
| **`"Email Link"`** | `ChatViewController.swift` | `localString` | Untranslated; displays English |
| **`"Enter another option"`** | `MatrixData.swift:15` | `localString` | Untranslated; displays English |
| **`"Heat Map"`** | `ChatViewController.swift`, `TaskListViewModel.swift` | `localString` | Untranslated; displays English |
| **`"Matrix Question"`** | `TaskListViewModel.swift`, `MatrixViewController.swift` | `localString` | Untranslated; displays English |
| **`"Multi Step Survey"`** | `TaskListViewModel.swift` | `localString` | Untranslated; displays English |
| **`"Next"`** | `ChatViewModel.swift` | `localString` | Untranslated; displays English |
| **`"Please enter another option"`** | `MatrixSurveyViewModel.swift:77` | `localString` | Untranslated; displays English |
| **`"Please enter comment."`** | `Constants.swift:686` | `localString` | Untranslated; displays English |
| **`"Please select answers for all options"`**| `MatrixSurveyViewModel.swift:83` | `localString` | Untranslated; displays English |
| **`"Start Survey"`** | `ChatViewModel.swift` | `localString` | Untranslated; displays English |
| **`"Tap to view"`** | `Constants.swift:691` | `localString` | Key mismatch: `notificationTapToView` |
| **`"The request failed."`** | `ServerRequestMediator.swift:60` | `NSLocalizedString` | Untranslated; displays English |
| **`"This message has been deleted."`** | `ChatDataModel.swift` | `localString` | Untranslated; displays English |
| **`"You must complete this Heat Map..."`** | `ChatViewModel.swift:485` | `localString` | Key mismatch due to dynamic URL interpolation |
| **`"error"`** (lowercase) | `RecordingInstructionsViewController.swift:58` | `localString` | Key mismatch: `"Error"` is capitalized in table |

---

## 6. VoiceOver Accessibility Audit Findings (59 Candidates)

The audit identified **59 hardcoded VoiceOver accessibility strings** across 14 View Controllers:

1. **Back Navigation (`accessibilityValue = "Use this button to go back a page"`):**  
   Hardcoded in `BaseViewController`, `TaskListView`, `ChatViewController`, `ModeratorChatViewController`, `ChatBaseViewController`, `ProfileViewController`, `NotificationsViewController`, `JoinStudiesViewController`, `HelpCenterViewController`, `GuideViewController`, `NewPasswordViewController`, `ResetOtpViewController`, and `Utility.swift`.
2. **Slide Menu Navigation (`accessibilityValue = "Use this button to see a bunch of other options..."`):**  
   Hardcoded in `UIViewController.swift:124, 136`.
3. **Chat Avatars & Actions:**  
   `"This is the moderator's avatar that lets you know the message came from him or her"` (3 controllers); `"This is a text bar where you can type additional information..."`; `"Use this button to send your message"`.
4. **Recording & Audio Controls:**  
   `"Use this button to start your video recording"`; `"Use this button to stop your video recording"`; `"To stop your audio recording use this button"`; `"If you use this button it will start recording again and your prior recording will be deleted"`.

> [!CRITICAL]
> **Accessibility Remediation:** None of these VoiceOver accessibility strings are localized. During cross-platform catalog consolidation, each of these 59 candidates must receive a dedicated semantic key (e.g. `accessibility_button_back_value`, `accessibility_chat_moderator_avatar_label`) to achieve WCAG and Apple Accessibility localization compliance.

---

## 7. Inventory Data Integrity Confirmation

1. **CSV and JSON Synchronization:**
   - `ios-string-inventory.json` contains exactly **1,017 records**.
   - `ios-string-inventory.csv` contains exactly **1,017 data rows** (verified via `csv.reader`).
   - Line count variance in basic line tools (e.g. `wc -l`) is caused by 9 records with embedded newline characters (`\n`) in `sourceText` or `comments`, which RFC 4180 CSV readers handle correctly.
2. **Duplicate Candidates Preservation:**
   - All **238 duplicate candidate groups** are preserved in `ios-duplicate-candidates.json`. No automated key merging was performed.
3. **Traceability Guarantee:**
   - Every entry contains a permanent file link, symbol, UI component, line number, and commit SHA (`4befed0373354b07ee77da921e27fa3ca78d320b`).

