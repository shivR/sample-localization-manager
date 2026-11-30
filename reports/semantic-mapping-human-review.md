# EthOS Semantic Mapping Human Review Document

**Status:** Awaiting Human Decision  
**Total Review Items:** 32  
**Review Decision Options:** `PENDING`, `APPROVE_SHARED`, `SPLIT_KEYS`, `REJECT`  
**Reference Dataset:** [`catalog/proposed-semantic-key-mapping-v2.json`](../catalog/proposed-semantic-key-mapping-v2.json)  

---

## Instructions for Reviewers

1. **Evaluate Meaning Over Syntax**: Identical English text does not mean identical UI role. Verify whether the label performs the exact same function on iOS and Android.
2. **Disambiguate Generic Words**: For high-frequency single words (`Cancel`, `Done`, `Error`, `Audio`), determine whether a unified `common.*` key is sufficient or whether screen-specific keys (e.g. `mediacapture.btn.done` vs `common.btn.done`) are needed.
3. **Align Module Asymmetries**: Storyboards often group login/reset fields under generic navigation controllers. Approve re-aligning these to their true functional domain (`Authentication`).
4. **Record Decisions**: Mark your decision directly in this document or update [`catalog/human-review-decisions.json`](../catalog/human-review-decisions.json).

---

## Section A: Generic Short Words (11 Keys)

### Item 1: `chat.lbl.audio`

- **Category:** Generic Short Word
- **Base English Text:** **`"Audio"`**
- **Proposed Key:** `chat.lbl.audio`
- **Assigned Module:** `Chat`
- **Flagged Reasons:** `generic_word_multiple_occurrences, generic_word_requires_ui_context_disambiguation`

#### iOS Source References (7 occurrences):
- [`en.lproj/Localizable.strings:50`] (Native Key: `Audio`, Usage: `resource_entry`)
- [`EthOS/Files/Localized String File/ILocalizable_EN.strings:34`] (Native Key: `Audio`, Usage: `resource_entry`)
- [`EthOS/Utilities/JSQMessage/JSQMessagesViewController/Views/Base.lproj/JSQMessagesCollectionViewCellIncoming.xib:60`] (Native Key: `None`, Usage: `label_text`)
- [`EthOS/Utilities/JSQMessage/JSQMessagesViewController/Views/Base.lproj/JSQMessagesCollectionViewCellOutgoing.xib:60`] (Native Key: `None`, Usage: `label_text`)
- [`EthOS/ViewController/Chat Screens/Chat/ChatViewController.swift:631`] (Native Key: `Audio`, Usage: `alert_action`)
- *(+ 2 additional iOS references)*

#### Android Source References (4 occurrences):
- [`app/src/main/res/values/strings.xml:80`] (Native Key: `Audio`, Usage: `resource_entry`)
- [`app/src/main/res/layout/entry_chat_bottom_sheet_layout.xml:129`] (Native Key: `Audio`, Usage: `label_text`)
- [`app/src/main/res/layout/reply_layout.xml:36`] (Native Key: `None`, Usage: `label_text`)
- [`app/src/main/java/com/pcg/ethos/NewAudioActivity.java:85`] (Native Key: `Audio`, Usage: `ui_text`)

#### Context & Semantic Assessment:
- **Meaning Genuinely Shared:** Genuinely Shared. Noun identifier for media attachment type (Audio).
- **Recommended Decision:** `APPROVE_SHARED as `chat.media_type.audio`.`
- **Proposed Canonical Alternative:** `chat.media_type.audio`

#### Human Reviewer Decision:
- [x] `PENDING` *(Initial status)*
- [ ] `APPROVE_SHARED`
- [ ] `SPLIT_KEYS`
- [ ] `REJECT`

**Reviewer Notes:**
> *(Pending human review)*

---

### Item 2: `profile.alert_act.camera`

- **Category:** Generic Short Word
- **Base English Text:** **`"Camera"`**
- **Proposed Key:** `profile.alert_act.camera`
- **Assigned Module:** `Profile`
- **Flagged Reasons:** `generic_word_multiple_occurrences, generic_word_requires_ui_context_disambiguation`

#### iOS Source References (4 occurrences):
- [`en.lproj/Localizable.strings:62`] (Native Key: `Camera`, Usage: `resource_entry`)
- [`EthOS/Files/Localized String File/ILocalizable_EN.strings:258`] (Native Key: `Camera`, Usage: `resource_entry`)
- [`EthOS/ViewController/ProfileViewController.swift:273`] (Native Key: `Camera`, Usage: `alert_action`)
- [`EthOS/ViewController/Slide Menu/MenuViewController.swift:72`] (Native Key: `Camera`, Usage: `alert_action`)

#### Android Source References (3 occurrences):
- [`app/src/main/res/values/strings.xml:95`] (Native Key: `camera`, Usage: `resource_entry`)
- [`app/src/main/res/layout/profile_image_sheet_layout.xml:70`] (Native Key: `camera`, Usage: `label_text`)
- [`app/src/main/java/com/pcg/profile/ProfileActvity.java:187`] (Native Key: `camera`, Usage: `ui_text`)

#### Context & Semantic Assessment:
- **Meaning Genuinely Shared:** Genuinely Shared. Media picker action sheet item to launch device camera.
- **Recommended Decision:** `APPROVE_SHARED as `common.action.open_camera`.`
- **Proposed Canonical Alternative:** `common.action.open_camera`

#### Human Reviewer Decision:
- [x] `PENDING` *(Initial status)*
- [ ] `APPROVE_SHARED`
- [ ] `SPLIT_KEYS`
- [ ] `REJECT`

**Reviewer Notes:**
> *(Pending human review)*

---

### Item 3: `chat.btn.cancel`

- **Category:** Generic Short Word
- **Base English Text:** **`"Cancel"`**
- **Proposed Key:** `chat.btn.cancel`
- **Assigned Module:** `Chat`
- **Flagged Reasons:** `generic_word_multiple_occurrences, generic_word_requires_ui_context_disambiguation`

#### iOS Source References (12 occurrences):
- [`en.lproj/Localizable.strings:71`] (Native Key: `Cancel`, Usage: `resource_entry`)
- [`EthOS/Files/Localized String File/ILocalizable_EN.strings:40`] (Native Key: `Cancel`, Usage: `resource_entry`)
- [`EthOS/StoryBoard/en.lproj/Main.strings:96`] (Native Key: `PK2-ft-IRz.normalTitle`, Usage: `button_title`)
- [`EthOS/StoryBoard/en.lproj/Main.strings:249`] (Native Key: `tGP-n3-hmL.normalTitle`, Usage: `button_title`)
- [`EthOS/ViewController/AudioViewController.swift:81`] (Native Key: `Cancel`, Usage: `button_title`)
- *(+ 7 additional iOS references)*

#### Android Source References (5 occurrences):
- [`app/src/main/res/values/strings.xml:43`] (Native Key: `Cancel`, Usage: `resource_entry`)
- [`app/src/main/res/layout/activity_camera.xml:28`] (Native Key: `Cancel`, Usage: `button_title`)
- [`app/src/main/res/layout/entry_chat_bottom_sheet_layout.xml:334`] (Native Key: `Cancel`, Usage: `label_text`)
- [`app/src/main/res/layout/profile_image_sheet_layout.xml:136`] (Native Key: `Cancel`, Usage: `label_text`)
- [`app/src/main/java/com/pcg/profile/ProfileActvity.java:189`] (Native Key: `Cancel`, Usage: `ui_text`)

#### Context & Semantic Assessment:
- **Meaning Genuinely Shared:** Partially Shared. Used both as modal alert dismiss and action sheet cancel.
- **Recommended Decision:** `APPROVE_SHARED with recommendation to use `common.btn.cancel` for general alerts.`
- **Proposed Canonical Alternative:** `common.btn.cancel`

#### Human Reviewer Decision:
- [x] `PENDING` *(Initial status)*
- [ ] `APPROVE_SHARED`
- [ ] `SPLIT_KEYS`
- [ ] `REJECT`

**Reviewer Notes:**
> *(Pending human review)*

---

### Item 4: `projectmanagement.btn.details`

- **Category:** Generic Short Word
- **Base English Text:** **`"Details"`**
- **Proposed Key:** `projectmanagement.btn.details`
- **Assigned Module:** `ProjectManagement`
- **Flagged Reasons:** `generic_word_multiple_occurrences, generic_word_requires_ui_context_disambiguation`

#### iOS Source References (5 occurrences):
- [`en.lproj/Localizable.strings:104`] (Native Key: `Details`, Usage: `resource_entry`)
- [`EthOS/Files/Localized String File/ILocalizable_EN.strings:6`] (Native Key: `Details`, Usage: `resource_entry`)
- [`EthOS/StoryBoard/en.lproj/Main.strings:27`] (Native Key: `5JR-b2-LpM.title`, Usage: `button_title`)
- [`EthOS/ViewController/Project Detail/ProjectDetailViewController.swift:41`] (Native Key: `Details`, Usage: `screen_title`)
- [`EthOS/ViewController/Project Detail/ProjectDetailViewController.swift:43`] (Native Key: `Details`, Usage: `screen_title`)

#### Android Source References (8 occurrences):
- [`app/src/main/res/values/strings.xml:145`] (Native Key: `details`, Usage: `resource_entry`)
- [`app/src/main/java/com/pcg/project/ProjectActivity.java:97`] (Native Key: `details`, Usage: `ui_text`)
- [`app/src/main/java/com/pcg/project/ProjectActivity.java:164`] (Native Key: `details`, Usage: `ui_text`)
- [`app/src/main/java/com/pcg/project/ProjectActivity.java:316`] (Native Key: `details`, Usage: `ui_text`)
- [`app/src/main/java/com/pcg/project/ProjectActivity.java:363`] (Native Key: `details`, Usage: `ui_text`)
- *(+ 3 additional Android references)*

#### Context & Semantic Assessment:
- **Meaning Genuinely Shared:** Genuinely Shared. Project or study detail header across both apps.
- **Recommended Decision:** `APPROVE_SHARED as `project.nav.title_details`.`
- **Proposed Canonical Alternative:** `project.nav.title_details`

#### Human Reviewer Decision:
- [x] `PENDING` *(Initial status)*
- [ ] `APPROVE_SHARED`
- [ ] `SPLIT_KEYS`
- [ ] `REJECT`

**Reviewer Notes:**
> *(Pending human review)*

---

### Item 5: `mediacapture.lbl.done`

- **Category:** Generic Short Word
- **Base English Text:** **`"Done"`**
- **Proposed Key:** `mediacapture.lbl.done`
- **Assigned Module:** `MediaCapture`
- **Flagged Reasons:** `generic_word_multiple_occurrences, generic_word_requires_ui_context_disambiguation`

#### iOS Source References (4 occurrences):
- [`en.lproj/Localizable.strings:110`] (Native Key: `Done`, Usage: `resource_entry`)
- [`EthOS/Helper/Image Picker Library/Paparazzo/Core/PaparazzoFacade.swift:24`] (Native Key: `Done`, Usage: `ui_text`)
- [`EthOS/Helper/MultilineTextField.swift:29`] (Native Key: `Done`, Usage: `ui_text`)
- [`EthOS/Utilities/Utility.swift:341`] (Native Key: `Done`, Usage: `ui_text`)

#### Android Source References (4 occurrences):
- [`app/src/main/res/values/strings.xml:42`] (Native Key: `Done`, Usage: `resource_entry`)
- [`app/src/main/res/layout/after_media.xml:14`] (Native Key: `Done`, Usage: `button_title`)
- [`app/src/main/res/layout/custom_camera.xml:34`] (Native Key: `Done`, Usage: `button_title`)
- [`app/src/main/res/menu/navigation.xml:20`] (Native Key: `Done`, Usage: `menu_item`)

#### Context & Semantic Assessment:
- **Meaning Genuinely Shared:** Contextually Divergent. Used in MediaCapture for finishing capture, and in Task forms for keyboard/input dismissal.
- **Recommended Decision:** `SPLIT_KEYS into `mediacapture.btn.done` and `common.action.done`.`
- **Proposed Canonical Alternative:** `mediacapture.btn.done` and `common.action.done`

#### Human Reviewer Decision:
- [x] `PENDING` *(Initial status)*
- [ ] `APPROVE_SHARED`
- [ ] `SPLIT_KEYS`
- [ ] `REJECT`

**Reviewer Notes:**
> *(Pending human review)*

---

### Item 6: `authentication.error.errorstr`

- **Category:** Generic Short Word
- **Base English Text:** **`"Error"`**
- **Proposed Key:** `authentication.error.errorstr`
- **Assigned Module:** `Authentication`
- **Flagged Reasons:** `generic_word_requires_ui_context_disambiguation, multiple_screen_duplication`

#### iOS Source References (37 occurrences):
- [`en.lproj/Localizable.strings:149`] (Native Key: `Error`, Usage: `resource_entry`)
- [`EthOS/Files/Localized String File/ILocalizable_EN.strings:49`] (Native Key: `Error`, Usage: `resource_entry`)
- [`EthOS/Helper/PermissionHelper.swift:73`] (Native Key: `Error`, Usage: `error_message`)
- [`EthOS/Helper/Recording Helper/RecordingHelper.swift:96`] (Native Key: `Error`, Usage: `alert_title`)
- [`EthOS/Utilities/Constants/Constants.swift:676`] (Native Key: `Error`, Usage: `error_message`)
- *(+ 32 additional iOS references)*

#### Android Source References (3 occurrences):
- [`app/src/main/res/values/strings.xml:277`] (Native Key: `errorStr`, Usage: `resource_entry`)
- [`app/src/main/java/com/pcg/ethos/activities/ResetPasswordActivity.kt:58`] (Native Key: `errorStr`, Usage: `error_message`)
- [`app/src/main/java/com/pcg/ethos/activities/ResetPasswordActivity.kt:62`] (Native Key: `errorStr`, Usage: `error_message`)

#### Context & Semantic Assessment:
- **Meaning Genuinely Shared:** Genuinely Shared. Universal title for error dialogs and validation toasts.
- **Recommended Decision:** `APPROVE_SHARED as `common.alert_title.error`.`
- **Proposed Canonical Alternative:** `common.alert_title.error`

#### Human Reviewer Decision:
- [x] `PENDING` *(Initial status)*
- [ ] `APPROVE_SHARED`
- [ ] `SPLIT_KEYS`
- [ ] `REJECT`

**Reviewer Notes:**
> *(Pending human review)*

---

### Item 7: `chat.lbl.next`

- **Category:** Generic Short Word
- **Base English Text:** **`"Next"`**
- **Proposed Key:** `chat.lbl.next`
- **Assigned Module:** `Chat`
- **Flagged Reasons:** `generic_word_multiple_occurrences, generic_word_requires_ui_context_disambiguation`

#### iOS Source References (1 occurrences):
- [`EthOS/ViewController/Chat Screens/Chat/ChatViewModel.swift:72`] (Native Key: `Next`, Usage: `ui_text`)

#### Android Source References (3 occurrences):
- [`app/src/main/res/layout/activity_multi_survey.xml:132`] (Native Key: `None`, Usage: `label_text`)
- [`app/src/main/res/layout/chat_view.xml:87`] (Native Key: `None`, Usage: `label_text`)
- [`app/src/main/java/com/pcg/ethos/EntryChatActivity.java:481`] (Native Key: `None`, Usage: `button_title`)

#### Context & Semantic Assessment:
- **Meaning Genuinely Shared:** Contextually Divergent. Survey step navigation vs onboarding carousel.
- **Recommended Decision:** `SPLIT_KEYS into `survey.btn.next` and `onboarding.btn.next`.`
- **Proposed Canonical Alternative:** `survey.btn.next`

#### Human Reviewer Decision:
- [x] `PENDING` *(Initial status)*
- [ ] `APPROVE_SHARED`
- [ ] `SPLIT_KEYS`
- [ ] `REJECT`

**Reviewer Notes:**
> *(Pending human review)*

---

### Item 8: `mediacapture.lbl.photo`

- **Category:** Generic Short Word
- **Base English Text:** **`"Photo"`**
- **Proposed Key:** `mediacapture.lbl.photo`
- **Assigned Module:** `MediaCapture`
- **Flagged Reasons:** `generic_word_multiple_occurrences, generic_word_requires_ui_context_disambiguation`

#### iOS Source References (3 occurrences):
- [`en.lproj/Localizable.strings:275`] (Native Key: `Photo`, Usage: `resource_entry`)
- [`EthOS/Helper/Image Picker Library/Paparazzo/Core/VIPER/MediaPicker/Presenter/MediaPickerPresenter.swift:141`] (Native Key: `Photo`, Usage: `ui_text`)
- [`EthOS/Helper/Image Picker Library/Paparazzo/Core/VIPER/MediaPicker/Presenter/MediaPickerPresenter.swift:380`] (Native Key: `Photo`, Usage: `ui_text`)

#### Android Source References (2 occurrences):
- [`app/src/main/res/values/strings.xml:72`] (Native Key: `Photo`, Usage: `resource_entry`)
- [`app/src/main/java/com/pcg/ethos/NewPhotoActivity.java:47`] (Native Key: `Photo`, Usage: `ui_text`)

#### Context & Semantic Assessment:
- **Meaning Genuinely Shared:** Genuinely Shared. Noun identifier for media attachment type (Photo).
- **Recommended Decision:** `APPROVE_SHARED as `chat.media_type.photo`.`
- **Proposed Canonical Alternative:** `chat.media_type.photo`

#### Human Reviewer Decision:
- [x] `PENDING` *(Initial status)*
- [ ] `APPROVE_SHARED`
- [ ] `SPLIT_KEYS`
- [ ] `REJECT`

**Reviewer Notes:**
> *(Pending human review)*

---

### Item 9: `chat.btn.next_step`

- **Category:** Generic Short Word
- **Base English Text:** **`"Send"`**
- **Proposed Key:** `chat.btn.next_step`
- **Assigned Module:** `Chat`
- **Flagged Reasons:** `generic_word_multiple_occurrences, generic_word_requires_ui_context_disambiguation`

#### iOS Source References (6 occurrences):
- [`en.lproj/Localizable.strings:497`] (Native Key: `Send`, Usage: `resource_entry`)
- [`EthOS/Files/Localized String File/ILocalizable_EN.strings:13`] (Native Key: `Send`, Usage: `resource_entry`)
- [`EthOS/StoryBoard/en.lproj/Main.strings:264`] (Native Key: `yWN-oh-A3I.normalTitle`, Usage: `button_title`)
- [`EthOS/Utilities/JSQMessage/JSQMessagesViewController/Assets/JSQMessagesAssets.bundle/en.lproj/JSQMessages.strings:27`] (Native Key: `send`, Usage: `resource_entry`)
- [`EthOS/Utilities/Constants/Constants.swift:681`] (Native Key: `Send`, Usage: `ui_text`)
- *(+ 1 additional iOS references)*

#### Android Source References (9 occurrences):
- [`app/src/main/res/values/strings.xml:3`] (Native Key: `send`, Usage: `resource_entry`)
- [`app/src/main/res/values/strings.xml:84`] (Native Key: `next_step`, Usage: `resource_entry`)
- [`app/src/main/res/layout/activity_entry_chat.xml:340`] (Native Key: `send`, Usage: `label_text`)
- [`app/src/main/res/layout/after_media.xml:173`] (Native Key: `next_step`, Usage: `button_title`)
- [`app/src/main/res/layout/chat_view.xml:169`] (Native Key: `send`, Usage: `label_text`)
- *(+ 4 additional Android references)*

#### Context & Semantic Assessment:
- **Meaning Genuinely Shared:** Genuinely Shared. Primary action to transmit chat message.
- **Recommended Decision:** `APPROVE_SHARED as `chat.composer.btn_send` (Correcting Android audit key name).`
- **Proposed Canonical Alternative:** `chat.composer.btn_send`

#### Human Reviewer Decision:
- [x] `PENDING` *(Initial status)*
- [ ] `APPROVE_SHARED`
- [ ] `SPLIT_KEYS`
- [ ] `REJECT`

**Reviewer Notes:**
> *(Pending human review)*

---

### Item 10: `mediacapture.btn.submit`

- **Category:** Generic Short Word
- **Base English Text:** **`"Submit"`**
- **Proposed Key:** `mediacapture.btn.submit`
- **Assigned Module:** `MediaCapture`
- **Flagged Reasons:** `generic_word_multiple_occurrences, generic_word_requires_ui_context_disambiguation`

#### iOS Source References (10 occurrences):
- [`EthOS/Files/Localized String File/ILocalizable_EN.strings:199`] (Native Key: `Submit`, Usage: `resource_entry`)
- [`EthOS/StoryBoard/en.lproj/Main.strings:72`] (Native Key: `Lwl-P9-dQF.normalTitle`, Usage: `button_title`)
- [`EthOS/StoryBoard/en.lproj/Main.strings:87`] (Native Key: `Na2-1Q-BmX.normalTitle`, Usage: `button_title`)
- [`EthOS/StoryBoard/en.lproj/Main.strings:111`] (Native Key: `RKO-Vs-nc6.normalTitle`, Usage: `button_title`)
- [`EthOS/StoryBoard/en.lproj/Main.strings:168`] (Native Key: `cZ4-yh-62V.normalTitle`, Usage: `button_title`)
- *(+ 5 additional iOS references)*

#### Android Source References (10 occurrences):
- [`app/src/main/res/values/strings.xml:87`] (Native Key: `submit`, Usage: `resource_entry`)
- [`app/src/main/res/layout/activity_audio_recorder.xml:144`] (Native Key: `submit`, Usage: `label_text`)
- [`app/src/main/res/layout/activity_matrix_survey.xml:89`] (Native Key: `submit`, Usage: `button_title`)
- [`app/src/main/res/layout/change_contact_info_activity.xml:82`] (Native Key: `submit`, Usage: `button_title`)
- [`app/src/main/res/layout/change_password_activity.xml:111`] (Native Key: `submit`, Usage: `button_title`)
- *(+ 5 additional Android references)*

#### Context & Semantic Assessment:
- **Meaning Genuinely Shared:** Partially Shared. Used in Task entries and Survey questionnaires.
- **Recommended Decision:** `APPROVE_SHARED as `common.btn.submit` or split by domain.`
- **Proposed Canonical Alternative:** `common.btn.submit`

#### Human Reviewer Decision:
- [x] `PENDING` *(Initial status)*
- [ ] `APPROVE_SHARED`
- [ ] `SPLIT_KEYS`
- [ ] `REJECT`

**Reviewer Notes:**
> *(Pending human review)*

---

### Item 11: `chat.alert_act.video`

- **Category:** Generic Short Word
- **Base English Text:** **`"Video"`**
- **Proposed Key:** `chat.alert_act.video`
- **Assigned Module:** `Chat`
- **Flagged Reasons:** `generic_word_multiple_occurrences, generic_word_requires_ui_context_disambiguation`

#### iOS Source References (7 occurrences):
- [`en.lproj/Localizable.strings:419`] (Native Key: `Video`, Usage: `resource_entry`)
- [`EthOS/Files/Localized String File/ILocalizable_EN.strings:28`] (Native Key: `Video`, Usage: `resource_entry`)
- [`EthOS/ViewController/Chat Screens/Chat/ChatViewController.swift:781`] (Native Key: `Video`, Usage: `alert_action`)
- [`EthOS/ViewController/Chat Screens/Moderator Chat/ModeratorChatViewController.swift:412`] (Native Key: `Video`, Usage: `alert_action`)
- [`EthOS/ViewController/Group Chat/Chat/GroupChatViewController.swift:396`] (Native Key: `Video`, Usage: `alert_action`)
- *(+ 2 additional iOS references)*

#### Android Source References (9 occurrences):
- [`app/src/main/res/values/strings.xml:31`] (Native Key: `title_activity_video_player`, Usage: `resource_entry`)
- [`app/src/main/res/values/strings.xml:79`] (Native Key: `Video`, Usage: `resource_entry`)
- [`app/src/main/res/values/strings.xml:213`] (Native Key: `strVideo`, Usage: `resource_entry`)
- [`app/src/main/res/layout/entry_chat_bottom_sheet_layout.xml:56`] (Native Key: `Video`, Usage: `label_text`)
- [`app/src/main/AndroidManifest.xml:173`] (Native Key: `title_activity_video_player`, Usage: `screen_title`)
- *(+ 4 additional Android references)*

#### Context & Semantic Assessment:
- **Meaning Genuinely Shared:** Genuinely Shared. Noun identifier for media attachment type (Video).
- **Recommended Decision:** `APPROVE_SHARED as `chat.media_type.video`.`
- **Proposed Canonical Alternative:** `chat.media_type.video`

#### Human Reviewer Decision:
- [x] `PENDING` *(Initial status)*
- [ ] `APPROVE_SHARED`
- [ ] `SPLIT_KEYS`
- [ ] `REJECT`

**Reviewer Notes:**
> *(Pending human review)*

---

## Section B: Module Classification Asymmetries (18 Keys)

### Item 12: `navigation.btn.alreadyhavecodestr`

- **Category:** Module Classification Asymmetry
- **Base English Text:** **`"Already have a code? Click here"`**
- **Proposed Key:** `navigation.btn.alreadyhavecodestr`
- **Assigned Module:** `Navigation`
- **Flagged Reasons:** `module_classification_asymmetry`

#### iOS Source References (1 occurrences):
- [`EthOS/StoryBoard/en.lproj/Main.strings:63`] (Native Key: `IHC-9q-uIl.normalTitle`, Usage: `button_title`)

#### Android Source References (2 occurrences):
- [`app/src/main/res/values/strings.xml:171`] (Native Key: `AlreadyHaveCodeStr`, Usage: `resource_entry`)
- [`app/src/main/res/layout/custom_forgot_pwd.xml:145`] (Native Key: `AlreadyHaveCodeStr`, Usage: `label_text`)

#### Context & Semantic Assessment:
- **Meaning Genuinely Shared:** Genuinely Shared. The text has identical semantic meaning on both platforms; iOS extracted under Navigation due to storyboard packaging.
- **Recommended Decision:** `APPROVE_SHARED (Reclassified to `Authentication` module).`
- **Proposed Canonical Alternative:** auth.btn.alreadyhavecodestr

#### Human Reviewer Decision:
- [x] `PENDING` *(Initial status)*
- [ ] `APPROVE_SHARED`
- [ ] `SPLIT_KEYS`
- [ ] `REJECT`

**Reviewer Notes:**
> *(Pending human review)*

---

### Item 13: `navigation.hint.email`

- **Category:** Module Classification Asymmetry
- **Base English Text:** **`"Email"`**
- **Proposed Key:** `navigation.hint.email`
- **Assigned Module:** `Navigation`
- **Flagged Reasons:** `module_classification_asymmetry`

#### iOS Source References (3 occurrences):
- [`EthOS/StoryBoard/en.lproj/Main.strings:99`] (Native Key: `PtS-IA-KZr.placeholder`, Usage: `field_placeholder`)
- [`EthOS/StoryBoard/en.lproj/Main.strings:207`] (Native Key: `gV7-7T-VNC.placeholder`, Usage: `field_placeholder`)
- [`EthOS/StoryBoard/en.lproj/Main.strings:225`] (Native Key: `n1G-Xg-wSB.placeholder`, Usage: `field_placeholder`)

#### Android Source References (4 occurrences):
- [`app/src/main/res/values/strings.xml:8`] (Native Key: `login_prompt_email`, Usage: `resource_entry`)
- [`app/src/main/res/values/strings.xml:52`] (Native Key: `Email`, Usage: `resource_entry`)
- [`app/src/main/res/layout/custom_forgot_pwd.xml:106`] (Native Key: `Email`, Usage: `field_placeholder`)
- [`app/src/main/res/layout/login.xml:48`] (Native Key: `Email`, Usage: `field_placeholder`)

#### Context & Semantic Assessment:
- **Meaning Genuinely Shared:** Genuinely Shared. The text has identical semantic meaning on both platforms; iOS extracted under Navigation due to storyboard packaging.
- **Recommended Decision:** `APPROVE_SHARED (Reclassified to `Authentication` module).`
- **Proposed Canonical Alternative:** auth.hint.email

#### Human Reviewer Decision:
- [x] `PENDING` *(Initial status)*
- [ ] `APPROVE_SHARED`
- [ ] `SPLIT_KEYS`
- [ ] `REJECT`

**Reviewer Notes:**
> *(Pending human review)*

---

### Item 14: `navigation.hint.email_address`

- **Category:** Module Classification Asymmetry
- **Base English Text:** **`"Email Address"`**
- **Proposed Key:** `navigation.hint.email_address`
- **Assigned Module:** `Navigation`
- **Flagged Reasons:** `module_classification_asymmetry`

#### iOS Source References (1 occurrences):
- [`EthOS/StoryBoard/en.lproj/Main.strings:93`] (Native Key: `O12-Q4-zAm.placeholder`, Usage: `field_placeholder`)

#### Android Source References (2 occurrences):
- [`app/src/main/res/values/strings.xml:364`] (Native Key: `email_address`, Usage: `resource_entry`)
- [`app/src/main/res/layout/join_studies_layout.xml:118`] (Native Key: `email_address`, Usage: `field_placeholder`)

#### Context & Semantic Assessment:
- **Meaning Genuinely Shared:** Genuinely Shared. The text has identical semantic meaning on both platforms; iOS extracted under Navigation due to storyboard packaging.
- **Recommended Decision:** `APPROVE_SHARED (Reclassified to `Authentication` module).`
- **Proposed Canonical Alternative:** auth.hint.email_address

#### Human Reviewer Decision:
- [x] `PENDING` *(Initial status)*
- [ ] `APPROVE_SHARED`
- [ ] `SPLIT_KEYS`
- [ ] `REJECT`

**Reviewer Notes:**
> *(Pending human review)*

---

### Item 15: `chat.alert_act.email_link`

- **Category:** Module Classification Asymmetry
- **Base English Text:** **`"Email Link"`**
- **Proposed Key:** `chat.alert_act.email_link`
- **Assigned Module:** `Chat`
- **Flagged Reasons:** `module_classification_asymmetry`

#### iOS Source References (2 occurrences):
- [`EthOS/ViewController/Chat Screens/Chat/ChatViewController.swift:712`] (Native Key: `Email Link`, Usage: `alert_action`)
- [`EthOS/ViewController/Chat Screens/Chat/ChatViewController.swift:739`] (Native Key: `Email Link`, Usage: `alert_action`)

#### Android Source References (2 occurrences):
- [`app/src/main/java/com/pcg/ethos/utils/Util.java:362`] (Native Key: `None`, Usage: `button_title`)
- [`app/src/main/java/com/pcg/ethos/utils/Util.java:388`] (Native Key: `None`, Usage: `button_title`)

#### Context & Semantic Assessment:
- **Meaning Genuinely Shared:** Genuinely Shared. The text has identical semantic meaning on both platforms; iOS extracted under Navigation due to storyboard packaging.
- **Recommended Decision:** `APPROVE_SHARED (Reclassified to `Authentication` module).`
- **Proposed Canonical Alternative:** chat.alert_act.email_link

#### Human Reviewer Decision:
- [x] `PENDING` *(Initial status)*
- [ ] `APPROVE_SHARED`
- [ ] `SPLIT_KEYS`
- [ ] `REJECT`

**Reviewer Notes:**
> *(Pending human review)*

---

### Item 16: `navigation.lbl.enterpasswordresetcodetext`

- **Category:** Module Classification Asymmetry
- **Base English Text:** **`"Enter the code you received via email above to change your password. You can request a new code to your email after 1 minute."`**
- **Proposed Key:** `navigation.lbl.enterpasswordresetcodetext`
- **Assigned Module:** `Navigation`
- **Flagged Reasons:** `module_classification_asymmetry`

#### iOS Source References (1 occurrences):
- [`EthOS/StoryBoard/en.lproj/Main.strings:48`] (Native Key: `D3e-2X-HyM.text`, Usage: `label_text`)

#### Android Source References (2 occurrences):
- [`app/src/main/res/values/strings.xml:173`] (Native Key: `EnterPasswordResetCodeText`, Usage: `resource_entry`)
- [`app/src/main/res/layout/verify_code_pwd_reset.xml:111`] (Native Key: `EnterPasswordResetCodeText`, Usage: `label_text`)

#### Context & Semantic Assessment:
- **Meaning Genuinely Shared:** Genuinely Shared. The text has identical semantic meaning on both platforms; iOS extracted under Navigation due to storyboard packaging.
- **Recommended Decision:** `APPROVE_SHARED (Reclassified to `Authentication` module).`
- **Proposed Canonical Alternative:** auth.lbl.enterpasswordresetcodetext

#### Human Reviewer Decision:
- [x] `PENDING` *(Initial status)*
- [ ] `APPROVE_SHARED`
- [ ] `SPLIT_KEYS`
- [ ] `REJECT`

**Reviewer Notes:**
> *(Pending human review)*

---

### Item 17: `navigation.hint.full_name`

- **Category:** Module Classification Asymmetry
- **Base English Text:** **`"Full Name"`**
- **Proposed Key:** `navigation.hint.full_name`
- **Assigned Module:** `Navigation`
- **Flagged Reasons:** `module_classification_asymmetry`

#### iOS Source References (1 occurrences):
- [`EthOS/StoryBoard/en.lproj/Main.strings:117`] (Native Key: `S8B-iT-GkP.placeholder`, Usage: `field_placeholder`)

#### Android Source References (2 occurrences):
- [`app/src/main/res/values/strings.xml:363`] (Native Key: `full_name`, Usage: `resource_entry`)
- [`app/src/main/res/layout/join_studies_layout.xml:97`] (Native Key: `full_name`, Usage: `field_placeholder`)

#### Context & Semantic Assessment:
- **Meaning Genuinely Shared:** Genuinely Shared. The text has identical semantic meaning on both platforms; iOS extracted under Navigation due to storyboard packaging.
- **Recommended Decision:** `APPROVE_SHARED (Re-align to functional domain).`
- **Proposed Canonical Alternative:** Domain-aligned key

#### Human Reviewer Decision:
- [x] `PENDING` *(Initial status)*
- [ ] `APPROVE_SHARED`
- [ ] `SPLIT_KEYS`
- [ ] `REJECT`

**Reviewer Notes:**
> *(Pending human review)*

---

### Item 18: `navigation.lbl.happy`

- **Category:** Module Classification Asymmetry
- **Base English Text:** **`"Happy"`**
- **Proposed Key:** `navigation.lbl.happy`
- **Assigned Module:** `Navigation`
- **Flagged Reasons:** `module_classification_asymmetry`

#### iOS Source References (1 occurrences):
- [`EthOS/StoryBoard/en.lproj/Main.strings:261`] (Native Key: `xPA-6J-mUi.text`, Usage: `label_text`)

#### Android Source References (1 occurrences):
- [`app/src/main/res/layout/surveyslider.xml:204`] (Native Key: `None`, Usage: `label_text`)

#### Context & Semantic Assessment:
- **Meaning Genuinely Shared:** Genuinely Shared. The text has identical semantic meaning on both platforms; iOS extracted under Navigation due to storyboard packaging.
- **Recommended Decision:** `APPROVE_SHARED (Re-align to functional domain).`
- **Proposed Canonical Alternative:** Domain-aligned key

#### Human Reviewer Decision:
- [x] `PENDING` *(Initial status)*
- [ ] `APPROVE_SHARED`
- [ ] `SPLIT_KEYS`
- [ ] `REJECT`

**Reviewer Notes:**
> *(Pending human review)*

---

### Item 19: `tasks.lbl.instructions`

- **Category:** Module Classification Asymmetry
- **Base English Text:** **`"Instructions:"`**
- **Proposed Key:** `tasks.lbl.instructions`
- **Assigned Module:** `Tasks`
- **Flagged Reasons:** `module_classification_asymmetry`

#### iOS Source References (1 occurrences):
- [`EthOS/ViewController/Task Description Overlay/en.lproj/TaskDescriptionOverlayView.strings:9`] (Native Key: `ELw-id-6Ez.text`, Usage: `label_text`)

#### Android Source References (1 occurrences):
- [`app/src/main/res/layout/workspace_entries_chat_layout.xml:205`] (Native Key: `None`, Usage: `label_text`)

#### Context & Semantic Assessment:
- **Meaning Genuinely Shared:** Genuinely Shared. The text has identical semantic meaning on both platforms; iOS extracted under Navigation due to storyboard packaging.
- **Recommended Decision:** `APPROVE_SHARED (Re-align to functional domain).`
- **Proposed Canonical Alternative:** Domain-aligned key

#### Human Reviewer Decision:
- [x] `PENDING` *(Initial status)*
- [ ] `APPROVE_SHARED`
- [ ] `SPLIT_KEYS`
- [ ] `REJECT`

**Reviewer Notes:**
> *(Pending human review)*

---

### Item 20: `navigation.lbl.noprojectsavailable`

- **Category:** Module Classification Asymmetry
- **Base English Text:** **`"No projects available"`**
- **Proposed Key:** `navigation.lbl.noprojectsavailable`
- **Assigned Module:** `Navigation`
- **Flagged Reasons:** `module_classification_asymmetry`

#### iOS Source References (1 occurrences):
- [`EthOS/StoryBoard/en.lproj/Main.strings:195`] (Native Key: `fOk-uK-F0j.text`, Usage: `label_text`)

#### Android Source References (2 occurrences):
- [`app/src/main/res/values/strings.xml:296`] (Native Key: `noProjectsAvailable`, Usage: `resource_entry`)
- [`app/src/main/res/layout/projects_fragment.xml:31`] (Native Key: `noProjectsAvailable`, Usage: `label_text`)

#### Context & Semantic Assessment:
- **Meaning Genuinely Shared:** Genuinely Shared. The text has identical semantic meaning on both platforms; iOS extracted under Navigation due to storyboard packaging.
- **Recommended Decision:** `APPROVE_SHARED (Re-align to functional domain).`
- **Proposed Canonical Alternative:** Domain-aligned key

#### Human Reviewer Decision:
- [x] `PENDING` *(Initial status)*
- [ ] `APPROVE_SHARED`
- [ ] `SPLIT_KEYS`
- [ ] `REJECT`

**Reviewer Notes:**
> *(Pending human review)*

---

### Item 21: `tasks.lbl.participant`

- **Category:** Module Classification Asymmetry
- **Base English Text:** **`"Participant:"`**
- **Proposed Key:** `tasks.lbl.participant`
- **Assigned Module:** `Tasks`
- **Flagged Reasons:** `module_classification_asymmetry`

#### iOS Source References (1 occurrences):
- [`EthOS/ViewController/Task Description Overlay/en.lproj/TaskDescriptionOverlayView.strings:3`] (Native Key: `59p-6N-7mp.text`, Usage: `label_text`)

#### Android Source References (1 occurrences):
- [`app/src/main/res/layout/workspace_entries_chat_layout.xml:122`] (Native Key: `None`, Usage: `label_text`)

#### Context & Semantic Assessment:
- **Meaning Genuinely Shared:** Genuinely Shared. The text has identical semantic meaning on both platforms; iOS extracted under Navigation due to storyboard packaging.
- **Recommended Decision:** `APPROVE_SHARED (Re-align to functional domain).`
- **Proposed Canonical Alternative:** Domain-aligned key

#### Human Reviewer Decision:
- [x] `PENDING` *(Initial status)*
- [ ] `APPROVE_SHARED`
- [ ] `SPLIT_KEYS`
- [ ] `REJECT`

**Reviewer Notes:**
> *(Pending human review)*

---

### Item 22: `navigation.btn.sendinstructionsstr`

- **Category:** Module Classification Asymmetry
- **Base English Text:** **`"Send Instructions"`**
- **Proposed Key:** `navigation.btn.sendinstructionsstr`
- **Assigned Module:** `Navigation`
- **Flagged Reasons:** `module_classification_asymmetry`

#### iOS Source References (1 occurrences):
- [`EthOS/StoryBoard/en.lproj/Main.strings:183`] (Native Key: `eE8-4R-NQJ.normalTitle`, Usage: `button_title`)

#### Android Source References (2 occurrences):
- [`app/src/main/res/values/strings.xml:169`] (Native Key: `SendInstructionsStr`, Usage: `resource_entry`)
- [`app/src/main/res/layout/custom_forgot_pwd.xml:132`] (Native Key: `SendInstructionsStr`, Usage: `button_title`)

#### Context & Semantic Assessment:
- **Meaning Genuinely Shared:** Genuinely Shared. The text has identical semantic meaning on both platforms; iOS extracted under Navigation due to storyboard packaging.
- **Recommended Decision:** `APPROVE_SHARED (Re-align to functional domain).`
- **Proposed Canonical Alternative:** Domain-aligned key

#### Human Reviewer Decision:
- [x] `PENDING` *(Initial status)*
- [ ] `APPROVE_SHARED`
- [ ] `SPLIT_KEYS`
- [ ] `REJECT`

**Reviewer Notes:**
> *(Pending human review)*

---

### Item 23: `navigation.btn.action_sign_in`

- **Category:** Module Classification Asymmetry
- **Base English Text:** **`"Sign In"`**
- **Proposed Key:** `navigation.btn.action_sign_in`
- **Assigned Module:** `Navigation`
- **Flagged Reasons:** `module_classification_asymmetry`

#### iOS Source References (1 occurrences):
- [`EthOS/StoryBoard/en.lproj/Main.strings:234`] (Native Key: `pyr-ZL-1A3.normalTitle`, Usage: `button_title`)

#### Android Source References (2 occurrences):
- [`app/src/main/res/values/strings.xml:297`] (Native Key: `action_sign_in`, Usage: `resource_entry`)
- [`app/src/main/res/layout/login.xml:98`] (Native Key: `action_sign_in`, Usage: `button_title`)

#### Context & Semantic Assessment:
- **Meaning Genuinely Shared:** Genuinely Shared. The text has identical semantic meaning on both platforms; iOS extracted under Navigation due to storyboard packaging.
- **Recommended Decision:** `APPROVE_SHARED (Reclassified to `Authentication` module).`
- **Proposed Canonical Alternative:** auth.login.btn_sign_in

#### Human Reviewer Decision:
- [x] `PENDING` *(Initial status)*
- [ ] `APPROVE_SHARED`
- [ ] `SPLIT_KEYS`
- [ ] `REJECT`

**Reviewer Notes:**
> *(Pending human review)*

---

### Item 24: `tasks.lbl.submitted`

- **Category:** Module Classification Asymmetry
- **Base English Text:** **`"Submitted:"`**
- **Proposed Key:** `tasks.lbl.submitted`
- **Assigned Module:** `Tasks`
- **Flagged Reasons:** `module_classification_asymmetry`

#### iOS Source References (1 occurrences):
- [`EthOS/ViewController/Task Description Overlay/en.lproj/TaskDescriptionOverlayView.strings:15`] (Native Key: `sCb-PE-Zfr.text`, Usage: `label_text`)

#### Android Source References (1 occurrences):
- [`app/src/main/res/layout/workspace_entries_chat_layout.xml:150`] (Native Key: `None`, Usage: `label_text`)

#### Context & Semantic Assessment:
- **Meaning Genuinely Shared:** Genuinely Shared. The text has identical semantic meaning on both platforms; iOS extracted under Navigation due to storyboard packaging.
- **Recommended Decision:** `APPROVE_SHARED (Re-align to functional domain).`
- **Proposed Canonical Alternative:** Domain-aligned key

#### Human Reviewer Decision:
- [x] `PENDING` *(Initial status)*
- [ ] `APPROVE_SHARED`
- [ ] `SPLIT_KEYS`
- [ ] `REJECT`

**Reviewer Notes:**
> *(Pending human review)*

---

### Item 25: `tasks.lbl.task_title`

- **Category:** Module Classification Asymmetry
- **Base English Text:** **`"Task Title:"`**
- **Proposed Key:** `tasks.lbl.task_title`
- **Assigned Module:** `Tasks`
- **Flagged Reasons:** `module_classification_asymmetry`

#### iOS Source References (1 occurrences):
- [`EthOS/ViewController/Task Description Overlay/en.lproj/TaskDescriptionOverlayView.strings:12`] (Native Key: `oOh-iO-cdf.text`, Usage: `label_text`)

#### Android Source References (1 occurrences):
- [`app/src/main/res/layout/workspace_entries_chat_layout.xml:178`] (Native Key: `None`, Usage: `screen_title`)

#### Context & Semantic Assessment:
- **Meaning Genuinely Shared:** Genuinely Shared. The text has identical semantic meaning on both platforms; iOS extracted under Navigation due to storyboard packaging.
- **Recommended Decision:** `APPROVE_SHARED (Re-align to functional domain).`
- **Proposed Canonical Alternative:** Domain-aligned key

#### Human Reviewer Decision:
- [x] `PENDING` *(Initial status)*
- [ ] `APPROVE_SHARED`
- [ ] `SPLIT_KEYS`
- [ ] `REJECT`

**Reviewer Notes:**
> *(Pending human review)*

---

### Item 26: `projectmanagement.lbl.tech_support`

- **Category:** Module Classification Asymmetry
- **Base English Text:** **`"Tech Support"`**
- **Proposed Key:** `projectmanagement.lbl.tech_support`
- **Assigned Module:** `ProjectManagement`
- **Flagged Reasons:** `module_classification_asymmetry`

#### iOS Source References (2 occurrences):
- [`en.lproj/Localizable.strings:368`] (Native Key: `Tech Support`, Usage: `resource_entry`)
- [`EthOS/Files/Localized String File/ILocalizable_EN.strings:210`] (Native Key: `Tech Support`, Usage: `resource_entry`)

#### Android Source References (2 occurrences):
- [`app/src/main/res/layout/custom_description_projects.xml:126`] (Native Key: `None`, Usage: `label_text`)
- [`app/src/main/res/menu/activity_home_drawer.xml:22`] (Native Key: `None`, Usage: `menu_item`)

#### Context & Semantic Assessment:
- **Meaning Genuinely Shared:** Genuinely Shared. The text has identical semantic meaning on both platforms; iOS extracted under Navigation due to storyboard packaging.
- **Recommended Decision:** `APPROVE_SHARED (Re-align to functional domain).`
- **Proposed Canonical Alternative:** Domain-aligned key

#### Human Reviewer Decision:
- [x] `PENDING` *(Initial status)*
- [ ] `APPROVE_SHARED`
- [ ] `SPLIT_KEYS`
- [ ] `REJECT`

**Reviewer Notes:**
> *(Pending human review)*

---

### Item 27: `mediacapture.acc.stoprecordingcontentdesc`

- **Category:** Module Classification Asymmetry
- **Base English Text:** **`"To stop your audio recording use this button"`**
- **Proposed Key:** `mediacapture.acc.stoprecordingcontentdesc`
- **Assigned Module:** `MediaCapture`
- **Flagged Reasons:** `module_classification_asymmetry`

#### iOS Source References (2 occurrences):
- [`EthOS/ViewController/AudioViewController.swift:485`] (Native Key: `None`, Usage: `accessibility_label`)
- [`EthOS/ViewController/AudioViewController.swift:486`] (Native Key: `None`, Usage: `accessibility_label`)

#### Android Source References (1 occurrences):
- [`app/src/main/res/values/strings.xml:348`] (Native Key: `stopRecordingContentDesc`, Usage: `resource_entry`)

#### Context & Semantic Assessment:
- **Meaning Genuinely Shared:** Genuinely Shared. The text has identical semantic meaning on both platforms; iOS extracted under Navigation due to storyboard packaging.
- **Recommended Decision:** `APPROVE_SHARED (Re-align to functional domain).`
- **Proposed Canonical Alternative:** Domain-aligned key

#### Human Reviewer Decision:
- [x] `PENDING` *(Initial status)*
- [ ] `APPROVE_SHARED`
- [ ] `SPLIT_KEYS`
- [ ] `REJECT`

**Reviewer Notes:**
> *(Pending human review)*

---

### Item 28: `chat.acc.addentrycontentdesc`

- **Category:** Module Classification Asymmetry
- **Base English Text:** **`"Use this button to add another entry"`**
- **Proposed Key:** `chat.acc.addentrycontentdesc`
- **Assigned Module:** `Chat`
- **Flagged Reasons:** `module_classification_asymmetry`

#### iOS Source References (2 occurrences):
- [`EthOS/Utilities/JSQMessage/JSQMessagesViewController/Factories/JSQMessagesToolbarButtonFactory.m:64`] (Native Key: `None`, Usage: `accessibility_label`)
- [`EthOS/Utilities/JSQMessage/JSQMessagesViewController/Views/JSQMessagesMediaPlaceholderView.m:48`] (Native Key: `None`, Usage: `accessibility_label`)

#### Android Source References (2 occurrences):
- [`app/src/main/res/values/strings.xml:334`] (Native Key: `addEntryContentDesc`, Usage: `resource_entry`)
- [`app/src/main/res/layout/option_button.xml:5`] (Native Key: `addEntryContentDesc`, Usage: `accessibility_label`)

#### Context & Semantic Assessment:
- **Meaning Genuinely Shared:** Genuinely Shared. The text has identical semantic meaning on both platforms; iOS extracted under Navigation due to storyboard packaging.
- **Recommended Decision:** `APPROVE_SHARED (Reclassified to `Tasks` or `Chat` module).`
- **Proposed Canonical Alternative:** `tasks.action.view_entries`

#### Human Reviewer Decision:
- [x] `PENDING` *(Initial status)*
- [ ] `APPROVE_SHARED`
- [ ] `SPLIT_KEYS`
- [ ] `REJECT`

**Reviewer Notes:**
> *(Pending human review)*

---

### Item 29: `navigation.lbl.viewentries`

- **Category:** Module Classification Asymmetry
- **Base English Text:** **`"View Entries"`**
- **Proposed Key:** `navigation.lbl.viewentries`
- **Assigned Module:** `Navigation`
- **Flagged Reasons:** `module_classification_asymmetry`

#### iOS Source References (1 occurrences):
- [`EthOS/StoryBoard/en.lproj/Main.strings:246`] (Native Key: `sWo-ex-Lpe.text`, Usage: `label_text`)

#### Android Source References (5 occurrences):
- [`app/src/main/res/values/strings.xml:55`] (Native Key: `ViewEntries`, Usage: `resource_entry`)
- [`app/src/main/res/values/strings.xml:110`] (Native Key: `viewEntries`, Usage: `resource_entry`)
- [`app/src/main/res/layout/dashboard.xml:73`] (Native Key: `ViewEntries`, Usage: `label_text`)
- [`app/src/main/res/layout/workspace_list_items.xml:93`] (Native Key: `viewEntries`, Usage: `button_title`)
- [`app/src/main/java/com/pcg/workspace/adapter/WorkspaceListAdapter.java:78`] (Native Key: `viewEntries`, Usage: `button_title`)

#### Context & Semantic Assessment:
- **Meaning Genuinely Shared:** Genuinely Shared. The text has identical semantic meaning on both platforms; iOS extracted under Navigation due to storyboard packaging.
- **Recommended Decision:** `APPROVE_SHARED (Reclassified to `Tasks` or `Chat` module).`
- **Proposed Canonical Alternative:** `tasks.action.view_entries`

#### Human Reviewer Decision:
- [x] `PENDING` *(Initial status)*
- [ ] `APPROVE_SHARED`
- [ ] `SPLIT_KEYS`
- [ ] `REJECT`

**Reviewer Notes:**
> *(Pending human review)*

---

## Section C: Dynamic Placeholder Variations (3 Keys)

### Item 30: `chat.lbl.info_heat_map`

- **Category:** Dynamic Placeholder Variation
- **Base English Text:** **`"You must complete this Heat Map task on a laptop or desktop computer. Please go to %1$s on your laptop or desktop computer and log in with the username and password you received via email at the start of this project (this email also includes a link to the desktop portion of the project). If you changed the default password, you will use the new one you created."`**
- **Proposed Key:** `chat.lbl.info_heat_map`
- **Assigned Module:** `Chat`
- **Flagged Reasons:** `placeholder_syntax_variation`

#### iOS Source References (2 occurrences):
- [`EthOS/ViewController/Chat Screens/Chat/ChatViewModel.swift:485`] (Native Key: `DesktopRecordingAlertMesssage`, Usage: `alert_message`)
- [`EthOS/ViewController/Chat Screens/Chat/ChatViewModel.swift:485`] (Native Key: `You must complete this Heat Map task on a laptop or desktop computer. Please go to \(Constants.EthOSAPI.kDesktopLoginUrl) on your laptop or desktop computer and log in with the username and password you received via email at the start of this project (this email also includes a link to the desktop portion of the project). If you changed the default password, you will use the new one you created.`, Usage: `ui_text`)

#### Android Source References (3 occurrences):
- [`app/src/main/res/values/strings.xml:383`] (Native Key: `info_heat_map`, Usage: `resource_entry`)
- [`app/src/main/java/com/pcg/ethos/utils/Util.java:340`] (Native Key: `info_heat_map`, Usage: `ui_text`)
- [`app/src/main/java/com/pcg/ethos/utils/Util.java:380`] (Native Key: `info_heat_map`, Usage: `alert_message`)

#### Context & Semantic Assessment:
- **Meaning Genuinely Shared:** Genuinely Shared. Exact same user notification with platform-specific argument specifiers.
- **Recommended Decision:** `APPROVE_SHARED (Using canonical typed placeholders).`
- **Proposed Canonical Alternative:** Canonical positional key
- **Placeholder Compatibility:**
  - `desktop_login_url`: type `string`, required `True` (iOS: `%@`, Android: `%1$s`)

#### Human Reviewer Decision:
- [x] `PENDING` *(Initial status)*
- [ ] `APPROVE_SHARED`
- [ ] `SPLIT_KEYS`
- [ ] `REJECT`

**Reviewer Notes:**
> *(Pending human review)*

---

### Item 31: `localizationresources.lbl.info_desktop_screen_recording`

- **Category:** Dynamic Placeholder Variation
- **Base English Text:** **`"You must complete this screen recording task on a laptop or desktop computer. Please go to %1$s on your laptop or desktop computer and log in with the username and password you received via email at the start of this project (this email also includes a link to the desktop portion of the project). If you changed the default password, you will use the new one you created."`**
- **Proposed Key:** `localizationresources.lbl.info_desktop_screen_recording`
- **Assigned Module:** `LocalizationResources`
- **Flagged Reasons:** `placeholder_syntax_variation`

#### iOS Source References (2 occurrences):
- [`EthOS/Files/Localized String File/ILocalizable_EN.strings:290`] (Native Key: `DesktopRecordingAlertMesssage`, Usage: `resource_entry`)
- [`EthOS/ViewController/Chat Screens/Chat/ChatViewModel.swift:472`] (Native Key: `DesktopRecordingAlertMesssage`, Usage: `alert_message`)

#### Android Source References (3 occurrences):
- [`app/src/main/res/values/strings.xml:382`] (Native Key: `info_desktop_screen_recording`, Usage: `resource_entry`)
- [`app/src/main/java/com/pcg/ethos/utils/Util.java:342`] (Native Key: `info_desktop_screen_recording`, Usage: `ui_text`)
- [`app/src/main/java/com/pcg/ethos/utils/Util.java:354`] (Native Key: `info_desktop_screen_recording`, Usage: `alert_message`)

#### Context & Semantic Assessment:
- **Meaning Genuinely Shared:** Genuinely Shared. Exact same user notification with platform-specific argument specifiers.
- **Recommended Decision:** `APPROVE_SHARED (Using canonical typed placeholders).`
- **Proposed Canonical Alternative:** Canonical positional key
- **Placeholder Compatibility:**
  - `desktop_login_url`: type `string`, required `True` (iOS: `%@`, Android: `%1$s`)

#### Human Reviewer Decision:
- [x] `PENDING` *(Initial status)*
- [ ] `APPROVE_SHARED`
- [ ] `SPLIT_KEYS`
- [ ] `REJECT`

**Reviewer Notes:**
> *(Pending human review)*

---

### Item 32: `localizationresources.lbl.entry_completed`

- **Category:** Dynamic Placeholder Variation
- **Base English Text:** **`"%1$d of %2$d completed"`**
- **Proposed Key:** `localizationresources.lbl.entry_completed`
- **Assigned Module:** `LocalizationResources`
- **Flagged Reasons:** `placeholder_syntax_variation`

#### iOS Source References (2 occurrences):
- [`EthOS/Files/Localized String File/ILocalizable_EN.strings:296`] (Native Key: `NumberOfCompletedTaskMessage`, Usage: `resource_entry`)
- [`EthOS/ViewController/Task List View/Cell/TaskTableViewCell.swift:52`] (Native Key: `NumberOfCompletedTaskMessage`, Usage: `ui_text`)

#### Android Source References (2 occurrences):
- [`app/src/main/res/values/strings.xml:384`] (Native Key: `entry_completed`, Usage: `resource_entry`)
- [`app/src/main/java/com/pcg/ethos/adapters/NewTasksAdapter.java:218`] (Native Key: `entry_completed`, Usage: `ui_text`)

#### Context & Semantic Assessment:
- **Meaning Genuinely Shared:** Genuinely Shared. Exact same user notification with platform-specific argument specifiers.
- **Recommended Decision:** `APPROVE_SHARED (Using canonical typed placeholders).`
- **Proposed Canonical Alternative:** Canonical positional key
- **Placeholder Compatibility:**
  - `completed_count`: type `int`, required `True` (iOS: `%d`, Android: `%1$d`)
  - `total_count`: type `int`, required `True` (iOS: `%d`, Android: `%2$d`)

#### Human Reviewer Decision:
- [x] `PENDING` *(Initial status)*
- [ ] `APPROVE_SHARED`
- [ ] `SPLIT_KEYS`
- [ ] `REJECT`

**Reviewer Notes:**
> *(Pending human review)*

---
