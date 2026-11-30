# EthOS Semantic Key Review Required Report

**Status:** Flagged for Human / Architecture Review  
**Total Flagged Keys:** 158 of 618 proposed keys (25.6%)  
**Associated Catalog:** [`catalog/proposed-semantic-key-mapping.json`](file:///Users/shivvaishnav/Documents/Projects/ethos/ethos-localization/catalog/proposed-semantic-key-mapping.json)  

---

## 1. Overview & Review Objectives

In accordance with EthOS localization safety guidelines, **matching English text does not automatically mean matching semantic meaning**. 

During cross-platform reconciliation, **158 proposed semantic keys** were flagged as requiring explicit human or team review. These fall into six primary risk categories:
1. **Generic Word Context Collisions** (10 keys): Short common UI labels ("Cancel", "Done", "Save") used across divergent screens.
2. **Module Classification Asymmetries** (18 keys): Shared text classified under differing modules on iOS vs Android.
3. **Placeholder & Interpolation Variations** (3 keys): Discrepancies between iOS format specifiers (`%@`, `\()`) and Android specifiers (`%1$s`, `%1$d`).
4. **Technical & Corrupt Strings** (14 keys): Non-translatable tokens, MIME types, or malformed string resources.
5. **Hardcoded Unlocalized Candidates** (36 keys): Code or layout strings that may represent mock/test data rather than genuine user copy.
6. **Multi-Screen Duplication** (87 keys): Identical strings replicated across >2 distinct views/files.

---

## 2. Review Categories & Action Items

### 2.1 Technical & Corrupt String Candidates (Immediate Action: Exclude)
These strings were extracted from resource files or layouts but represent technical tokens, MIME types, or malformed syntax. **Recommendation: Reject from translation catalog and mark as technical/do-not-translate.**

| Proposed Semantic Key | English Text / Token | Origin | Severity | Recommendation |
| :--- | :--- | :--- | :---: | :--- |
| `localizationresources.txt.popmenudict_constants_keyname_kmenutitle` | `\((popMenuDict[Constants.KeyName.kMenuTitle] as? String)!)` | iOS `Localizable.strings` (L19) | High | **Reject**: Malformed Swift interpolation code inside `.strings` file. |
| `localizationresources.txt.file_provider_name` | `.fileProvider` | Android `strings.xml` (L4) | High | **Reject**: Technical Android FileProvider authority string. |
| `localizationresources.txt.textt` | `text/plain` | Android `strings.xml` (L38) | High | **Reject**: MIME type identifier; not user-facing. |
| `core.lbl.knklnnn` | `knklnnn` | Android XML layout | Medium | **Reject**: Developer test keystrokes left in layout XML. |
| `core.lbl.coffee` | `Coffee` | Android XML layout | Medium | **Reject**: Layout preview mock data. |
| `surveys.lbl.this_is_question` | `This is question` | Android XML layout | Medium | **Reject**: Survey placeholder/mock string. |

---

### 2.2 Placeholder Syntax & Dynamic Format Mismatches
Discrepancies in format specifiers between platforms must be standardized before generating translations.

| Proposed Semantic Key | Base English Text | iOS Mechanism | Android Mechanism | Resolution Requirement |
| :--- | :--- | :--- | :--- | :--- |
| `localizationresources.lbl.entry_completed` | `"%1$d of %2$d completed"` | `%d of %d completed` (`NumberOfCompletedTaskMessage`) | `%1$d of %2$d completed` (`entry_completed`) | **Adopt Canonical Positional**: Standardize on `{completed: int}` of `{total: int}` (`%1$d of %2$d`). |
| `chat.lbl.info_heat_map` | `"You must complete this Heat Map task on a laptop... Please go to %1$s..."` | Code interpolation: `\(Constants.EthOSAPI.kDesktopLoginUrl)` | Positional string: `%1$s` (`info_heat_map`) | **Adopt Dynamic Specifier**: Unify on `%1$s` (`%@` for iOS runtime). |
| `localizationresources.lbl.info_desktop_screen_recording` | `"You must complete this screen recording task on a laptop... Please go to %1$s..."` | Code interpolation in `DesktopRecordingAlertMesssage` | Positional string: `%1$s` (`info_desktop_screen_recording`) | **Adopt Dynamic Specifier**: Unify on `%1$s` (`%@` for iOS runtime). |

---

### 2.3 Generic Word Multi-Occurrence Collisions
Short generic action verbs and UI labels can require distinct translations depending on context in languages such as German, Finnish, or Vietnamese (e.g., "Save" changes vs "Save" file to disk; "Open" task vs "Open" camera).

| Semantic Key | Label | Platform Occurrences | iOS Existing Keys | Android Existing Keys | Recommended Action |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `chat.btn.cancel` | `"Cancel"` | 4 | `Cancel`, `PK2-ft-IRz.normalTitle` | `Cancel` | **Disambiguate**: Split into `common.btn.cancel` for general alerts, and screen-specific keys if modal action. |
| `mediacapture.lbl.done` | `"Done"` | 3 | `Done` | `Done` | **Review**: Check if "Done" is modal dismissal or completion indicator. |
| `chat.lbl.audio` | `"Audio"` | 2 | `Audio` | `Audio` | **Review**: Check if noun category (Media: Audio) or button action (Record Audio). |
| `profile.alert_act.camera` | `"Camera"` | 2 | `Camera` | `camera` | **Review**: Check if device permission label or picker button. |
| `projectmanagement.btn.details` | `"Details"` | 2 | `Details`, `5JR-b2-LpM.title` | `details` | **Review**: Verify navigation title vs button action. |

---

### 2.4 Module Classification Asymmetries
Strings with identical text extracted under different architectural modules on iOS vs Android due to navigation vs feature containment:

| Proposed Semantic Key | English Text | iOS Module | Android Module | Recommended Canonical Module |
| :--- | :--- | :---: | :---: | :---: |
| `navigation.hint.email` | `"Email"` | `Navigation` (Storyboard) | `Authentication` | **`Authentication`** |
| `navigation.hint.email_address` | `"Email Address"` | `Navigation` (Storyboard) | `Authentication` | **`Authentication`** |
| `navigation.btn.alreadyhavecodestr` | `"Already have a code? Click here"` | `Navigation` (Storyboard) | `Authentication` | **`Authentication`** |
| `navigation.lbl.enterpasswordresetcodetext` | `"Enter the code you received via email..."` | `Navigation` (Storyboard) | `Authentication` | **`Authentication`** |
| `navigation.alert_msg.exitapp` | `"Are you sure you want to logout of EthOS?"` | `Navigation` | `Profile` / `Core` | **`Profile`** |

---

## 3. Recommended Workflow for Team Sign-off

1. **Phase 2.1 (Immediate)**: Filter out the 6 confirmed technical/corrupt strings listed in Section 2.1.
2. **Phase 2.2**: Align module classifications for the 18 asymmetric items to their true functional domain (e.g., move Login/Reset elements from `Navigation` to `Authentication`).
3. **Phase 2.3**: Present the disambiguated catalog to the EthOS product engineering team for final confirmation before populating translation records.
