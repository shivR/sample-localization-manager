# Researcher Content: Architecture & Storage Design

## 1. Scope & Purpose

This directory establishes the dedicated storage, governance, and versioning model for **Researcher-Authored Content** within EthOS.

In qualitative research, study prompts, survey questions, moderator greeting messages, and participant tour guides are created dynamically by researchers/moderators per project/study. They must be decoupled from the global mobile application UI bundles (`locales/*/bundle.json`), which govern static application chrome, buttons, navigation, and system alerts.

---

## 2. Segregated Catalog

The 80 researcher-authored keys identified in the Phase 3.1.1 Architecture Audit are cataloged in [`catalog.json`](./catalog.json).

### Content Subcategories:
1. **Survey Questions & Option Templates (32 keys)**:
   - Dynamic question placeholders (`surveys.lbl.question`)
   - Likert/rating emotion options (`surveys.lbl.happy`, `sad`, `bewildered`, `angry`, `shy`, `hopeful`)
   - Custom option choices (`surveys.lbl.other_please_specify`, `surveys.lbl.none_of_the_above`)
   - Question type templates (`localizationresources.txt.single_choice_question`, `matrix_question`, `range_survey`)
2. **Moderator Communications & Lifecycle Broadcasts (5 keys)**:
   - Moderator greeting dialogs (`chat.dialog_msg.hi_i_ll_be`, `localizationresources.txt.moderator_msg`)
   - Project pause notices (`chat.alert_title.projectpausedmessage`)
   - Task completion prompts (`localizationresources.txt.notodotasksmessage`)
3. **Participant Guided Tour Steps (21 keys)**:
   - Step-by-step onboarding walkthrough (`localizationresources.txt.guide1` through `guide20`, `help.lbl.1_click_open_to`)
4. **Study & Project Metadata Placeholders (8 keys)**:
   - Storyboard/layout mock study names and descriptions (`projectmanagement.lbl.food_project`, `it_will_uncover_how`, `navigation.lbl.the_food_project`, `navigation.lbl.project_owner_siamack`)
5. **Task Prompts & Due-Date Header Templates (14 keys)**:
   - Due date string templates (`singlechoiceduestr`, `multiplechoiceduestr`, `screenrecordingduestr`)
   - Specific recording instructions (`reccordingbody1text`, `reccordingbody3text`, `screenrecordinginfo1`, `please_describe_and_explain`)

---

## 3. Storage & Versioning Architecture (Roadmap Design)

### Dynamic Delivery Architecture:
- **Separation of Concerns**: Global UI bundles update with app releases over-the-air via Firebase Storage; Researcher Content is delivered dynamically at runtime via the EthOS Study API per project.
- **Study-Scoped Versioning**: Rather than a single monolithic semver release, researcher content is versioned per `study_id` or `survey_id` (`studies/{study_id}/locales/{locale}/content.json`).
- **Translation Workflow**: Researchers author content in their native language in the EthOS Web CMS; translations are requested on-demand per active study market rather than statically bundled into mobile client binaries.
- **Client Fallback**: If a study has not been localized into a participant's preferred language, the client falls back to the researcher's original authoring language (default: English).

---

## 4. Invariants

- **Zero Researcher Strings in Global UI Bundles**: Mobile bundles (`locales/*/bundle.json`) contain strictly the 509 eligible `GLOBAL_UI` keys.
- **No Translation Generation in Phase 3.1.1**: Consistent with audit instructions, no AI or machine translations are generated for researcher content in this phase.
