# EthOS Final Exclusion Review & Rejection Record

**Status:** Review Completed & Rejections Finalized  
**Review Date:** 2026-11-06T22:00:00Z  
**Reviewer:** Human Localization Reviewer  
**Total Excluded Candidates:** 16 (100% Confirmed Rejections)  
**Exclusion Ledger:** [`catalog/exclusion-candidates.json`](../catalog/exclusion-candidates.json)  

---

## Governance Summary

All 16 candidate items identified during extraction audit have been authoritatively evaluated and **REJECTED** from catalog inclusion:
1. **Zero Contamination**: None of these 16 items exist in [`catalog/master-catalog.json`](../catalog/master-catalog.json).
2. **Zero Loss of Evidence**: Original extraction records and file paths are permanently preserved in `source/ios/` and `source/android/` for code cleanup.
3. **No Phantom Keys**: No translation files or bundles will ever be generated for these dummy or malformed items.

---

## Detailed Item-by-Item Exclusion Ledger

### Exclusion 1: `localizationresources.txt.popmenudict_constants_keyname_kmenutitle`

- **Extracted String / Expression:** **`"\((popMenuDict[Constants.KeyName.kMenuTitle] as? String)!)"`**
- **Outcome:** **`REJECT`**
- **Classification:** `EXTRACTION_DEFECT`
- **Platforms Involved:** ios
- **Source Files:** `en.lproj/Localizable.strings`
- **Reviewer Rationale:** Explicit human reviewer decision rejecting non-user-facing dummy content, design-time mock copy, test keystrokes, technical identifiers, and malformed extraction code expressions.

---

### Exclusion 2: `localizationresources.txt.file_provider_name`

- **Extracted String / Expression:** **`".fileProvider"`**
- **Outcome:** **`REJECT`**
- **Classification:** `EXCLUDE_NON_USER_FACING`
- **Platforms Involved:** android
- **Source Files:** `app/src/main/res/values/strings.xml, app/src/main/java/com/pcg/ethos/utils/FileUtils1.java, app/src/main/java/com/pcg/ethos/utils/ScalingUtils.kt`
- **Reviewer Rationale:** Explicit human reviewer decision rejecting non-user-facing dummy content, design-time mock copy, test keystrokes, technical identifiers, and malformed extraction code expressions.

---

### Exclusion 3: `localizationresources.txt.textt`

- **Extracted String / Expression:** **`"text/plain"`**
- **Outcome:** **`REJECT`**
- **Classification:** `EXCLUDE_NON_USER_FACING`
- **Platforms Involved:** android
- **Source Files:** `app/src/main/res/values/strings.xml`
- **Reviewer Rationale:** Explicit human reviewer decision rejecting non-user-facing dummy content, design-time mock copy, test keystrokes, technical identifiers, and malformed extraction code expressions.

---

### Exclusion 4: `surveys.lbl.this_is_question`

- **Extracted String / Expression:** **`"This is question"`**
- **Outcome:** **`REJECT`**
- **Classification:** `EXCLUDE_NON_USER_FACING`
- **Platforms Involved:** android
- **Source Files:** `app/src/main/res/layout/activity_multi_survey.xml`
- **Reviewer Rationale:** Explicit human reviewer decision rejecting non-user-facing dummy content, design-time mock copy, test keystrokes, technical identifiers, and malformed extraction code expressions.

---

### Exclusion 5: `core.lbl.knklnnn`

- **Extracted String / Expression:** **`"knklnnn"`**
- **Outcome:** **`REJECT`**
- **Classification:** `EXCLUDE_NON_USER_FACING`
- **Platforms Involved:** android
- **Source Files:** `app/src/main/res/layout/activity_notific_test.xml`
- **Reviewer Rationale:** Explicit human reviewer decision rejecting non-user-facing dummy content, design-time mock copy, test keystrokes, technical identifiers, and malformed extraction code expressions.

---

### Exclusion 6: `chat.lbl.media_label`

- **Extracted String / Expression:** **`"media label"`**
- **Outcome:** **`REJECT`**
- **Classification:** `EXCLUDE_NON_USER_FACING`
- **Platforms Involved:** android
- **Source Files:** `app/src/main/res/layout/chat_media_layout.xml`
- **Reviewer Rationale:** Explicit human reviewer decision rejecting non-user-facing dummy content, design-time mock copy, test keystrokes, technical identifiers, and malformed extraction code expressions.

---

### Exclusion 7: `core.lbl.coffee`

- **Extracted String / Expression:** **`"Coffee"`**
- **Outcome:** **`REJECT`**
- **Classification:** `EXCLUDE_NON_USER_FACING`
- **Platforms Involved:** android
- **Source Files:** `app/src/main/res/layout/chips_ediitext.xml`
- **Reviewer Rationale:** Explicit human reviewer decision rejecting non-user-facing dummy content, design-time mock copy, test keystrokes, technical identifiers, and malformed extraction code expressions.

---

### Exclusion 8: `projectmanagement.lbl.caksnklcnak`

- **Extracted String / Expression:** **`"caksnklcnak"`**
- **Outcome:** **`REJECT`**
- **Classification:** `EXCLUDE_NON_USER_FACING`
- **Platforms Involved:** android
- **Source Files:** `app/src/main/res/layout/content_project_details.xml`
- **Reviewer Rationale:** Explicit human reviewer decision rejecting non-user-facing dummy content, design-time mock copy, test keystrokes, technical identifiers, and malformed extraction code expressions.

---

### Exclusion 9: `chat.lbl.acjasc`

- **Extracted String / Expression:** **`"acjasc"`**
- **Outcome:** **`REJECT`**
- **Classification:** `EXCLUDE_NON_USER_FACING`
- **Platforms Involved:** android
- **Source Files:** `app/src/main/res/layout/message_mcq_scale_left.xml, app/src/main/res/layout/message_mcq_scale_right.xml`
- **Reviewer Rationale:** Explicit human reviewer decision rejecting non-user-facing dummy content, design-time mock copy, test keystrokes, technical identifiers, and malformed extraction code expressions.

---

### Exclusion 10: `chat.lbl.asclmlsac`

- **Extracted String / Expression:** **`"asclmlsac"`**
- **Outcome:** **`REJECT`**
- **Classification:** `EXCLUDE_NON_USER_FACING`
- **Platforms Involved:** android
- **Source Files:** `app/src/main/res/layout/message_reply_layout.xml`
- **Reviewer Rationale:** Explicit human reviewer decision rejecting non-user-facing dummy content, design-time mock copy, test keystrokes, technical identifiers, and malformed extraction code expressions.

---

### Exclusion 11: `chat.lbl.asckamc`

- **Extracted String / Expression:** **`"#asckamc"`**
- **Outcome:** **`REJECT`**
- **Classification:** `EXCLUDE_NON_USER_FACING`
- **Platforms Involved:** android
- **Source Files:** `app/src/main/res/layout/message_reply_layout.xml`
- **Reviewer Rationale:** Explicit human reviewer decision rejecting non-user-facing dummy content, design-time mock copy, test keystrokes, technical identifiers, and malformed extraction code expressions.

---

### Exclusion 12: `core.lbl.test`

- **Extracted String / Expression:** **`"test"`**
- **Outcome:** **`REJECT`**
- **Classification:** `EXCLUDE_NON_USER_FACING`
- **Platforms Involved:** android
- **Source Files:** `app/src/main/res/layout/notification_list_items.xml, app/src/main/res/layout/notification_list_items.xml`
- **Reviewer Rationale:** Explicit human reviewer decision rejecting non-user-facing dummy content, design-time mock copy, test keystrokes, technical identifiers, and malformed extraction code expressions.

---

### Exclusion 13: `core.lbl.textview`

- **Extracted String / Expression:** **`"TextView"`**
- **Outcome:** **`REJECT`**
- **Classification:** `EXCLUDE_NON_USER_FACING`
- **Platforms Involved:** android
- **Source Files:** `app/src/main/res/layout/tag_item_details.xml`
- **Reviewer Rationale:** Explicit human reviewer decision rejecting non-user-facing dummy content, design-time mock copy, test keystrokes, technical identifiers, and malformed extraction code expressions.

---

### Exclusion 14: `navigation.acc.nonotificationcontentdesc`

- **Extracted String / Expression:** **`"noNotificationContentDesc"`**
- **Outcome:** **`REJECT`**
- **Classification:** `EXCLUDE_NON_USER_FACING`
- **Platforms Involved:** android
- **Source Files:** `app/src/main/res/menu/home_menu.xml`
- **Reviewer Rationale:** Explicit human reviewer decision rejecting non-user-facing dummy content, design-time mock copy, test keystrokes, technical identifiers, and malformed extraction code expressions.

---

### Exclusion 15: `navigation.menu.home_menu`

- **Extracted String / Expression:** **`"Home_Menu"`**
- **Outcome:** **`REJECT`**
- **Classification:** `EXCLUDE_NON_USER_FACING`
- **Platforms Involved:** android
- **Source Files:** `app/src/main/res/menu/home_menu.xml`
- **Reviewer Rationale:** Explicit human reviewer decision rejecting non-user-facing dummy content, design-time mock copy, test keystrokes, technical identifiers, and malformed extraction code expressions.

---

### Exclusion 16: `core.alert_msg.html_fromhtml_font_color`

- **Extracted String / Expression:** **`"Html.fromHtml(\"<font color='#000000'>Your user role is currently set to view only. To change your user role, please contact the project owner or moderator.</font>"`**
- **Outcome:** **`REJECT`**
- **Classification:** `EXTRACTION_DEFECT`
- **Platforms Involved:** android
- **Source Files:** `app/src/main/java/com/pcg/ethos/utils/EthosAuthenticationUtils.java`
- **Reviewer Rationale:** Explicit human reviewer decision rejecting non-user-facing dummy content, design-time mock copy, test keystrokes, technical identifiers, and malformed extraction code expressions.

---
