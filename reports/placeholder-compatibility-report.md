# EthOS Dynamic Placeholder Compatibility Report

**Analysis Phase:** Phase 2.1 Dynamic String & Placeholder Normalization  
**Validator:** Senior Localization Systems Engineer  
**Status:** Verification Complete — Common Representation Established  
**Related Catalog:** [`catalog/proposed-semantic-key-mapping-v2.json`](file:///Users/shivvaishnav/Documents/Projects/ethos/ethos-localization/catalog/proposed-semantic-key-mapping-v2.json)  

---

## 1. Executive Summary

Mobile platforms use fundamentally different format specifiers to interpolate dynamic values at runtime:
- **iOS / Swift**: `%@` (objects/strings), `%d` / `%ld` (integers), `%f` (floats), and Swift in-line interpolation `\(expression)`.
- **Android / Kotlin / Java**: `%s` / `%1$s` (strings), `%d` / `%1$d` (integers), and positional indexing (`%1$`, `%2$`).

This report audits all **41 placeholder occurrences** across the mobile codebases (9 iOS records, 32 Android records), resolves syntax divergence across **12 distinct template patterns**, and establishes the **Canonical Placeholder Representation** for the EthOS Localization Catalog.

> [!IMPORTANT]
> **Safety Invariant:** In accordance with repository constraints, **no mobile application source code was modified**. The canonical placeholder definitions serve as the contract governing catalog schemas, translator instructions, and export compilers.

---

## 2. Canonical Placeholder Representation

Each placeholder embedded in a localized string is formally represented in the central catalog as a strongly typed, named object:

```json
{
  "name": {
    "type": "string",
    "required": true,
    "position": 1,
    "ios_format": "%@",
    "android_format": "%1$s",
    "example": "https://desktop.ethosapp.com"
  }
}
```

### Supported Data Types
- `string`: Alphanumeric text, URLs, usernames, project names.
- `int`: Discrete integer counts, completed tasks, progress percentages.
- `float`: Decimals, ratings, durations.
- `date`: Localized date and time timestamps.
- `currency`: Monetary values with locale symbols.

---

## 3. Template-by-Template Compatibility Matrix

### 3.1 Shared Cross-Platform Templates (3 Patterns)

#### 1. Entry Completion Counter (`localizationresources.lbl.entry_completed`)
- **Base English Text**: `"%1$d of %2$d completed"`
- **iOS Mechanism**: `NumberOfCompletedTaskMessage` in `ILocalizable_EN.strings` (`"%d of %d completed"`)
- **Android Mechanism**: `entry_completed` in `strings.xml` (`"%1$d of %2$d completed"`)
- **Canonical Placeholders**:
  ```json
  {
    "completed_count": {
      "type": "int",
      "required": true,
      "position": 1,
      "ios_format": "%d",
      "android_format": "%1$d",
      "example": "3"
    },
    "total_count": {
      "type": "int",
      "required": true,
      "position": 2,
      "ios_format": "%d",
      "android_format": "%2$d",
      "example": "5"
    }
  }
  ```
- **Linguistic Hazard**: On iOS, the non-positional `%d of %d` causes translation bugs in languages that invert word order (e.g., target language requiring `Total: %2$d, Done: %1$d`). The central compiler will emit `%1$d of %2$d` for Android and `%1$@ of %2$@` / positional format for iOS runtime.

---

#### 2. Screen Recording Desktop Login Notice (`localizationresources.lbl.info_desktop_screen_recording`)
- **Base English Text**: `"You must complete this screen recording task on a laptop or desktop computer. Please go to %1$s on your laptop or desktop computer..."`
- **iOS Mechanism**: `DesktopRecordingAlertMesssage` in `ILocalizable_EN.strings` (`"...Please go to %@ on your laptop..."`)
- **Android Mechanism**: `info_desktop_screen_recording` in `strings.xml` (`"...Please go to %1$s on your laptop..."`)
- **Canonical Placeholders**:
  ```json
  {
    "desktop_login_url": {
      "type": "string",
      "required": true,
      "position": 1,
      "ios_format": "%@",
      "android_format": "%1$s",
      "example": "https://desktop.ethosapp.com"
    }
  }
  ```
- **Compatibility Verdict**: **100% Compatible**. Both platforms pass a single URL string parameter.

---

#### 3. Heat Map Desktop Task Notice (`chat.lbl.info_heat_map`)
- **Base English Text**: `"You must complete this Heat Map task on a laptop or desktop computer. Please go to %1$s on your laptop or desktop computer..."`
- **iOS Mechanism**: Dual extraction:
  1. `Localizable.strings`: uses `%@`
  2. `ChatViewModel.swift:485`: calls `localString("...Please go to \(Constants.EthOSAPI.kDesktopLoginUrl)...")`
- **Android Mechanism**: `info_heat_map` in `strings.xml` (`"...Please go to %1$s..."`)
- **Canonical Placeholders**:
  ```json
  {
    "desktop_login_url": {
      "type": "string",
      "required": true,
      "position": 1,
      "ios_format": "%@",
      "android_format": "%1$s",
      "example": "https://desktop.ethosapp.com"
    }
  }
  ```
- **Compatibility Verdict**: **Compatible in Catalog**. Note that iOS Swift code has a known extraction defect (`err-dynamic-localstring-l485`) due to in-line string interpolation inside `localString(...)`; when runtime localization is wired up, iOS code should pass `Constants.EthOSAPI.kDesktopLoginUrl` as a format parameter.

---

### 3.2 Platform-Exclusive Templates (9 Patterns)

#### iOS-Exclusive Templates (2 Patterns)
1. **Chat Text Message Accessibility** (`chat.acc.text_message_accessibility_label`):
   - Text: `"%@: %@"`
   - Placeholders: `sender_name` (string, pos 1, `%@`), `message_body` (string, pos 2, `%@`).
2. **Chat Media Message Accessibility** (`chat.acc.media_message_accessibility_label`):
   - Text: `"%@: media message"`
   - Placeholders: `sender_name` (string, pos 1, `%@`).

#### Android-Exclusive Templates (7 Patterns)
1. **Resend Code Countdown** (`core.lbl.resend_code_in`):
   - Text: `"Resend code in %1$s"`
   - Placeholders: `countdown_duration` (string, pos 1, `%1$s`, example: `"00:45"`).
2. **Video Upload Progress** (`mediacapture.lbl.video_upload_notification_progress`):
   - Text: `"%1$d%% uploaded"`
   - Placeholders: `upload_percentage` (int, pos 1, `%1$d`, example: `75`).
3. **Open Project Button Description** (`projectmanagement.acc.openbuttoncontentdescription`):
   - Text: `"Use this button to open %1$s project"`
   - Placeholders: `project_name` (string, pos 1, `%1$s`, example: `"Retail Study"`).
4. **Notification Count Description** (`navigation.acc.countnotificationcontentdesc`):
   - Text: `"...You currently have at least %1$d available notification."`
   - Placeholders: `notification_count` (int, pos 1, `%1$d`, example: `4`).
5. **Survey Choice Description** (`surveys.acc.selectoptioncontentdesc`):
   - Text: `"Use this button to select this answer choice, %1$s"`
   - Placeholders: `choice_name` (string, pos 1, `%1$s`, example: `"Strongly Agree"`).
6. **Selected Checkbox Description** (`surveys.acc.selectedcheckboxcontentdesc`):
   - Text: `"You have %1$s selected..."`
   - Placeholders: `choice_name` (string, pos 1, `%1$s`, example: `"Option A"`).
7. **Unselected Checkbox Description** (`surveys.acc.unselectedcheckboxcontentdesc`):
   - Text: `"Use this button to select %1$s..."`
   - Placeholders: `choice_name` (string, pos 1, `%1$s`, example: `"Option A"`).

---

## 4. Format Linter Enforcement Rules

When translations are generated in subsequent phases, the validation engine (`scripts/validate/`) will enforce these rules:
1. **Token Preservation**: Every placeholder defined in `canonical_placeholders` must exist in the translated string.
2. **Type Safety**: Format specifiers cannot change types during translation (e.g. translating `%1$d` into `%1$s` is rejected).
3. **Positional Reordering**: Translators may reorder positional arguments (e.g., swapping `%1$s` and `%2$s`) if required by target language syntax, but total token counts must match.
4. **Escaping**: Literal percent signs must be escaped according to platform rules (`%%` on iOS and Android).
