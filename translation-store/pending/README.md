# EthOS Manual Human Translation Workflow Guide

This directory contains the pending translation queues for the EthOS centralized localization system.

## 1. Directory Structure

```text
translation-store/pending/
├── README.md               # This workflow guide
├── id.json                 # Indonesian pending translation queue (506 keys)
├── vi.json                 # Vietnamese pending translation queue (506 keys)
├── th.json                 # Thai pending translation queue (461 keys)
└── pl.json                 # Polish pending translation queue (461 keys)
```

## 2. Queue Record Structure

Each queue JSON file contains an array of pending translation records in `pending_records`. Each record is structured as follows:

```json
{
  "semantic_key": "auth.field.hint_email",
  "source_text": "Email",
  "module": "Authentication",
  "description": "Email address input placeholder in login and registration flows",
  "placeholders": [],
  "source_references": {
    "ios": [
      {
        "file_path": "en.lproj/Localizable.strings",
        "native_key": "Email",
        "line_number": 120
      }
    ],
    "android": [
      {
        "file_path": "app/src/main/res/values/strings.xml",
        "native_key": "login_prompt_email",
        "line_number": 88
      }
    ]
  },
  "current_status": "NOT_TRANSLATED",
  "review_notes": "Pending professional human translation",
  "human_translation": null
}
```

## 3. Human Translator Instructions

1. **Do not modify keys or metadata:** Never modify the `semantic_key`, `source_text`, `module`, or `placeholders` fields.
2. **Provide Translation:** Enter the localized translation string directly into the `"human_translation"` field (replace `null` with `"Your translated string"`).
3. **Preserve Placeholders:** If `placeholders` are declared, ensure every placeholder token (e.g. `%@`, `%1$s`, `%d`, `{0}`) appears with identical formatting in the target translation.
4. **Adhere to Product Glossary:** Preserve registered product names (e.g., "EthOS") untranslated unless explicit regional branding guidelines specify otherwise.
5. **Character Encoding:** Files must remain encoded in strict UTF-8 with standard NFC normalization.

## 4. Ingestion & Validation CLI

A dedicated validation CLI is provided in `scripts/translation/apply_human_translations.py`. It verifies all supplied translations against schema rules, placeholder compatibility, and source hash parity before updating the bundle.

### Dry-Run Validation (No Files Modified)

To check whether human-supplied translations in a pending queue file are valid:

```bash
python3 scripts/translation/apply_human_translations.py --locale pl --input translation-store/pending/pl.json --dry-run
```

### Apply Approved Translations to Translation Store

Once validation passes and translations are reviewed:

```bash
python3 scripts/translation/apply_human_translations.py --locale pl --input translation-store/pending/pl.json --reviewer "linguist_name" --apply
```

This command will:
1. Validate every completed `human_translation` entry.
2. Check placeholder preservation and character integrity.
3. Update `translation-store/locales/{locale}/bundle.json` with `translator_type: "HUMAN"` and reviewer metadata.
4. Remove translated items from the pending queue.
5. Atomically recalculate bundle payload hash and update `translation-store/metadata/translation-status.json`.
6. Run the full validation suite (`scripts/translation/validate_bundles.py`) to confirm zero regressions.
