# EthOS Phase 3.2.1: Existing Translation Reconciliation Report

**Workspace:** `/Users/shivvaishnav/Documents/Projects/ethos/`  
**Repository:** `ethos-localization`  
**Execution Date:** November 9, 2026  
**Baseline Git Commit:** `e948ce6`  
**Strict Policy:** 100% Native Mobile Repository Resources. Zero AI, LLM, or MT generation.

---

## 1. Executive Summary

In Phase 3.2.1, the centralized localization store was populated using **ONLY** translations already available in the existing `iosv2` and `androidv2` repositories. No machine translation, OpenAI, Gemini, or synthetic translations were used.

A comprehensive read-only scan across both mobile applications discovered:
- **iOS Repository (`iosv2`):** Legacy translations for the four target locales (`id`, `vi`, `th`, `pl`) reside in `JSQMessagesAssets.bundle`, providing 3 verified core chat actions/labels.
- **Android Repository (`androidv2`):** Active resource directories (`res/values-*/`) support German, Spanish, French, Hindi, Italian, Japanese, Korean, Dutch, Portuguese, and Chinese. A preserved legacy resource directory (`app/src/Language Backup/`) contains complete localized string tables for Polish (`values-pl/strings.xml`, 176 strings) and Thai (`values-th/strings.xml`, 176 strings), while Indonesian and Vietnamese have no legacy Android translations.

### Actual Existing Translation Coverage Summary

| Locale | Language | Total Keys | Existing Reused | Needs Review | Total Populated | Pending Keys | Actual Coverage |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **en** | English (Source) | 509 | 509 | 0 | 509 | 0 | **100.00%** |
| **id** | Indonesian | 509 | 3 | 0 | 3 | 506 | **0.59%** |
| **vi** | Vietnamese | 509 | 3 | 0 | 3 | 506 | **0.59%** |
| **th** | Thai | 509 | 40 | 8 | 48 | 461 | **9.43%** |
| **pl** | Polish | 509 | 40 | 8 | 48 | 461 | **9.43%** |

---

## 2. Methodology & Ingestion Workflow

```mermaid
flowchart TD
    subgraph Repositories["Mobile Repositories (Read-Only)"]
        iOS["iosv2: JSQMessagesAssets.bundle (id, vi, th, pl)"]
        Android["androidv2: app/src/Language Backup (pl, th)"]
    end

    subgraph Reconciliation["Reconciliation Engine"]
        Match["Semantic Mapping & Native Key Correspondence"]
        Check["Context & English Source Hash Verification"]
        Classify{"Text Drift / Conflict Check"}
    end

    subgraph Store["Central Translation Store"]
        Ex["EXISTING_TRANSLATION (Exact Context Match)"]
        Rev["NEEDS_REVIEW (Source Drift / Context Ambiguity)"]
        Pend["NOT_TRANSLATED (Pending Queue for Human Translators)"]
    end

    iOS --> Match
    Android --> Match
    Match --> Check
    Check --> Classify
    Classify -->|Exact Source Match| Ex
    Classify -->|Source Text Drift| Rev
    Classify -->|No Translation Found| Pend
```

1. **Source Correspondence:** Each of the 509 `GLOBAL_UI` semantic keys was matched against native resource keys declared in its `references.ios` and `references.android` provenance entries.
2. **Strict Identity Rule:** Strings were never matched solely because their English text was identical; an explicit native resource key link was required.
3. **Pilot Fixture Preservation:** The 80 pilot drafts generated in Phase 3.2 were extracted and preserved in `translation-store/fixtures/phase-3.2-pilot-fixtures.json` and logged in each record's `change_history`. They are completely excluded from production existing-translation metrics.

---

## 3. Detailed Cross-Platform Findings

### 3.1 iOS Reused Translations (All 4 Target Locales)
All four target locales successfully ingested 3 core action keys from `JSQMessages.strings`:
- `chat.composer.send`:
  - `id`: `"Kirim"`
  - `vi`: `"Gửi"`
  - `th`: `"ส่ง"`
  - `pl`: `"Wyślij"`
- `chat.txt.load_earlier_messages`:
  - `id`: `"Muat Pesan Sebelumnya"`
  - `vi`: `"Tải thêm tin nhắn"`
  - `th`: `"โหลดข้อความก่อนหน้า"`
  - `pl`: `"Otwórz wcześniejsze wiadomości"`
- `chat.txt.new_message`:
  - `id`: `"Pesan Baru"`
  - `vi`: `"Tin nhắn mới"`
  - `th`: `"ข้อความใหม่"`
  - `pl`: `"Nowa wiadomość"`

### 3.2 Android Reused Translations (Thai & Polish)
Android provided 45 matching keys from `Language Backup`:
- **37 Exact Matches (`EXISTING_TRANSLATION`):** English source text in the backup matched the approved catalog source text exactly. Examples include:
  - `common.btn.cancel` ("Cancel") -> PL: `"Anuluj"`, TH: `"ยกเลิก"`
  - `common.action.done` ("Done") -> PL: `"Gotowe"`, TH: `"เสร็จสิ้น"`
  - `chat.media_type.photo` ("Photo") -> PL: `"Zdjęcie"`, TH: `"รูปภาพ"`
  - `chat.media_type.video` ("Video") -> PL: `"Wideo"`, TH: `"วีดีโอ"`
  - `auth.field.hint_email` ("Email") -> PL: `"E-mail"`, TH: `"อีเมล์"`
  - `authentication.lbl.forgotpassword` ("Forgot Password") -> PL: `"Zapomniałem hasła"`, TH: `"ลืมรหัสผ่าน"`
  - `navigation.lbl.logout` ("Logout") -> PL: `"Wyloguj"`, TH: `"ออกจากระบบ"`
  - `navigation.lbl.projects` ("Projects") -> PL: `"Projekty"`, TH: `"งาน"`
  - `navigation.btn.tasks` ("Tasks") -> PL: `"Zadania"`, TH: `"งาน"`
- **8 Context Drift Keys (`NEEDS_REVIEW`):** English source text in the backup drifted compared to the canonical catalog text:
  1. `common.btn.submit`: Catalog EN `"Submit"`, Backup EN `"Send"` (PL: `"Wyślij"`, TH: `"ส่ง"`)
  2. `navigation.alert_msg.exitapp`: Catalog EN `"Are you sure you want to logout of EthOS?"`, Backup EN `"Are you sure? Logout this Application"` (PL: `"Jesteś pewny? Wyloguj tę Aplikacja"`, TH: `"คุณแน่ใจไหม? ออกจากระบบแอพลิเคชันนี้"`)
  3. `core.lbl.techsupport`: Catalog EN `"Contact Tech Support"`, Backup EN `"Tech Support"` (PL: `"Wsparcie techniczne"`, TH: `"การสนับสนุนทางเทคนิค"`)
  4. `projectmanagement.alert_title.error_invalid_email`: Catalog EN `"Enter a valid email"`, Backup EN `"This email address is invalid"` (PL: `"Ten adres email jest nieprawidłowy"`, TH: `"ที่อยู่อีเมลนี้ไม่ถูกต้อง"`)
  5. `projectmanagement.alert_title.enteremailaddress`: Catalog EN `"Enter an email"`, Backup EN `"Please enter the Email details.."` (PL: `"Prosimy o e-mail .."`, TH: `"กรุณากรอกรายละเอียดอีเมล์ .."`)
  6. `navigation.menu.language`: Catalog EN `"Languages"`, Backup EN `"Language"` (PL: `"Język"`, TH: `"ภาษา"`)
  7. `localizationresources.txt.termsconditions`: Redundant Polish phrasing (`"warunki, warunki \ n"`)
  8. `mediacapture.btn.dummy_button`: Catalog EN `"@dummy_button"`, Backup EN `"Dummy Button"`
- **1 Rejected Semantic Mismatch:**
  - `localizationresources.txt.app_name_2`: Native key `app_name` in third-party library `hbrecorder` was mapped to `"EthOS"` in backup (`"Etos"`/`"ร๊อค"`). Because `app_name_2` represents HBRecorder, reusing EthOS app name was rejected. Kept `NOT_TRANSLATED`.

---

## 4. Conflict Analysis

1. **Direct Cross-Platform Text Discrepancies:** **0**  
   Because iOS and Android existing resources cover non-overlapping key sets for target locales, there were zero instances where iOS and Android provided conflicting translations for the same key.
2. **Source Text Drift Discrepancies:** **8**  
   Documented above and captured in `reports/translation-conflicts.json`.
3. **Semantic Mismatches:** **1**  
   Rejected and kept untranslated.

---

## 5. Pending Translation Queues

Structured pending translation queues have been established in `translation-store/pending/`:
- `translation-store/pending/id.json` (506 pending keys)
- `translation-store/pending/vi.json` (506 pending keys)
- `translation-store/pending/th.json` (461 pending keys)
- `translation-store/pending/pl.json` (461 pending keys)
- `translation-store/pending/README.md` (Workflow guide for manual translation and validation CLI)

Each pending record contains full contextual metadata, module information, source references, placeholder declarations, review notes, and an empty `human_translation: null` field ready for human translators.

A dedicated validation CLI (`scripts/translation/apply_human_translations.py`) allows ingesting and validating human translations prior to approval.
