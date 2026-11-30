# EthOS Final Human Semantic Review & Approval Record

**Status:** Review Completed & Authoritatively Approved  
**Review Date:** 2026-11-06T22:00:00Z  
**Reviewer:** Human Localization Reviewer  
**Total Review Items Processed:** 32 (100% Resolved)  
**Approved Master Catalog:** [`catalog/master-catalog.json`](../catalog/master-catalog.json)  

---

## Executive Decision Summary

All 32 candidate keys flagged during Phase 2.1 cross-platform reconciliation have undergone authoritative human review:
- **`APPROVE_SHARED`**: 29 keys (11 domain-aligned generic words, 18 module asymmetries, and 3 static instructional templates with runtime-injected arguments).
- **`SPLIT_KEYS`**: 3 keys split into domain-specific canonical keys:
  1. `chat.btn.next_step` $\rightarrow$ `chat.composer.send` (message sending) AND `chat.btn.next_step` (proceed to next step in survey/media).
  2. `mediacapture.lbl.done` $\rightarrow$ `mediacapture.btn.done` (media capture session) AND `common.action.done` (general action/form completion).
  3. `chat.lbl.next` $\rightarrow$ `survey.btn.next` (survey questionnaire navigation) AND `onboarding.btn.next` (onboarding card navigation).

---

## Detailed Item-by-Item Decisions

### Item 1: `navigation.btn.alreadyhavecodestr`

- **English Source Text:** **`"Already have a code? Click here"`**
- **Final Decision:** **`APPROVE_SHARED`**
- **Approved Canonical Key:** `auth.login.btn_have_code`
- **Assigned Module:** `Navigation`
- **Translatable String:** `Yes`
- **Runtime Argument Injection:** `No`
- **Reviewer Rationale:** Human reviewer approved: Reclassified by functional domain from Navigation to Authentication.

#### Platform Source References (1 iOS, 2 Android):
- **iOS:** `EthOS/StoryBoard/en.lproj/Main.strings:63` (Key: `IHC-9q-uIl.normalTitle`, Usage: `button_title`)
- **Android:** `app/src/main/res/values/strings.xml:171` (Key: `AlreadyHaveCodeStr`, Usage: `resource_entry`)
- **Android:** `app/src/main/res/layout/custom_forgot_pwd.xml:145` (Key: `AlreadyHaveCodeStr`, Usage: `label_text`)

---

### Item 2: `chat.lbl.audio`

- **English Source Text:** **`"Audio"`**
- **Final Decision:** **`APPROVE_SHARED`**
- **Approved Canonical Key:** `chat.media_type.audio`
- **Assigned Module:** `Chat`
- **Translatable String:** `Yes`
- **Runtime Argument Injection:** `No`
- **Reviewer Rationale:** Human reviewer approved: Generic media type Audio represents chat/media attachment category.

#### Platform Source References (7 iOS, 4 Android):
- **iOS:** `en.lproj/Localizable.strings:50` (Key: `Audio`, Usage: `resource_entry`)
- **iOS:** `EthOS/Files/Localized String File/ILocalizable_EN.strings:34` (Key: `Audio`, Usage: `resource_entry`)
- **iOS:** `EthOS/Utilities/JSQMessage/JSQMessagesViewController/Views/Base.lproj/JSQMessagesCollectionViewCellIncoming.xib:60` (Key: `None`, Usage: `label_text`)
- *(+ 4 additional iOS references)*
- **Android:** `app/src/main/res/values/strings.xml:80` (Key: `Audio`, Usage: `resource_entry`)
- **Android:** `app/src/main/res/layout/entry_chat_bottom_sheet_layout.xml:129` (Key: `Audio`, Usage: `label_text`)
- **Android:** `app/src/main/res/layout/reply_layout.xml:36` (Key: `None`, Usage: `label_text`)
- *(+ 1 additional Android references)*

---

### Item 3: `profile.alert_act.camera`

- **English Source Text:** **`"Camera"`**
- **Final Decision:** **`APPROVE_SHARED`**
- **Approved Canonical Key:** `common.action.camera`
- **Assigned Module:** `Profile`
- **Translatable String:** `Yes`
- **Runtime Argument Injection:** `No`
- **Reviewer Rationale:** Human reviewer approved: Camera represents shared device camera picker action.

#### Platform Source References (4 iOS, 3 Android):
- **iOS:** `en.lproj/Localizable.strings:62` (Key: `Camera`, Usage: `resource_entry`)
- **iOS:** `EthOS/Files/Localized String File/ILocalizable_EN.strings:258` (Key: `Camera`, Usage: `resource_entry`)
- **iOS:** `EthOS/ViewController/ProfileViewController.swift:273` (Key: `Camera`, Usage: `alert_action`)
- *(+ 1 additional iOS references)*
- **Android:** `app/src/main/res/values/strings.xml:95` (Key: `camera`, Usage: `resource_entry`)
- **Android:** `app/src/main/res/layout/profile_image_sheet_layout.xml:70` (Key: `camera`, Usage: `label_text`)
- **Android:** `app/src/main/java/com/pcg/profile/ProfileActvity.java:187` (Key: `camera`, Usage: `ui_text`)

---

### Item 4: `chat.btn.cancel`

- **English Source Text:** **`"Cancel"`**
- **Final Decision:** **`APPROVE_SHARED`**
- **Approved Canonical Key:** `common.btn.cancel`
- **Assigned Module:** `Chat`
- **Translatable String:** `Yes`
- **Runtime Argument Injection:** `No`
- **Reviewer Rationale:** Human reviewer approved: Universal cancel button action across alerts and dialogs.

#### Platform Source References (12 iOS, 5 Android):
- **iOS:** `en.lproj/Localizable.strings:71` (Key: `Cancel`, Usage: `resource_entry`)
- **iOS:** `EthOS/Files/Localized String File/ILocalizable_EN.strings:40` (Key: `Cancel`, Usage: `resource_entry`)
- **iOS:** `EthOS/StoryBoard/en.lproj/Main.strings:96` (Key: `PK2-ft-IRz.normalTitle`, Usage: `button_title`)
- *(+ 9 additional iOS references)*
- **Android:** `app/src/main/res/values/strings.xml:43` (Key: `Cancel`, Usage: `resource_entry`)
- **Android:** `app/src/main/res/layout/activity_camera.xml:28` (Key: `Cancel`, Usage: `button_title`)
- **Android:** `app/src/main/res/layout/entry_chat_bottom_sheet_layout.xml:334` (Key: `Cancel`, Usage: `label_text`)
- *(+ 2 additional Android references)*

---

### Item 5: `projectmanagement.btn.details`

- **English Source Text:** **`"Details"`**
- **Final Decision:** **`APPROVE_SHARED`**
- **Approved Canonical Key:** `project.nav.title_details`
- **Assigned Module:** `ProjectManagement`
- **Translatable String:** `Yes`
- **Runtime Argument Injection:** `No`
- **Reviewer Rationale:** Human reviewer approved: Project details navigation title.

#### Platform Source References (5 iOS, 8 Android):
- **iOS:** `en.lproj/Localizable.strings:104` (Key: `Details`, Usage: `resource_entry`)
- **iOS:** `EthOS/Files/Localized String File/ILocalizable_EN.strings:6` (Key: `Details`, Usage: `resource_entry`)
- **iOS:** `EthOS/StoryBoard/en.lproj/Main.strings:27` (Key: `5JR-b2-LpM.title`, Usage: `button_title`)
- *(+ 2 additional iOS references)*
- **Android:** `app/src/main/res/values/strings.xml:145` (Key: `details`, Usage: `resource_entry`)
- **Android:** `app/src/main/java/com/pcg/project/ProjectActivity.java:97` (Key: `details`, Usage: `ui_text`)
- **Android:** `app/src/main/java/com/pcg/project/ProjectActivity.java:164` (Key: `details`, Usage: `ui_text`)
- *(+ 5 additional Android references)*

---

### Item 6: `mediacapture.lbl.done`

- **English Source Text:** **`"Done"`**
- **Final Decision:** **`SPLIT_KEYS`**
- **Approved Canonical Key:** `mediacapture.btn.done`
- **Assigned Module:** `MediaCapture`
- **Translatable String:** `Yes`
- **Runtime Argument Injection:** `No`
- **Reviewer Rationale:** Human reviewer approved: Split between media capture completion (mediacapture.btn.done) and generic action completion (common.action.done).

#### Platform Source References (4 iOS, 4 Android):
- **iOS:** `en.lproj/Localizable.strings:110` (Key: `Done`, Usage: `resource_entry`)
- **iOS:** `EthOS/Helper/Image Picker Library/Paparazzo/Core/PaparazzoFacade.swift:24` (Key: `Done`, Usage: `ui_text`)
- **iOS:** `EthOS/Helper/MultilineTextField.swift:29` (Key: `Done`, Usage: `ui_text`)
- *(+ 1 additional iOS references)*
- **Android:** `app/src/main/res/values/strings.xml:42` (Key: `Done`, Usage: `resource_entry`)
- **Android:** `app/src/main/res/layout/after_media.xml:14` (Key: `Done`, Usage: `button_title`)
- **Android:** `app/src/main/res/layout/custom_camera.xml:34` (Key: `Done`, Usage: `button_title`)
- *(+ 1 additional Android references)*

---

### Item 7: `navigation.hint.email`

- **English Source Text:** **`"Email"`**
- **Final Decision:** **`APPROVE_SHARED`**
- **Approved Canonical Key:** `auth.field.hint_email`
- **Assigned Module:** `Navigation`
- **Translatable String:** `Yes`
- **Runtime Argument Injection:** `No`
- **Reviewer Rationale:** Human reviewer approved: Reclassified by functional domain from Navigation to Authentication.

#### Platform Source References (3 iOS, 4 Android):
- **iOS:** `EthOS/StoryBoard/en.lproj/Main.strings:99` (Key: `PtS-IA-KZr.placeholder`, Usage: `field_placeholder`)
- **iOS:** `EthOS/StoryBoard/en.lproj/Main.strings:207` (Key: `gV7-7T-VNC.placeholder`, Usage: `field_placeholder`)
- **iOS:** `EthOS/StoryBoard/en.lproj/Main.strings:225` (Key: `n1G-Xg-wSB.placeholder`, Usage: `field_placeholder`)
- **Android:** `app/src/main/res/values/strings.xml:8` (Key: `login_prompt_email`, Usage: `resource_entry`)
- **Android:** `app/src/main/res/values/strings.xml:52` (Key: `Email`, Usage: `resource_entry`)
- **Android:** `app/src/main/res/layout/custom_forgot_pwd.xml:106` (Key: `Email`, Usage: `field_placeholder`)
- *(+ 1 additional Android references)*

---

### Item 8: `navigation.hint.email_address`

- **English Source Text:** **`"Email Address"`**
- **Final Decision:** **`APPROVE_SHARED`**
- **Approved Canonical Key:** `auth.field.hint_email_address`
- **Assigned Module:** `Navigation`
- **Translatable String:** `Yes`
- **Runtime Argument Injection:** `No`
- **Reviewer Rationale:** Human reviewer approved: Reclassified by functional domain from Navigation to Authentication.

#### Platform Source References (1 iOS, 2 Android):
- **iOS:** `EthOS/StoryBoard/en.lproj/Main.strings:93` (Key: `O12-Q4-zAm.placeholder`, Usage: `field_placeholder`)
- **Android:** `app/src/main/res/values/strings.xml:364` (Key: `email_address`, Usage: `resource_entry`)
- **Android:** `app/src/main/res/layout/join_studies_layout.xml:118` (Key: `email_address`, Usage: `field_placeholder`)

---

### Item 9: `chat.alert_act.email_link`

- **English Source Text:** **`"Email Link"`**
- **Final Decision:** **`APPROVE_SHARED`**
- **Approved Canonical Key:** `chat.menu.action_email_link`
- **Assigned Module:** `Chat`
- **Translatable String:** `Yes`
- **Runtime Argument Injection:** `No`
- **Reviewer Rationale:** Human reviewer approved: Retained in Chat functional domain.

#### Platform Source References (2 iOS, 2 Android):
- **iOS:** `EthOS/ViewController/Chat Screens/Chat/ChatViewController.swift:712` (Key: `Email Link`, Usage: `alert_action`)
- **iOS:** `EthOS/ViewController/Chat Screens/Chat/ChatViewController.swift:739` (Key: `Email Link`, Usage: `alert_action`)
- **Android:** `app/src/main/java/com/pcg/ethos/utils/Util.java:362` (Key: `None`, Usage: `button_title`)
- **Android:** `app/src/main/java/com/pcg/ethos/utils/Util.java:388` (Key: `None`, Usage: `button_title`)

---

### Item 10: `navigation.lbl.enterpasswordresetcodetext`

- **English Source Text:** **`"Enter the code you received via email above to change your password. You can request a new code to your email after 1 minute."`**
- **Final Decision:** **`APPROVE_SHARED`**
- **Approved Canonical Key:** `auth.reset_password.lbl_instructions`
- **Assigned Module:** `Navigation`
- **Translatable String:** `Yes`
- **Runtime Argument Injection:** `No`
- **Reviewer Rationale:** Human reviewer approved: Reclassified by functional domain from Navigation to Authentication.

#### Platform Source References (1 iOS, 2 Android):
- **iOS:** `EthOS/StoryBoard/en.lproj/Main.strings:48` (Key: `D3e-2X-HyM.text`, Usage: `label_text`)
- **Android:** `app/src/main/res/values/strings.xml:173` (Key: `EnterPasswordResetCodeText`, Usage: `resource_entry`)
- **Android:** `app/src/main/res/layout/verify_code_pwd_reset.xml:111` (Key: `EnterPasswordResetCodeText`, Usage: `label_text`)

---

### Item 11: `authentication.error.errorstr`

- **English Source Text:** **`"Error"`**
- **Final Decision:** **`APPROVE_SHARED`**
- **Approved Canonical Key:** `common.alert.error`
- **Assigned Module:** `Authentication`
- **Translatable String:** `Yes`
- **Runtime Argument Injection:** `No`
- **Reviewer Rationale:** Human reviewer approved: All 37 iOS occurrences and corresponding Android occurrences share identical context and meaning as universal error alert title.

#### Platform Source References (37 iOS, 3 Android):
- **iOS:** `en.lproj/Localizable.strings:149` (Key: `Error`, Usage: `resource_entry`)
- **iOS:** `EthOS/Files/Localized String File/ILocalizable_EN.strings:49` (Key: `Error`, Usage: `resource_entry`)
- **iOS:** `EthOS/Helper/PermissionHelper.swift:73` (Key: `Error`, Usage: `error_message`)
- *(+ 34 additional iOS references)*
- **Android:** `app/src/main/res/values/strings.xml:277` (Key: `errorStr`, Usage: `resource_entry`)
- **Android:** `app/src/main/java/com/pcg/ethos/activities/ResetPasswordActivity.kt:58` (Key: `errorStr`, Usage: `error_message`)
- **Android:** `app/src/main/java/com/pcg/ethos/activities/ResetPasswordActivity.kt:62` (Key: `errorStr`, Usage: `error_message`)

---

### Item 12: `navigation.hint.full_name`

- **English Source Text:** **`"Full Name"`**
- **Final Decision:** **`APPROVE_SHARED`**
- **Approved Canonical Key:** `auth.field.hint_full_name`
- **Assigned Module:** `Navigation`
- **Translatable String:** `Yes`
- **Runtime Argument Injection:** `No`
- **Reviewer Rationale:** Human reviewer approved: Reclassified by functional domain from Navigation to Authentication.

#### Platform Source References (1 iOS, 2 Android):
- **iOS:** `EthOS/StoryBoard/en.lproj/Main.strings:117` (Key: `S8B-iT-GkP.placeholder`, Usage: `field_placeholder`)
- **Android:** `app/src/main/res/values/strings.xml:363` (Key: `full_name`, Usage: `resource_entry`)
- **Android:** `app/src/main/res/layout/join_studies_layout.xml:97` (Key: `full_name`, Usage: `field_placeholder`)

---

### Item 13: `navigation.lbl.happy`

- **English Source Text:** **`"Happy"`**
- **Final Decision:** **`APPROVE_SHARED`**
- **Approved Canonical Key:** `survey.scale.happy`
- **Assigned Module:** `Navigation`
- **Translatable String:** `Yes`
- **Runtime Argument Injection:** `No`
- **Reviewer Rationale:** Human reviewer approved: Reclassified by functional domain from Navigation to Survey.

#### Platform Source References (1 iOS, 1 Android):
- **iOS:** `EthOS/StoryBoard/en.lproj/Main.strings:261` (Key: `xPA-6J-mUi.text`, Usage: `label_text`)
- **Android:** `app/src/main/res/layout/surveyslider.xml:204` (Key: `None`, Usage: `label_text`)

---

### Item 14: `tasks.lbl.instructions`

- **English Source Text:** **`"Instructions:"`**
- **Final Decision:** **`APPROVE_SHARED`**
- **Approved Canonical Key:** `tasks.detail.lbl_instructions`
- **Assigned Module:** `Tasks`
- **Translatable String:** `Yes`
- **Runtime Argument Injection:** `No`
- **Reviewer Rationale:** Human reviewer approved: Retained in Tasks functional domain.

#### Platform Source References (1 iOS, 1 Android):
- **iOS:** `EthOS/ViewController/Task Description Overlay/en.lproj/TaskDescriptionOverlayView.strings:9` (Key: `ELw-id-6Ez.text`, Usage: `label_text`)
- **Android:** `app/src/main/res/layout/workspace_entries_chat_layout.xml:205` (Key: `None`, Usage: `label_text`)

---

### Item 15: `chat.lbl.next`

- **English Source Text:** **`"Next"`**
- **Final Decision:** **`SPLIT_KEYS`**
- **Approved Canonical Key:** `survey.btn.next`
- **Assigned Module:** `Chat`
- **Translatable String:** `Yes`
- **Runtime Argument Injection:** `No`
- **Reviewer Rationale:** Human reviewer approved: Split between survey navigation (survey.btn.next) and onboarding navigation (onboarding.btn.next).

#### Platform Source References (1 iOS, 3 Android):
- **iOS:** `EthOS/ViewController/Chat Screens/Chat/ChatViewModel.swift:72` (Key: `Next`, Usage: `ui_text`)
- **Android:** `app/src/main/res/layout/activity_multi_survey.xml:132` (Key: `None`, Usage: `label_text`)
- **Android:** `app/src/main/res/layout/chat_view.xml:87` (Key: `None`, Usage: `label_text`)
- **Android:** `app/src/main/java/com/pcg/ethos/EntryChatActivity.java:481` (Key: `None`, Usage: `button_title`)

---

### Item 16: `navigation.lbl.noprojectsavailable`

- **English Source Text:** **`"No projects available"`**
- **Final Decision:** **`APPROVE_SHARED`**
- **Approved Canonical Key:** `project.empty_state.no_projects`
- **Assigned Module:** `Navigation`
- **Translatable String:** `Yes`
- **Runtime Argument Injection:** `No`
- **Reviewer Rationale:** Human reviewer approved: Reclassified by functional domain from Navigation to Projects.

#### Platform Source References (1 iOS, 2 Android):
- **iOS:** `EthOS/StoryBoard/en.lproj/Main.strings:195` (Key: `fOk-uK-F0j.text`, Usage: `label_text`)
- **Android:** `app/src/main/res/values/strings.xml:296` (Key: `noProjectsAvailable`, Usage: `resource_entry`)
- **Android:** `app/src/main/res/layout/projects_fragment.xml:31` (Key: `noProjectsAvailable`, Usage: `label_text`)

---

### Item 17: `tasks.lbl.participant`

- **English Source Text:** **`"Participant:"`**
- **Final Decision:** **`APPROVE_SHARED`**
- **Approved Canonical Key:** `tasks.detail.lbl_participant`
- **Assigned Module:** `Tasks`
- **Translatable String:** `Yes`
- **Runtime Argument Injection:** `No`
- **Reviewer Rationale:** Human reviewer approved: Retained in Tasks functional domain.

#### Platform Source References (1 iOS, 1 Android):
- **iOS:** `EthOS/ViewController/Task Description Overlay/en.lproj/TaskDescriptionOverlayView.strings:3` (Key: `59p-6N-7mp.text`, Usage: `label_text`)
- **Android:** `app/src/main/res/layout/workspace_entries_chat_layout.xml:122` (Key: `None`, Usage: `label_text`)

---

### Item 18: `mediacapture.lbl.photo`

- **English Source Text:** **`"Photo"`**
- **Final Decision:** **`APPROVE_SHARED`**
- **Approved Canonical Key:** `chat.media_type.photo`
- **Assigned Module:** `MediaCapture`
- **Translatable String:** `Yes`
- **Runtime Argument Injection:** `No`
- **Reviewer Rationale:** Human reviewer approved: Generic media type Photo represents attachment mode.

#### Platform Source References (3 iOS, 2 Android):
- **iOS:** `en.lproj/Localizable.strings:275` (Key: `Photo`, Usage: `resource_entry`)
- **iOS:** `EthOS/Helper/Image Picker Library/Paparazzo/Core/VIPER/MediaPicker/Presenter/MediaPickerPresenter.swift:141` (Key: `Photo`, Usage: `ui_text`)
- **iOS:** `EthOS/Helper/Image Picker Library/Paparazzo/Core/VIPER/MediaPicker/Presenter/MediaPickerPresenter.swift:380` (Key: `Photo`, Usage: `ui_text`)
- **Android:** `app/src/main/res/values/strings.xml:72` (Key: `Photo`, Usage: `resource_entry`)
- **Android:** `app/src/main/java/com/pcg/ethos/NewPhotoActivity.java:47` (Key: `Photo`, Usage: `ui_text`)

---

### Item 19: `chat.btn.next_step`

- **English Source Text:** **`"Send"`**
- **Final Decision:** **`SPLIT_KEYS`**
- **Approved Canonical Key:** `chat.btn.next_step`
- **Assigned Module:** `Chat`
- **Translatable String:** `Yes`
- **Runtime Argument Injection:** `No`
- **Reviewer Rationale:** Human reviewer approved: Distinguish chat message Send (chat.composer.send) from survey/media proceed action (chat.btn.next_step).

#### Platform Source References (6 iOS, 9 Android):
- **iOS:** `en.lproj/Localizable.strings:497` (Key: `Send`, Usage: `resource_entry`)
- **iOS:** `EthOS/Files/Localized String File/ILocalizable_EN.strings:13` (Key: `Send`, Usage: `resource_entry`)
- **iOS:** `EthOS/StoryBoard/en.lproj/Main.strings:264` (Key: `yWN-oh-A3I.normalTitle`, Usage: `button_title`)
- *(+ 3 additional iOS references)*
- **Android:** `app/src/main/res/values/strings.xml:3` (Key: `send`, Usage: `resource_entry`)
- **Android:** `app/src/main/res/values/strings.xml:84` (Key: `next_step`, Usage: `resource_entry`)
- **Android:** `app/src/main/res/layout/activity_entry_chat.xml:340` (Key: `send`, Usage: `label_text`)
- *(+ 6 additional Android references)*

---

### Item 20: `navigation.btn.sendinstructionsstr`

- **English Source Text:** **`"Send Instructions"`**
- **Final Decision:** **`APPROVE_SHARED`**
- **Approved Canonical Key:** `auth.reset_password.btn_send_instructions`
- **Assigned Module:** `Navigation`
- **Translatable String:** `Yes`
- **Runtime Argument Injection:** `No`
- **Reviewer Rationale:** Human reviewer approved: Reclassified by functional domain from Navigation to Authentication.

#### Platform Source References (1 iOS, 2 Android):
- **iOS:** `EthOS/StoryBoard/en.lproj/Main.strings:183` (Key: `eE8-4R-NQJ.normalTitle`, Usage: `button_title`)
- **Android:** `app/src/main/res/values/strings.xml:169` (Key: `SendInstructionsStr`, Usage: `resource_entry`)
- **Android:** `app/src/main/res/layout/custom_forgot_pwd.xml:132` (Key: `SendInstructionsStr`, Usage: `button_title`)

---

### Item 21: `navigation.btn.action_sign_in`

- **English Source Text:** **`"Sign In"`**
- **Final Decision:** **`APPROVE_SHARED`**
- **Approved Canonical Key:** `auth.login.btn_sign_in`
- **Assigned Module:** `Navigation`
- **Translatable String:** `Yes`
- **Runtime Argument Injection:** `No`
- **Reviewer Rationale:** Human reviewer approved: Reclassified by functional domain from Navigation to Authentication.

#### Platform Source References (1 iOS, 2 Android):
- **iOS:** `EthOS/StoryBoard/en.lproj/Main.strings:234` (Key: `pyr-ZL-1A3.normalTitle`, Usage: `button_title`)
- **Android:** `app/src/main/res/values/strings.xml:297` (Key: `action_sign_in`, Usage: `resource_entry`)
- **Android:** `app/src/main/res/layout/login.xml:98` (Key: `action_sign_in`, Usage: `button_title`)

---

### Item 22: `mediacapture.btn.submit`

- **English Source Text:** **`"Submit"`**
- **Final Decision:** **`APPROVE_SHARED`**
- **Approved Canonical Key:** `common.btn.submit`
- **Assigned Module:** `MediaCapture`
- **Translatable String:** `Yes`
- **Runtime Argument Injection:** `No`
- **Reviewer Rationale:** Human reviewer approved: Reviewed usages represent the same submission action across tasks and forms.

#### Platform Source References (10 iOS, 10 Android):
- **iOS:** `EthOS/Files/Localized String File/ILocalizable_EN.strings:199` (Key: `Submit`, Usage: `resource_entry`)
- **iOS:** `EthOS/StoryBoard/en.lproj/Main.strings:72` (Key: `Lwl-P9-dQF.normalTitle`, Usage: `button_title`)
- **iOS:** `EthOS/StoryBoard/en.lproj/Main.strings:87` (Key: `Na2-1Q-BmX.normalTitle`, Usage: `button_title`)
- *(+ 7 additional iOS references)*
- **Android:** `app/src/main/res/values/strings.xml:87` (Key: `submit`, Usage: `resource_entry`)
- **Android:** `app/src/main/res/layout/activity_audio_recorder.xml:144` (Key: `submit`, Usage: `label_text`)
- **Android:** `app/src/main/res/layout/activity_matrix_survey.xml:89` (Key: `submit`, Usage: `button_title`)
- *(+ 7 additional Android references)*

---

### Item 23: `tasks.lbl.submitted`

- **English Source Text:** **`"Submitted:"`**
- **Final Decision:** **`APPROVE_SHARED`**
- **Approved Canonical Key:** `tasks.detail.lbl_submitted`
- **Assigned Module:** `Tasks`
- **Translatable String:** `Yes`
- **Runtime Argument Injection:** `No`
- **Reviewer Rationale:** Human reviewer approved: Retained in Tasks functional domain.

#### Platform Source References (1 iOS, 1 Android):
- **iOS:** `EthOS/ViewController/Task Description Overlay/en.lproj/TaskDescriptionOverlayView.strings:15` (Key: `sCb-PE-Zfr.text`, Usage: `label_text`)
- **Android:** `app/src/main/res/layout/workspace_entries_chat_layout.xml:150` (Key: `None`, Usage: `label_text`)

---

### Item 24: `tasks.lbl.task_title`

- **English Source Text:** **`"Task Title:"`**
- **Final Decision:** **`APPROVE_SHARED`**
- **Approved Canonical Key:** `tasks.detail.lbl_task_title`
- **Assigned Module:** `Tasks`
- **Translatable String:** `Yes`
- **Runtime Argument Injection:** `No`
- **Reviewer Rationale:** Human reviewer approved: Retained in Tasks functional domain.

#### Platform Source References (1 iOS, 1 Android):
- **iOS:** `EthOS/ViewController/Task Description Overlay/en.lproj/TaskDescriptionOverlayView.strings:12` (Key: `oOh-iO-cdf.text`, Usage: `label_text`)
- **Android:** `app/src/main/res/layout/workspace_entries_chat_layout.xml:178` (Key: `None`, Usage: `screen_title`)

---

### Item 25: `projectmanagement.lbl.tech_support`

- **English Source Text:** **`"Tech Support"`**
- **Final Decision:** **`APPROVE_SHARED`**
- **Approved Canonical Key:** `support.menu.tech_support`
- **Assigned Module:** `ProjectManagement`
- **Translatable String:** `Yes`
- **Runtime Argument Injection:** `No`
- **Reviewer Rationale:** Human reviewer approved: Reclassified by functional domain from ProjectManagement to Support.

#### Platform Source References (2 iOS, 2 Android):
- **iOS:** `en.lproj/Localizable.strings:368` (Key: `Tech Support`, Usage: `resource_entry`)
- **iOS:** `EthOS/Files/Localized String File/ILocalizable_EN.strings:210` (Key: `Tech Support`, Usage: `resource_entry`)
- **Android:** `app/src/main/res/layout/custom_description_projects.xml:126` (Key: `None`, Usage: `label_text`)
- **Android:** `app/src/main/res/menu/activity_home_drawer.xml:22` (Key: `None`, Usage: `menu_item`)

---

### Item 26: `mediacapture.acc.stoprecordingcontentdesc`

- **English Source Text:** **`"To stop your audio recording use this button"`**
- **Final Decision:** **`APPROVE_SHARED`**
- **Approved Canonical Key:** `mediacapture.acc.stop_recording`
- **Assigned Module:** `MediaCapture`
- **Translatable String:** `Yes`
- **Runtime Argument Injection:** `No`
- **Reviewer Rationale:** Human reviewer approved: Retained in MediaCapture functional domain.

#### Platform Source References (2 iOS, 1 Android):
- **iOS:** `EthOS/ViewController/AudioViewController.swift:485` (Key: `None`, Usage: `accessibility_label`)
- **iOS:** `EthOS/ViewController/AudioViewController.swift:486` (Key: `None`, Usage: `accessibility_label`)
- **Android:** `app/src/main/res/values/strings.xml:348` (Key: `stopRecordingContentDesc`, Usage: `resource_entry`)

---

### Item 27: `chat.acc.addentrycontentdesc`

- **English Source Text:** **`"Use this button to add another entry"`**
- **Final Decision:** **`APPROVE_SHARED`**
- **Approved Canonical Key:** `chat.acc.add_entry`
- **Assigned Module:** `Chat`
- **Translatable String:** `Yes`
- **Runtime Argument Injection:** `No`
- **Reviewer Rationale:** Human reviewer approved: Retained in Chat functional domain.

#### Platform Source References (2 iOS, 2 Android):
- **iOS:** `EthOS/Utilities/JSQMessage/JSQMessagesViewController/Factories/JSQMessagesToolbarButtonFactory.m:64` (Key: `None`, Usage: `accessibility_label`)
- **iOS:** `EthOS/Utilities/JSQMessage/JSQMessagesViewController/Views/JSQMessagesMediaPlaceholderView.m:48` (Key: `None`, Usage: `accessibility_label`)
- **Android:** `app/src/main/res/values/strings.xml:334` (Key: `addEntryContentDesc`, Usage: `resource_entry`)
- **Android:** `app/src/main/res/layout/option_button.xml:5` (Key: `addEntryContentDesc`, Usage: `accessibility_label`)

---

### Item 28: `chat.alert_act.video`

- **English Source Text:** **`"Video"`**
- **Final Decision:** **`APPROVE_SHARED`**
- **Approved Canonical Key:** `chat.media_type.video`
- **Assigned Module:** `Chat`
- **Translatable String:** `Yes`
- **Runtime Argument Injection:** `No`
- **Reviewer Rationale:** Human reviewer approved: Generic media type Video represents attachment mode.

#### Platform Source References (7 iOS, 9 Android):
- **iOS:** `en.lproj/Localizable.strings:419` (Key: `Video`, Usage: `resource_entry`)
- **iOS:** `EthOS/Files/Localized String File/ILocalizable_EN.strings:28` (Key: `Video`, Usage: `resource_entry`)
- **iOS:** `EthOS/ViewController/Chat Screens/Chat/ChatViewController.swift:781` (Key: `Video`, Usage: `alert_action`)
- *(+ 4 additional iOS references)*
- **Android:** `app/src/main/res/values/strings.xml:31` (Key: `title_activity_video_player`, Usage: `resource_entry`)
- **Android:** `app/src/main/res/values/strings.xml:79` (Key: `Video`, Usage: `resource_entry`)
- **Android:** `app/src/main/res/values/strings.xml:213` (Key: `strVideo`, Usage: `resource_entry`)
- *(+ 6 additional Android references)*

---

### Item 29: `navigation.lbl.viewentries`

- **English Source Text:** **`"View Entries"`**
- **Final Decision:** **`APPROVE_SHARED`**
- **Approved Canonical Key:** `workspace.action.view_entries`
- **Assigned Module:** `Navigation`
- **Translatable String:** `Yes`
- **Runtime Argument Injection:** `No`
- **Reviewer Rationale:** Human reviewer approved: Reclassified by functional domain from Navigation to Workspace.

#### Platform Source References (1 iOS, 5 Android):
- **iOS:** `EthOS/StoryBoard/en.lproj/Main.strings:246` (Key: `sWo-ex-Lpe.text`, Usage: `label_text`)
- **Android:** `app/src/main/res/values/strings.xml:55` (Key: `ViewEntries`, Usage: `resource_entry`)
- **Android:** `app/src/main/res/values/strings.xml:110` (Key: `viewEntries`, Usage: `resource_entry`)
- **Android:** `app/src/main/res/layout/dashboard.xml:73` (Key: `ViewEntries`, Usage: `label_text`)
- *(+ 2 additional Android references)*

---

### Item 30: `chat.lbl.info_heat_map`

- **English Source Text:** **`"You must complete this Heat Map task on a laptop or desktop computer. Please go to %1$s on your laptop or desktop computer and log in with the username and password you received via email at the start of this project (this email also includes a link to the desktop portion of the project). If you changed the default password, you will use the new one you created."`**
- **Final Decision:** **`APPROVE_SHARED`**
- **Approved Canonical Key:** `chat.task_guard.heat_map_desktop_notice`
- **Assigned Module:** `Chat`
- **Translatable String:** `Yes`
- **Runtime Argument Injection:** `Yes (Values supplied by app logic at runtime)`
- **Reviewer Rationale:** Human reviewer approved: Static English instructional template retained; runtime desktop_login_url value is injected by application logic, not translated.

#### Platform Source References (2 iOS, 3 Android):
- **iOS:** `EthOS/ViewController/Chat Screens/Chat/ChatViewModel.swift:485` (Key: `DesktopRecordingAlertMesssage`, Usage: `alert_message`)
- **iOS:** `EthOS/ViewController/Chat Screens/Chat/ChatViewModel.swift:485` (Key: `You must complete this Heat Map task on a laptop or desktop computer. Please go to \(Constants.EthOSAPI.kDesktopLoginUrl) on your laptop or desktop computer and log in with the username and password you received via email at the start of this project (this email also includes a link to the desktop portion of the project). If you changed the default password, you will use the new one you created.`, Usage: `ui_text`)
- **Android:** `app/src/main/res/values/strings.xml:383` (Key: `info_heat_map`, Usage: `resource_entry`)
- **Android:** `app/src/main/java/com/pcg/ethos/utils/Util.java:340` (Key: `info_heat_map`, Usage: `ui_text`)
- **Android:** `app/src/main/java/com/pcg/ethos/utils/Util.java:380` (Key: `info_heat_map`, Usage: `alert_message`)

---

### Item 31: `localizationresources.lbl.info_desktop_screen_recording`

- **English Source Text:** **`"You must complete this screen recording task on a laptop or desktop computer. Please go to %1$s on your laptop or desktop computer and log in with the username and password you received via email at the start of this project (this email also includes a link to the desktop portion of the project). If you changed the default password, you will use the new one you created."`**
- **Final Decision:** **`APPROVE_SHARED`**
- **Approved Canonical Key:** `chat.task_guard.screen_recording_desktop_notice`
- **Assigned Module:** `LocalizationResources`
- **Translatable String:** `Yes`
- **Runtime Argument Injection:** `Yes (Values supplied by app logic at runtime)`
- **Reviewer Rationale:** Human reviewer approved: Static English instructional template retained; runtime desktop_login_url value is injected by application logic, not translated.

#### Platform Source References (2 iOS, 3 Android):
- **iOS:** `EthOS/Files/Localized String File/ILocalizable_EN.strings:290` (Key: `DesktopRecordingAlertMesssage`, Usage: `resource_entry`)
- **iOS:** `EthOS/ViewController/Chat Screens/Chat/ChatViewModel.swift:472` (Key: `DesktopRecordingAlertMesssage`, Usage: `alert_message`)
- **Android:** `app/src/main/res/values/strings.xml:382` (Key: `info_desktop_screen_recording`, Usage: `resource_entry`)
- **Android:** `app/src/main/java/com/pcg/ethos/utils/Util.java:342` (Key: `info_desktop_screen_recording`, Usage: `ui_text`)
- **Android:** `app/src/main/java/com/pcg/ethos/utils/Util.java:354` (Key: `info_desktop_screen_recording`, Usage: `alert_message`)

---

### Item 32: `localizationresources.lbl.entry_completed`

- **English Source Text:** **`"%1$d of %2$d completed"`**
- **Final Decision:** **`APPROVE_SHARED`**
- **Approved Canonical Key:** `tasks.progress.entry_completed_template`
- **Assigned Module:** `LocalizationResources`
- **Translatable String:** `Yes`
- **Runtime Argument Injection:** `Yes (Values supplied by app logic at runtime)`
- **Reviewer Rationale:** Human reviewer approved: Static English template retained; runtime counts completed_count and total_count are supplied by application logic, not translated.

#### Platform Source References (2 iOS, 2 Android):
- **iOS:** `EthOS/Files/Localized String File/ILocalizable_EN.strings:296` (Key: `NumberOfCompletedTaskMessage`, Usage: `resource_entry`)
- **iOS:** `EthOS/ViewController/Task List View/Cell/TaskTableViewCell.swift:52` (Key: `NumberOfCompletedTaskMessage`, Usage: `ui_text`)
- **Android:** `app/src/main/res/values/strings.xml:384` (Key: `entry_completed`, Usage: `resource_entry`)
- **Android:** `app/src/main/java/com/pcg/ethos/adapters/NewTasksAdapter.java:218` (Key: `entry_completed`, Usage: `ui_text`)

---
