# EthOS Semantic Mapping Review & Decision Report

**Analysis Phase:** Phase 2.1 Governance & Semantic Review  
**Catalog Reference:** [`catalog/proposed-semantic-key-mapping-v2.json`](file:///Users/shivvaishnav/Documents/Projects/ethos/ethos-localization/catalog/proposed-semantic-key-mapping-v2.json)  
**Total Assessed Keys:** 618 Keys (2,277 Source Records)  

---

## 1. Decision Distribution Overview

Every proposed semantic key in the V2 catalog has been evaluated against its UI usage, screen context, module domain, and source references. The distribution of decisions is:

```mermaid
pie title Semantic Review Decisions (618 Keys)
    "PROPOSE_PLATFORM_SPECIFIC (460)" : 460
    "PROPOSE_SHARED (110)" : 110
    "NEEDS_HUMAN_REVIEW (32)" : 32
    "EXCLUDE_NON_USER_FACING (14)" : 14
    "EXTRACTION_DEFECT (2)" : 2
```

| Decision Category | Key Count | Source Record Count | Action Required |
| :--- | :---: | :---: | :--- |
| **`PROPOSE_SHARED`** | **110** | **948** | Ready for approval. Clear cross-platform semantic parity. |
| **`PROPOSE_PLATFORM_SPECIFIC`** | **460** | **1,215** | Ready for approval. Platform-exclusive native feature copy. |
| **`NEEDS_HUMAN_REVIEW`** | **32** | **96** | Requires architectural/team sign-off (see Section 2). |
| **`EXCLUDE_NON_USER_FACING`** | **14** | **16** | Exclude from translation catalog (see Section 3). |
| **`EXTRACTION_DEFECT`** | **2** | **2** | Code corruption/defective syntax; exclude from catalog. |
| **Total** | **618** | **2,277** | **100% of Mobile Strings Accounted For** |

---

## 2. Deep Dive: `NEEDS_HUMAN_REVIEW` (32 Keys)

The 32 keys flagged for human review fall into three distinct subcategories:

### 2.1 Generic Words with Multi-Screen Contexts (11 Keys)
Short action verbs and single-word labels often appear across unrelated screens. In target languages like German, Vietnamese, or Polish, their translations may vary based on grammatical case, verb vs noun form, or target object.

| Proposed Semantic Key | English Text | iOS Occurrences | Android Occurrences | Contexts & Screens | Architecture Recommendation |
| :--- | :--- | :---: | :---: | :--- | :--- |
| `chat.btn.cancel` | `"Cancel"` | 12 | 5 | Alert dialogues, modal dismissal, chat menus, media pickers | **Consolidate** as `common.btn.cancel` for general alerts; add `chat.composer.btn_cancel` only if custom UI requirements exist. |
| `mediacapture.lbl.done` | `"Done"` | 4 | 4 | Video recording completion, multi-choice selection, keyboard dismissal | **Split**: `mediacapture.btn.done` for recording flow vs `common.action.done` for keyboard/forms. |
| `authentication.error.errorstr` | `"Error"` | 37 | 3 | Generic alert title across networking, authentication, and validation | **Consolidate** as `common.alert_title.error`. |
| `chat.lbl.audio` | `"Audio"` | 7 | 4 | Message bubble type indicator vs media tab picker | **Clarify**: Noun category in media tabs vs label on audio bubbles. Recommend `chat.media_type.audio`. |
| `profile.alert_act.camera` | `"Camera"` | 4 | 3 | Permission dialog prompt vs photo picker sheet option | **Recommend**: `common.action.open_camera` vs `permissions.camera.title`. |
| `projectmanagement.btn.details` | `"Details"` | 5 | 8 | Navigation bar title vs table cell header | **Recommend**: `project.nav.title_details`. |
| `chat.lbl.next` | `"Next"` | 1 | 3 | Survey navigation vs onboarding step | **Recommend**: `survey.btn.next` vs `onboarding.btn.next`. |
| `mediacapture.lbl.photo` | `"Photo"` | 3 | 2 | Single photo capture mode vs media gallery tab | **Recommend**: `mediacapture.mode.photo`. |
| `chat.btn.next_step` | `"Send"` | 6 | 9 | Chat message transmit button | **Recommend**: `chat.composer.btn_send`. (Key was mislabeled `next_step` in Android audit). |
| `mediacapture.btn.submit` | `"Submit"` | 10 | 10 | Task submission, survey completion, feedback form | **Recommend**: `tasks.action.btn_submit` vs `survey.action.btn_submit`. |
| `chat.alert_act.video` | `"Video"` | 7 | 9 | Chat attachment button vs video task filter | **Recommend**: `chat.media_type.video`. |

---

### 2.2 Module Classification Asymmetries (18 Keys)
Identical strings extracted under differing modules on iOS vs Android due to UI hierarchy (e.g., storyboard navigation controller vs Android activity):

| Proposed Semantic Key | English Text | iOS Module | Android Module | Recommended Canonical Module & Key |
| :--- | :--- | :---: | :---: | :--- |
| `navigation.hint.email` | `"Email"` | `Navigation` | `Authentication` | **`auth.field.hint_email`** |
| `navigation.hint.email_address` | `"Email Address"` | `Navigation` | `Authentication` | **`auth.field.hint_email_address`** |
| `navigation.btn.alreadyhavecodestr` | `"Already have a code? Click here"` | `Navigation` | `Authentication` | **`auth.login.btn_have_code`** |
| `navigation.lbl.enterpasswordresetcodetext` | `"Enter the code you received via email..."` | `Navigation` | `Authentication` | **`auth.reset_password.lbl_instructions`** |
| `navigation.alert_msg.exitapp` | `"Are you sure you want to logout of EthOS?"` | `Navigation` | `Profile` | **`profile.logout.dialog_confirm_message`** |
| `chat.alert_act.email_link` | `"Email Link"` | `Chat` | `LocalizationResources` | **`chat.menu.action_email_link`** |
| `navigation.lbl.project_overview` | `"Overview"` | `Navigation` | `ProjectManagement` | **`project.tab.title_overview`** |
| *(Additional 11 items)* | *(See [`proposed-semantic-key-mapping-v2.csv`](file:///Users/shivvaishnav/Documents/Projects/ethos/ethos-localization/catalog/proposed-semantic-key-mapping-v2.csv))* | Various | Various | Re-align to functional domain module. |

*Recommendation:* Reclassify all 18 items to their functional domain modules, transforming them into `PROPOSE_SHARED`.

---

### 2.3 Shared Template Format Strings (3 Keys)
Strings containing dynamic arguments with syntax differences between platforms:

| Proposed Semantic Key | Base English Template | iOS Specifier | Android Specifier | Canonical Placeholders |
| :--- | :--- | :--- | :--- | :--- |
| `localizationresources.lbl.entry_completed` | `"%1$d of %2$d completed"` | `%d of %d` | `%1$d of %2$d` | `completed_count` (int), `total_count` (int) |
| `localizationresources.lbl.info_desktop_screen_recording` | `"You must complete this screen recording task... Please go to %1$s..."` | `%@` | `%1$s` | `desktop_login_url` (string) |
| `chat.lbl.info_heat_map` | `"You must complete this Heat Map task... Please go to %1$s..."` | `%@` / `\()` | `%1$s` | `desktop_login_url` (string) |

*Recommendation:* Approve as `PROPOSE_SHARED` using the canonical positional format specifications.

---

## 3. Exclusions & Defects (16 Keys)

Recorded in [`catalog/exclusion-candidates.json`](file:///Users/shivvaishnav/Documents/Projects/ethos/ethos-localization/catalog/exclusion-candidates.json):

### 3.1 Extraction Defects (2 Keys)
1. `localizationresources.txt.popmenudict_constants_keyname_kmenutitle`: `\((popMenuDict[Constants.KeyName.kMenuTitle] as? String)!)` (L19 in iOS `Localizable.strings`). Defective code interpolation syntax mistakenly placed inside string resource.
2. `core.lbl.your_user_role_is_currently`: `Html.fromHtml("<font color='#000000'>Your user role is currently set to view only...</font>")` in Android `EthosAuthenticationUtils.java:111`. Java method call embedded directly into string argument.

### 3.2 Non-User-Facing Exclusions (14 Keys)
1. `.fileProvider` (`file_provider_name` in Android `strings.xml`) — Technical Android FileProvider authority string.
2. `text/plain` (`textt` in Android `strings.xml`) — Technical MIME type identifier.
3. `knklnnn` (Android layout `activity_notific_test.xml`) — Developer test keystrokes.
4. `Coffee` (Android layout `chips_ediitext.xml`) — Design-time layout preview mock text.
5. `caksnklcnak` (Android layout `content_project_details.xml`) — Design-time mock text.
6. `acjasc` (Android layout `message_mcq_scale_left.xml`) — Design-time mock text.
7. `acjasc` (Android layout `message_mcq_scale_right.xml`) — Design-time mock text.
8. `asclmlsac` (Android layout `message_reply_layout.xml`) — Design-time mock text.
9. `#asckamc` (Android layout `message_reply_layout.xml`) — Design-time mock text.
10. `test` (Android layout `notification_list_items.xml:27`) — Design-time placeholder.
11. `test` (Android layout `notification_list_items.xml:37`) — Design-time placeholder.
12. `TextView` (Android layout `tag_item_details.xml:25`) — IDE default placeholder.
13. `noNotificationContentDesc` (Android menu `home_menu.xml:10`) — Unlocalized code attribute identifier.
14. `Home_Menu` (Android menu `home_menu.xml:15`) — Unlocalized code attribute identifier.

---

## 4. Analysis of 164 Hardcoded Candidates

Across both codebases, all 164 hardcoded candidates extracted during audit were categorized:

| Classification | Count | Description & Examples |
| :--- | :---: | :--- |
| **Confirmed User-Facing** | **91** | Legitimate UI strings hardcoded in Swift/XML: `"Start Recording"`, `"Dashboard"`, `"Goto my Tasks"`, `"Loading..."`. |
| **Accessibility Text** | **58** | VoiceOver labels and Android content descriptions: `"Use this button to go back a page"`. |
| **Preview / Mock Content** | **9** | Layout preview strings: `"Coffee"`, `"media label"`, `"This is question"`. Excluded from translation. |
| **Developer / Test Strings** | **3** | Layout test data: `"knklnnn"`, `"test"`. Excluded from translation. |
| **Technical Identifiers** | **2** | Raw menu XML identifiers: `"noNotificationContentDesc"`, `"Home_Menu"`. Excluded from translation. |
| **Extraction Defects** | **1** | Android `Html.fromHtml(...)` string in `EthosAuthenticationUtils.java`. Excluded from translation. |
| **Total Hardcoded Records** | **164** | **77 iOS candidates + 87 Android candidates** |
