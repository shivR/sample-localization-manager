# EthOS Localization Reconciliation Discrepancy & Correction Report

**Analysis Date:** March 2025 / Phase 2.2 Independent Verification  
**Auditor:** Senior Localization Systems Architect  
**Target Repository:** `ethos-localization`  
**Purpose:** Formal documentation and correction of numerical and report discrepancies identified during Phase 2.1 validation.

---

## 1. Discrepancy 1: Generic Words Count (11 Keys vs. 13 Listed Words)

### 1.1 The Inconsistency
In the Phase 2.1 report text ([`reports/semantic-review-decisions.md`](file:///Users/shivvaishnav/Documents/Projects/ethos/ethos-localization/reports/semantic-review-decisions.md)), the prose stated:
> *"In particular, inspect generic words such as: Cancel, Done, Error, Audio, Camera, Details, Save, Continue, Next, Photo, Send, Submit, Video"*

This listed **13 words**, whereas the summary table and metrics reported **11 keys**.

### 1.2 Investigation & Root Cause
A query across all 142 shared cross-platform mappings revealed that exactly **11 keys** correspond to single generic words. The discrepancy arose because two words from the reference set (`Save` and `Continue`) did not produce shared exact-match keys:

1. **`"Save"`**: Neither the iOS nor Android inventory contains standalone `"Save"` as a button or UI label. Both platforms use `"Submit"`, `"Done"`, `"Send"`, or compound phrases (e.g., `"Save Changes"`).
2. **`"Continue"`**:
   - In iOS, the word appears in Title Case: `'Continue'` (13 occurrences across `Localizable.strings:92`, `MediaPickerPresenter.swift:140`, `RecordingHelper.swift:36`, etc.).
   - In Android, the word appears in ALL CAPS: `'CONTINUE'` (`continueStr` in `strings.xml:93` and `ActivityEthosCamera.java:40`).
   Because the reconciliation exact-matching was case-sensitive, `'Continue'` and `'CONTINUE'` were not matched in Step 1, producing two separate platform-specific keys:
   - iOS: `localizationresources.txt.continue` (`IOS_ONLY`)
   - Android: `localizationresources.txt.continuestr` (`ANDROID_ONLY`)

### 1.3 The 11 Actual Shared Generic Keys
The 11 verified shared generic keys are:

| # | Proposed Semantic Key | Base English Text | iOS Occurrences | Android Occurrences |
| :-: | :--- | :--- | :---: | :---: |
| 1 | `chat.lbl.audio` | `"Audio"` | 7 | 4 |
| 2 | `profile.alert_act.camera` | `"Camera"` | 4 | 3 |
| 3 | `chat.btn.cancel` | `"Cancel"` | 12 | 5 |
| 4 | `projectmanagement.btn.details` | `"Details"` | 5 | 8 |
| 5 | `mediacapture.lbl.done` | `"Done"` | 4 | 4 |
| 6 | `authentication.error.errorstr` | `"Error"` | 37 | 3 |
| 7 | `chat.lbl.next` | `"Next"` | 1 | 3 |
| 8 | `mediacapture.lbl.photo` | `"Photo"` | 3 | 2 |
| 9 | `chat.btn.next_step` | `"Send"` | 6 | 9 |
| 10 | `mediacapture.btn.submit` | `"Submit"` | 10 | 10 |
| 11 | `chat.alert_act.video` | `"Video"` | 7 | 9 |

*Correction Action:* During human review, recommend merging `localizationresources.txt.continue` and `localizationresources.txt.continuestr` into canonical shared key `common.btn.continue`, expanding the shared generic words count to 12.

---

## 2. Discrepancy 2: Human-Review Key Set Integrity (32 Keys)

### 2.1 Verification of Uniqueness
All 32 keys flagged with `decision: "NEEDS_HUMAN_REVIEW"` in [`catalog/proposed-semantic-key-mapping-v2.json`](file:///Users/shivvaishnav/Documents/Projects/ethos/ethos-localization/catalog/proposed-semantic-key-mapping-v2.json) were verified for uniqueness:
- Total flagged records: **32**
- Distinct semantic keys: **32**
- Duplicate key count: **0**

### 2.2 Exhaustive Category Partition
The 32 keys account for 100% of the review set across three mutually exclusive categories:

$$\text{Review Keys (32)} = \text{Generic Words (11)} + \text{Module Asymmetries (18)} + \text{Placeholder Variations (3)}$$

1. **Generic Words (11 keys)**: Short action verbs and UI labels with multi-screen usage requiring UI context disambiguation.
2. **Module Classification Asymmetries (18 keys)**: Identical English text classified under `Navigation` on iOS (due to storyboard packaging) vs `Authentication`, `Tasks`, or `ProjectManagement` on Android.
3. **Placeholder Template Variations (3 keys)**: Cross-platform format specifier differences (`%d of %d` vs `%1$d of %2$d`, `%@` vs `%1$s`).

---

## 3. Discrepancy 3: Platform-Exclusive Counts (197 iOS vs. 263 Android)

### 3.1 Mathematical Derivation
The reconciliation metrics report stated **197 iOS-exclusive** and **263 Android-exclusive** keys, while match type totals were **198 `IOS_ONLY`** and **278 `ANDROID_ONLY`**.

The exact relationship is:
1. **iOS Platform-Exclusive**:
   - Total `IOS_ONLY` keys: 198
   - Exclusions / Defects: 1 (`localizationresources.txt.popmenudict_constants_keyname_kmenutitle`)
   - Clean `PROPOSE_PLATFORM_SPECIFIC`: $$198 - 1 = \mathbf{197}$$
2. **Android Platform-Exclusive**:
   - Total `ANDROID_ONLY` keys: 278
   - Exclusions (`EXCLUDE_NON_USER_FACING`): 14 (test data, mock layouts, technical tokens)
   - Defects (`EXTRACTION_DEFECT`): 1 (`core.alert_msg.html_fromhtml_font_color`)
   - Clean `PROPOSE_PLATFORM_SPECIFIC`: $$278 - 14 - 1 = \mathbf{263}$$
3. **Total Clean Platform-Specific Keys**:
   $$197 (\text{iOS}) + 263 (\text{Android}) = \mathbf{460}$$

---

## 4. Discrepancy 4: 100% Source Record Traceability (2,277 Records)

An automated integrity scan verified the linkage between the 618 proposed keys and the raw source inventories:
- Total original iOS records in `ios-string-inventory.json`: **1,017**
- Total original Android records in `android-string-inventory.json`: **1,260**
- Total original workspace records: **2,277**
- Total linked iOS references across all 618 keys: **1,017 (0 missing, 0 duplicated)**
- Total linked Android references across all 618 keys: **1,260 (0 missing, 0 duplicated)**

Every single extracted string instance is preserved and traceable to its exact file path and line number.

---

## 5. Discrepancy 5: Verification of 16 Exclusion Candidates

The 16 items in [`catalog/exclusion-candidates.json`](file:///Users/shivvaishnav/Documents/Projects/ethos/ethos-localization/catalog/exclusion-candidates.json) were audited against their source files:
- **`EXTRACTION_DEFECT` (2 items)**:
  1. `localizationresources.txt.popmenudict_constants_keyname_kmenutitle` (iOS `Localizable.strings:19`)
  2. `core.alert_msg.html_fromhtml_font_color` (Android `EthosAuthenticationUtils.java:111`)
- **`EXCLUDE_NON_USER_FACING` (14 items)**:
  - Technical tokens: `.fileProvider`, `text/plain` (2 items)
  - Layout preview mock content: `Coffee`, `media label`, `This is question`, `caksnklcnak`, `acjasc`, `asclmlsac`, `#asckamc` (7 items)
  - Test keystrokes: `knklnnn`, `test` (3 items)
  - Layout/Menu technical identifiers: `TextView`, `noNotificationContentDesc`, `Home_Menu` (3 items)

---

## 6. Reassessment of Extraction Defects & User-Facing Text Recovery

### 6.1 Android: Recovery of User-Facing Text in `EthosAuthenticationUtils.java:111`
- **Source Inspection**: Line 111 of `EthosAuthenticationUtils.java`:
  ```java
  public static void showPermissionDeniedAlert(Context context) {
      new AlertDialog.Builder(context)
              .setTitle("Permission denied")
              .setMessage("Html.fromHtml(\"<font color='#000000'>Your user role is currently set to view only. To change your user role, please contact the project owner or moderator.</font>")
              .setCancelable(false)
              .setPositiveButton("Ok", null).show();
  }
  ```
- **Finding**: The developer accidentally enclosed `Html.fromHtml(...)` in double quotation marks inside `.setMessage(...)`. Consequently, the extraction tool captured the entire literal string argument as a defect.
- **User-Facing Recovery**: The actual string displayed to users is:
  > *"Your user role is currently set to view only. To change your user role, please contact the project owner or moderator."*
- **Correction Proposal**:
  1. Do not discard this message. Recover it as a genuine user-facing string under canonical key:
     `auth.permission.alert_view_only_message`
  2. Record a remediation advisory for the Android development team to fix the code syntax in `EthosAuthenticationUtils.java`:
     ```java
     // Recommended Android fix:
     .setMessage(context.getString(R.string.user_role_view_only_message))
     ```

### 6.2 iOS: Dead Code Resolution in `Localizable.strings:19`
- **Source Inspection**: Line 19 of `en.lproj/Localizable.strings`:
  ```strings
  "\((popMenuDict[Constants.KeyName.kMenuTitle] as? String)!)"  = "\((popMenuDict[Constants.KeyName.kMenuTitle] as? String)!)";
  //Used in: PopMenuViewController.swift
  ```
- **Finding**: A previous automated extraction script erroneously copied an in-line Swift interpolation expression from `PopMenuViewController.swift` into all 12 native `.strings` files.
- **Intended Runtime Values**: The runtime values passed to `popMenuDict[Constants.KeyName.kMenuTitle]` are loaded directly from `PopMenu.plist`:
  - `popup_entries`: `"Entries"`
  - `popup_tasks`: `"Tasks"`
  - `popup_workspaces`: `"Workspaces"`
  All three menu titles are already independently extracted into the inventory with high confidence.
- **Correction Proposal**:
  Confirm rejection of `"\((popMenuDict[Constants.KeyName.kMenuTitle] as? String)!)"` as dead code. Flag for the iOS team to safely delete line 19 from `Localizable.strings` across all `.lproj` folders.
