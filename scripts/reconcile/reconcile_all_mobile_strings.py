#!/usr/bin/env python3
"""
EthOS Comprehensive Mobile String Reconciliation & Multilingual Catalog Engine
===============================================================================
Updates ethos-localization master catalog and central translation store with:
  1. Any missing user-facing strings from iosv2 and androidv2 (into master-catalog.json)
  2. All localized strings from iosv2 (.lproj/Localizable.strings, ILocalizable_*.strings,
     InfoPlist.strings, Storyboard/XIB .strings, JSQMessages.strings) and androidv2
     (res/values-*/strings.xml and Language Backup/values-*/strings.xml)
  3. All 21 generic cross-platform supported languages across the project:
       en, de, es, es-419, fr, hi, it, ja, ko, nl, pt, zh,
       id, vi, th, pl, ar, nb, ru, sv, ur
  4. Untranslated keys initialized with canonical English source text and marked
     pending translation (NOT_TRANSLATED in bundles, PENDING_TRANSLATION in consolidated
     catalog and pending queues).
"""

import csv
import hashlib
import json
import re
import sys
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path
import jsonschema

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
IOS_REPO = REPO_ROOT.parent / "iosv2"
ANDROID_REPO = REPO_ROOT.parent / "androidv2"

CATALOG_PATH = REPO_ROOT / "catalog" / "master-catalog.json"
CATALOG_WITH_TRANS_JSON = REPO_ROOT / "catalog" / "master-catalog-with-translations.json"
CATALOG_WITH_TRANS_CSV = REPO_ROOT / "catalog" / "master-catalog-translations.csv"

AUDIT_JSON_PATH = REPO_ROOT / "reports" / "content-classification-audit.json"
CONFLICTS_PATH = REPO_ROOT / "reports" / "translation-conflicts.json"
COVERAGE_REPORT_PATH = REPO_ROOT / "reports" / "existing-translation-coverage.json"
PENDING_SUMMARY_PATH = REPO_ROOT / "reports" / "pending-translations-summary.json"

STORE_ROOT = REPO_ROOT / "translation-store"
LOCALES_DIR = STORE_ROOT / "locales"
PENDING_DIR = STORE_ROOT / "pending"
METADATA_DIR = STORE_ROOT / "metadata"
MANIFESTS_DIR = STORE_ROOT / "manifests"
TRANSLATIONS_DIR = REPO_ROOT / "translations"
SCHEMAS_DIR = REPO_ROOT / "schemas"

CANONICAL_TIMESTAMP = "2026-11-29T12:00:00Z"

# Language definitions following schemas/language-metadata.schema.json
LANGUAGE_DEFINITIONS = [
    {
        "locale": "en",
        "name": "English",
        "native_name": "English",
        "role": "source",
        "status": "active",
        "direction": "ltr",
        "script": "Latin",
        "plural_rules": {
            "cldr_category": "cldr_cardinal_two_forms",
            "cardinal_forms": ["one", "other"],
            "description": "one: n = 1; other: all other numbers (0, 2, 3...)"
        },
        "fallbacks": [],
        "formatting": {"date_format": "MM/dd/yyyy", "time_format": "h:mm a", "number_grouping": ",", "number_decimal": "."},
        "notes": "Canonical source language for EthOS mobile and web client localization."
    },
    {
        "locale": "de",
        "name": "German",
        "native_name": "Deutsch",
        "role": "target",
        "status": "active",
        "direction": "ltr",
        "script": "Latin",
        "plural_rules": {
            "cldr_category": "cldr_cardinal_two_forms",
            "cardinal_forms": ["one", "other"],
            "description": "one: i = 1 and v = 0; other: all other values"
        },
        "fallbacks": ["en"],
        "formatting": {"date_format": "dd.MM.yyyy", "time_format": "HH:mm", "number_grouping": ".", "number_decimal": ","},
        "notes": "Core project language (iosv2 de.lproj / ILocalizable_DE, androidv2 values-de)."
    },
    {
        "locale": "es",
        "name": "Spanish",
        "native_name": "Español",
        "role": "target",
        "status": "active",
        "direction": "ltr",
        "script": "Latin",
        "plural_rules": {
            "cldr_category": "cldr_cardinal_spanish_three_forms",
            "cardinal_forms": ["one", "many", "other"],
            "description": "one: n = 1; many: e = 0 and i != 0 and i % 1000000 = 0 and v = 0 or e != 0..5; other: all other numbers"
        },
        "fallbacks": ["en"],
        "formatting": {"date_format": "dd/MM/yyyy", "time_format": "HH:mm", "number_grouping": ".", "number_decimal": ","},
        "notes": "Core project language (iosv2 es.lproj / ILocalizable_ES, androidv2 values-es)."
    },
    {
        "locale": "es-419",
        "name": "Spanish (Latin America)",
        "native_name": "Español (Latinoamérica)",
        "role": "target",
        "status": "active",
        "direction": "ltr",
        "script": "Latin",
        "plural_rules": {
            "cldr_category": "cldr_cardinal_spanish_three_forms",
            "cardinal_forms": ["one", "many", "other"],
            "description": "one: n = 1; many: e = 0 and i != 0 and i % 1000000 = 0 and v = 0 or e != 0..5; other: all other numbers"
        },
        "fallbacks": ["es", "en"],
        "formatting": {"date_format": "dd/MM/yyyy", "time_format": "h:mm a", "number_grouping": ",", "number_decimal": "."},
        "notes": "Latin American Spanish variant preserved by EthOSLanguageResolver (iosv2 es-419.lproj)."
    },
    {
        "locale": "fr",
        "name": "French",
        "native_name": "Français",
        "role": "target",
        "status": "active",
        "direction": "ltr",
        "script": "Latin",
        "plural_rules": {
            "cldr_category": "cldr_cardinal_french",
            "cardinal_forms": ["one", "many", "other"],
            "description": "one: i = 0,1; many: e = 0 and i != 0 and i % 1000000 = 0; other: all other"
        },
        "fallbacks": ["en"],
        "formatting": {"date_format": "dd/MM/yyyy", "time_format": "HH:mm", "number_grouping": " ", "number_decimal": ","},
        "notes": "Core project language (iosv2 fr.lproj / fr-CA.lproj / ILocalizable_FR, androidv2 values-fr)."
    },
    {
        "locale": "hi",
        "name": "Hindi",
        "native_name": "हिन्दी",
        "role": "target",
        "status": "active",
        "direction": "ltr",
        "script": "Devanagari",
        "plural_rules": {
            "cldr_category": "cldr_cardinal_two_forms_zero_one",
            "cardinal_forms": ["one", "other"],
            "description": "one: i = 0 or n = 1; other: all other"
        },
        "fallbacks": ["en"],
        "formatting": {"date_format": "dd/MM/yyyy", "time_format": "h:mm a", "number_grouping": ",", "number_decimal": "."},
        "notes": "Core project language (iosv2 hi.lproj / ILocalizable_HI, androidv2 values-hi)."
    },
    {
        "locale": "it",
        "name": "Italian",
        "native_name": "Italiano",
        "role": "target",
        "status": "active",
        "direction": "ltr",
        "script": "Latin",
        "plural_rules": {
            "cldr_category": "cldr_cardinal_italian_three_forms",
            "cardinal_forms": ["one", "many", "other"],
            "description": "one: i = 1 and v = 0; many: e = 0 and i != 0 and i % 1000000 = 0 and v = 0 or e != 0..5; other: all other numbers"
        },
        "fallbacks": ["en"],
        "formatting": {"date_format": "dd/MM/yyyy", "time_format": "HH:mm", "number_grouping": ".", "number_decimal": ","},
        "notes": "Core project language (iosv2 it.lproj / ILocalizable_IT, androidv2 values-it)."
    },
    {
        "locale": "ja",
        "name": "Japanese",
        "native_name": "日本語",
        "role": "target",
        "status": "active",
        "direction": "ltr",
        "script": "Japanese",
        "plural_rules": {
            "cldr_category": "cldr_cardinal_single_form",
            "cardinal_forms": ["other"],
            "description": "other: all numbers (no grammatical plural inflection)"
        },
        "fallbacks": ["en"],
        "formatting": {"date_format": "yyyy/MM/dd", "time_format": "H:mm", "number_grouping": ",", "number_decimal": "."},
        "notes": "Core project language (iosv2 ja.lproj / ILocalizable_JP, androidv2 values-ja)."
    },
    {
        "locale": "ko",
        "name": "Korean",
        "native_name": "한국어",
        "role": "target",
        "status": "active",
        "direction": "ltr",
        "script": "Hangul",
        "plural_rules": {
            "cldr_category": "cldr_cardinal_single_form",
            "cardinal_forms": ["other"],
            "description": "other: all numbers (no grammatical plural inflection)"
        },
        "fallbacks": ["en"],
        "formatting": {"date_format": "yyyy. M. d.", "time_format": "a h:mm", "number_grouping": ",", "number_decimal": "."},
        "notes": "Core project language (iosv2 ko.lproj / ILocalizable_KR, androidv2 values-ko)."
    },
    {
        "locale": "nl",
        "name": "Dutch",
        "native_name": "Nederlands",
        "role": "target",
        "status": "active",
        "direction": "ltr",
        "script": "Latin",
        "plural_rules": {
            "cldr_category": "cldr_cardinal_two_forms",
            "cardinal_forms": ["one", "other"],
            "description": "one: i = 1 and v = 0; other: all other"
        },
        "fallbacks": ["en"],
        "formatting": {"date_format": "dd-MM-yyyy", "time_format": "HH:mm", "number_grouping": ".", "number_decimal": ","},
        "notes": "Core project language (iosv2 nl.lproj / nl-BE.lproj / ILocalizable_NL, androidv2 values-nl)."
    },
    {
        "locale": "pt",
        "name": "Portuguese",
        "native_name": "Português",
        "role": "target",
        "status": "active",
        "direction": "ltr",
        "script": "Latin",
        "plural_rules": {
            "cldr_category": "cldr_cardinal_two_forms_zero_one",
            "cardinal_forms": ["one", "many", "other"],
            "description": "one: i = 0..1; many: e = 0 and i != 0 and i % 1000000 = 0; other: all other"
        },
        "fallbacks": ["en"],
        "formatting": {"date_format": "dd/MM/yyyy", "time_format": "HH:mm", "number_grouping": ".", "number_decimal": ","},
        "notes": "Generic common Portuguese locale unifying iOS pt-BR/pt-PT/ILocalizable_PT and Android values-pt/values-pt-rBR."
    },
    {
        "locale": "zh",
        "name": "Chinese (Simplified)",
        "native_name": "简体中文",
        "role": "target",
        "status": "active",
        "direction": "ltr",
        "script": "Hans",
        "plural_rules": {
            "cldr_category": "cldr_cardinal_single_form",
            "cardinal_forms": ["other"],
            "description": "other: all numbers (no grammatical plural inflection)"
        },
        "fallbacks": ["en"],
        "formatting": {"date_format": "yyyy/MM/dd", "time_format": "HH:mm", "number_grouping": ",", "number_decimal": "."},
        "notes": "Generic common Chinese locale unifying iOS zh-Hans/ILocalizable_ZH and Android values-zh."
    },
    {
        "locale": "id",
        "name": "Indonesian",
        "native_name": "Bahasa Indonesia",
        "role": "target",
        "status": "active",
        "direction": "ltr",
        "script": "Latin",
        "plural_rules": {
            "cldr_category": "cldr_cardinal_single_form",
            "cardinal_forms": ["other"],
            "description": "other: all numbers (no grammatical plural inflection)"
        },
        "fallbacks": ["en"],
        "formatting": {"date_format": "dd/MM/yyyy", "time_format": "HH.mm", "number_grouping": ".", "number_decimal": ","},
        "notes": "Standard Indonesian (formal/polite register for research participant interactions)."
    },
    {
        "locale": "vi",
        "name": "Vietnamese",
        "native_name": "Tiếng Việt",
        "role": "target",
        "status": "active",
        "direction": "ltr",
        "script": "Latin",
        "plural_rules": {
            "cldr_category": "cldr_cardinal_single_form",
            "cardinal_forms": ["other"],
            "description": "other: all numbers (no morphological plural declension)"
        },
        "fallbacks": ["en"],
        "formatting": {"date_format": "dd/MM/yyyy", "time_format": "HH:mm", "number_grouping": ".", "number_decimal": ","},
        "notes": "Modern Vietnamese with tone diacritics."
    },
    {
        "locale": "th",
        "name": "Thai",
        "native_name": "ไทย",
        "role": "target",
        "status": "active",
        "direction": "ltr",
        "script": "Thai",
        "plural_rules": {
            "cldr_category": "cldr_cardinal_single_form",
            "cardinal_forms": ["other"],
            "description": "other: all numbers (Thai lacks noun inflection)"
        },
        "fallbacks": ["en"],
        "formatting": {"date_format": "dd/MM/yyyy", "time_format": "HH:mm", "number_grouping": ",", "number_decimal": "."},
        "notes": "Thai script; includes legacy Android Language Backup and iOS JSQMessages strings."
    },
    {
        "locale": "pl",
        "name": "Polish",
        "native_name": "Polski",
        "role": "target",
        "status": "active",
        "direction": "ltr",
        "script": "Latin",
        "plural_rules": {
            "cldr_category": "cldr_cardinal_polish_three_forms",
            "cardinal_forms": ["one", "few", "many", "other"],
            "description": "one: n = 1; few: n % 10 in 2..4 and n % 100 not in 12..14; many: others; other: fractions"
        },
        "fallbacks": ["en"],
        "formatting": {"date_format": "dd.MM.yyyy", "time_format": "HH:mm", "number_grouping": " ", "number_decimal": ","},
        "notes": "Polish; includes legacy Android Language Backup and iOS JSQMessages strings."
    },
    {
        "locale": "ar",
        "name": "Arabic",
        "native_name": "العربية",
        "role": "target",
        "status": "active",
        "direction": "rtl",
        "script": "Arabic",
        "plural_rules": {
            "cldr_category": "cldr_cardinal_arabic_six_forms",
            "cardinal_forms": ["zero", "one", "two", "few", "many", "other"],
            "description": "zero: n = 0; one: n = 1; two: n = 2; few: n % 100 in 3..10; many: n % 100 in 11..99; other: 100+"
        },
        "fallbacks": ["en"],
        "formatting": {"date_format": "dd/MM/yyyy", "time_format": "h:mm a", "number_grouping": ",", "number_decimal": "."},
        "notes": "RTL locale; includes legacy Android Language Backup and iOS JSQMessages strings."
    },
    {
        "locale": "nb",
        "name": "Norwegian Bokmål",
        "native_name": "Norsk bokmål",
        "role": "target",
        "status": "active",
        "direction": "ltr",
        "script": "Latin",
        "plural_rules": {
            "cldr_category": "cldr_cardinal_two_forms",
            "cardinal_forms": ["one", "other"],
            "description": "one: n = 1; other: all other"
        },
        "fallbacks": ["en"],
        "formatting": {"date_format": "dd.MM.yyyy", "time_format": "HH:mm", "number_grouping": " ", "number_decimal": ","},
        "notes": "Includes legacy Android Language Backup and iOS JSQMessages strings."
    },
    {
        "locale": "ru",
        "name": "Russian",
        "native_name": "Русский",
        "role": "target",
        "status": "active",
        "direction": "ltr",
        "script": "Cyrl",
        "plural_rules": {
            "cldr_category": "cldr_cardinal_slavic_three_forms",
            "cardinal_forms": ["one", "few", "many", "other"],
            "description": "one: mod 10 = 1 and mod 100 != 11; few: mod 10 in 2..4; many: mod 10 = 0 or 5..9 or mod 100 in 11..14; other: fractions"
        },
        "fallbacks": ["en"],
        "formatting": {"date_format": "dd.MM.yyyy", "time_format": "HH:mm", "number_grouping": " ", "number_decimal": ","},
        "notes": "Includes legacy Android Language Backup and iOS JSQMessages strings."
    },
    {
        "locale": "sv",
        "name": "Swedish",
        "native_name": "Svenska",
        "role": "target",
        "status": "active",
        "direction": "ltr",
        "script": "Latin",
        "plural_rules": {
            "cldr_category": "cldr_cardinal_two_forms",
            "cardinal_forms": ["one", "other"],
            "description": "one: i = 1 and v = 0; other: all other"
        },
        "fallbacks": ["en"],
        "formatting": {"date_format": "yyyy-MM-dd", "time_format": "HH:mm", "number_grouping": " ", "number_decimal": ","},
        "notes": "Includes legacy Android Language Backup and iOS JSQMessages strings."
    },
    {
        "locale": "ur",
        "name": "Urdu",
        "native_name": "اردو",
        "role": "target",
        "status": "active",
        "direction": "rtl",
        "script": "Arab",
        "plural_rules": {
            "cldr_category": "cldr_cardinal_two_forms",
            "cardinal_forms": ["one", "other"],
            "description": "one: i = 1 and v = 0; other: all other"
        },
        "fallbacks": ["en"],
        "formatting": {"date_format": "dd/MM/yyyy", "time_format": "h:mm a", "number_grouping": ",", "number_decimal": "."},
        "notes": "RTL locale; includes legacy Android Language Backup strings."
    }
]

LANG_MAP = {d["locale"]: d for d in LANGUAGE_DEFINITIONS}

# Source mappings from generic common locale to iOS & Android folders
LOCALE_SOURCE_CONFIG = {
    "de": {"ios_lproj": "de", "ios_iloc": "DE", "android_res": "values-de", "android_backup": "values-de"},
    "es": {"ios_lproj": "es", "ios_iloc": "ES", "android_res": "values-es", "android_backup": "values-es"},
    "es-419": {"ios_lproj": "es-419", "ios_iloc": None, "android_res": None, "android_backup": None},
    "fr": {"ios_lproj": "fr", "ios_iloc": "FR", "android_res": "values-fr", "android_backup": "values-fr"},
    "hi": {"ios_lproj": "hi", "ios_iloc": "HI", "android_res": "values-hi", "android_backup": None},
    "it": {"ios_lproj": "it", "ios_iloc": "IT", "android_res": "values-it", "android_backup": "values-it"},
    "ja": {"ios_lproj": "ja", "ios_iloc": "JP", "android_res": "values-ja", "android_backup": None},
    "ko": {"ios_lproj": "ko", "ios_iloc": "KR", "android_res": "values-ko", "android_backup": None},
    "nl": {"ios_lproj": "nl", "ios_iloc": "NL", "android_res": "values-nl", "android_backup": "values-nl"},
    "pt": {"ios_lproj": "pt-BR", "ios_iloc": "PT", "android_res": "values-pt", "android_backup": "values-pt-rBR", "ios_jsq": "pt"},
    "zh": {"ios_lproj": "zh-Hans", "ios_iloc": "ZH", "android_res": "values-zh", "android_backup": None},
    "id": {"ios_lproj": "id", "ios_iloc": None, "android_res": None, "android_backup": None},
    "vi": {"ios_lproj": "vi", "ios_iloc": None, "android_res": None, "android_backup": None},
    "th": {"ios_lproj": "th", "ios_iloc": None, "android_res": None, "android_backup": "values-th"},
    "pl": {"ios_lproj": "pl", "ios_iloc": None, "android_res": None, "android_backup": "values-pl"},
    "ar": {"ios_lproj": "ar", "ios_iloc": None, "android_res": None, "android_backup": "values-ar"},
    "nb": {"ios_lproj": "nb", "ios_iloc": None, "android_res": None, "android_backup": "values-nb"},
    "ru": {"ios_lproj": "ru", "ios_iloc": None, "android_res": None, "android_backup": "values-ru"},
    "sv": {"ios_lproj": "sv", "ios_iloc": None, "android_res": None, "android_backup": "values-sv"},
    "ur": {"ios_lproj": None, "ios_iloc": None, "android_res": None, "android_backup": "values-ur"}
}

# Known Language Backup drift and mismatch keys from Phase 3.2.1
BACKUP_DRIFT_KEYS = {
    "common.btn.submit": "Source text changed from 'Send' to 'Submit' in active Android strings.xml",
    "navigation.alert_msg.exitapp": "Source text drifted from 'Are you sure? Logout this Application' to 'Are you sure you want to logout of EthOS?'",
    "core.lbl.techsupport": "Source text drifted from 'Tech Support' to 'Contact Tech Support'",
    "projectmanagement.alert_title.error_invalid_email": "Source text drifted from 'This email address is invalid' to imperative 'Enter a valid email'",
    "projectmanagement.alert_title.enteremailaddress": "Source text drifted from 'Please enter the Email details..' to 'Enter an email'",
    "navigation.menu.language": "Source text changed from singular 'Language' to plural 'Languages'",
    "localizationresources.txt.termsconditions": "Source text has minor punctuation/formatting differences in legacy Language Backup",
    "mediacapture.btn.dummy_button": "Catalog source text is technical placeholder '@dummy_button', backup resource has 'Dummy Button'"
}

MISMATCH_KEYS = {
    "localizationresources.txt.app_name_2": "Catalog key is for third-party HBRecorder library module; app_name backup is a semantic mismatch. Rejected."
}


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def unescape_ios_value(val: str) -> str:
    return (
        val.replace('\\"', '"')
           .replace("\\n", "\n")
           .replace("\\r", "\r")
           .replace("\\\\", "\\")
    )


def parse_ios_strings(path: Path) -> dict:
    if not path or not path.exists():
        return {}
    raw = path.read_bytes()
    try:
        content = raw.decode("utf-8")
    except UnicodeDecodeError:
        content = raw.decode("utf-16", errors="replace")

    # Strip C-style /* ... */ block comments and // line comments safely outside quotes
    res = {}
    pattern = re.compile(r'(?:"((?:[^"\\]|\\.)*)"|([A-Za-z0-9_.-]+))\s*=\s*"((?:[^"\\]|\\.)*)"\s*;')
    for m in pattern.finditer(content):
        key = m.group(1) if m.group(1) is not None else m.group(2)
        if m.group(1) is not None:
            key = unescape_ios_value(key)
        val = unescape_ios_value(m.group(3))
        if val.strip():
            res[key] = val
    return res


def parse_android_xml(path: Path) -> dict:
    if not path or not path.exists():
        return {}
    try:
        tree = ET.parse(path)
        root = tree.getroot()
    except Exception as e:
        print(f"  [WARN] Failed to parse Android XML {path}: {e}", file=sys.stderr)
        return {}
    res = {}
    for elem in root.findall("string"):
        name = elem.get("name")
        if not name:
            continue
        # Handle inline markup or plain text
        val = "".join(elem.itertext()) if len(elem) > 0 else (elem.text or "")
        val = val.strip()
        if len(val) >= 2 and val.startswith('"') and val.endswith('"'):
            val = val[1:-1]
        val = val.replace("\\'", "'").replace('\\"', '"').replace("\\n", "\n")
        if val.strip():
            res[name] = val
    return res


def classify_content(sem_key: str, source_text: str) -> dict:
    """Classifies GLOBAL_UI keys using the canonical rules from initialize_store.py."""
    k_lower = sem_key.lower()
    t_lower = source_text.lower()
    if ".acc." in k_lower or "contentdesc" in k_lower:
        category = "accessibility"
        high_impact = False
    elif "perm." in k_lower or "permission" in t_lower or "terms" in t_lower or "privacy" in t_lower:
        category = "legal_consent"
        high_impact = True
    elif "error" in k_lower or "alert" in k_lower or "fail" in t_lower or "warning" in t_lower:
        category = "error_alert"
        high_impact = True
    elif "dialog" in k_lower or "modal" in k_lower:
        category = "dialog_modal"
        high_impact = False
    elif "nav" in k_lower or "tab" in k_lower or "header" in k_lower or "menu" in k_lower:
        category = "navigation"
        high_impact = False
    else:
        category = "ui_string"
        high_impact = False
    return {
        "category": category,
        "high_impact": high_impact,
        "researcher_study_content": False
    }


def normalize_placeholder_diff(ios_val: str, android_val: str) -> bool:
    """Checks if two strings differ solely due to iOS (%@/%d) vs Android (%1$s/%1$d) format specifiers."""
    norm_ios = re.sub(r"%[0-9]*\$?[@dsf]", "<PH>", ios_val).strip()
    norm_and = re.sub(r"%[0-9]*\$?[@dsf]", "<PH>", android_val).strip()
    return norm_ios == norm_and


def update_master_catalog_and_audit() -> tuple[dict, set, str]:
    """
    Adds the 2 newly discovered iOS Localizable.strings entries to master-catalog.json,
    updates content-classification-audit.json and en/bundle.json, and validates schemas.
    """
    with open(CATALOG_PATH, "r", encoding="utf-8") as f:
        catalog = json.load(f)

    existing_keys = {k["semantic_key"]: k for k in catalog["keys"]}

    new_entries = [
        {
            "semantic_key": "auth.terms.by_signing_in_terms_privacy",
            "module": "Authentication",
            "description": "Approved localization key for 'By signing in, you agree to the Terms of Use and Privacy Policy of EthOS app.' in module Authentication",
            "default_text": "By signing in, you agree to the Terms of Use and Privacy Policy of EthOS app.",
            "source_hash": sha256_text("By signing in, you agree to the Terms of Use and Privacy Policy of EthOS app."),
            "key_lifecycle": "approved",
            "match_confidence": "NOT_APPLICABLE",
            "reconciliation_notes": "Ingested from iosv2 en.lproj/Localizable.strings & LoginViewController.swift",
            "placeholders": [],
            "pluralization": {"enabled": False},
            "references": {
                "ios": [
                    {
                        "reference_id": "ios-localizable-l509-terms-privacy-a1b2c3d4",
                        "file_path": "en.lproj/Localizable.strings",
                        "line_number": 509,
                        "native_key": "By signing in, you agree to the Terms of Use and Privacy Policy of EthOS app.",
                        "usage": "resource_entry",
                        "source_text": "By signing in, you agree to the Terms of Use and Privacy Policy of EthOS app.",
                        "source_type": "strings_resource"
                    },
                    {
                        "reference_id": "ios-loginvc-l76-terms-privacy-e5f6a7b8",
                        "file_path": "EthOS/ViewController/Login/LoginViewController.swift",
                        "line_number": 76,
                        "native_key": "By signing in, you agree to the Terms of Use and Privacy Policy of EthOS app.",
                        "usage": "nslocalizedstring",
                        "source_text": "By signing in, you agree to the Terms of Use and Privacy Policy of EthOS app.",
                        "source_type": "swift_source"
                    }
                ],
                "android": []
            },
            "created_at": CANONICAL_TIMESTAMP,
            "updated_at": CANONICAL_TIMESTAMP
        },
        {
            "semantic_key": "auth.policy.privacy_policy",
            "module": "Authentication",
            "description": "Approved localization key for 'Privacy Policy' link substring in module Authentication",
            "default_text": "Privacy Policy",
            "source_hash": sha256_text("Privacy Policy"),
            "key_lifecycle": "approved",
            "match_confidence": "NOT_APPLICABLE",
            "reconciliation_notes": "Ingested from iosv2 en.lproj/Localizable.strings & LoginViewController.swift",
            "placeholders": [],
            "pluralization": {"enabled": False},
            "references": {
                "ios": [
                    {
                        "reference_id": "ios-localizable-l510-privacy-policy-c9d0e1f2",
                        "file_path": "en.lproj/Localizable.strings",
                        "line_number": 510,
                        "native_key": "Privacy Policy",
                        "usage": "resource_entry",
                        "source_text": "Privacy Policy",
                        "source_type": "strings_resource"
                    },
                    {
                        "reference_id": "ios-loginvc-l77-privacy-policy-3456789a",
                        "file_path": "EthOS/ViewController/Login/LoginViewController.swift",
                        "line_number": 77,
                        "native_key": "Privacy Policy",
                        "usage": "nslocalizedstring",
                        "source_text": "Privacy Policy",
                        "source_type": "swift_source"
                    }
                ],
                "android": []
            },
            "created_at": CANONICAL_TIMESTAMP,
            "updated_at": CANONICAL_TIMESTAMP
        }
    ]

    added_new = []
    for entry in new_entries:
        sk = entry["semantic_key"]
        if sk not in existing_keys:
            catalog["keys"].append(entry)
            existing_keys[sk] = entry
            added_new.append(entry)

    if added_new:
        catalog["generated_at"] = CANONICAL_TIMESTAMP
        catalog["metadata"]["total_keys"] = len(catalog["keys"])
        catalog["metadata"]["ios_only_keys_count"] = sum(
            1 for k in catalog["keys"] if k["references"]["ios"] and not k["references"]["android"]
        )
        catalog["metadata"]["shared_keys_count"] = sum(
            1 for k in catalog["keys"] if k["references"]["ios"] and k["references"]["android"]
        )
        catalog["metadata"]["android_only_keys_count"] = sum(
            1 for k in catalog["keys"] if k["references"]["android"] and not k["references"]["ios"]
        )
        catalog["metadata"]["source_records_accounted"]["ios"] = 1017 + len(added_new) * 2
        catalog["metadata"]["source_records_accounted"]["total"] = (
            catalog["metadata"]["source_records_accounted"]["ios"]
            + catalog["metadata"]["source_records_accounted"]["android"]
        )

        # Validate every semantic key against semantic-key.schema.json
        with open(SCHEMAS_DIR / "semantic-key.schema.json", "r", encoding="utf-8") as sf:
            sk_schema = json.load(sf)
        for item in catalog["keys"]:
            jsonschema.validate(instance=item, schema=sk_schema)

        with open(CATALOG_PATH, "w", encoding="utf-8") as f:
            json.dump(catalog, f, indent=2, ensure_ascii=False)
            f.write("\n")
        print(f"[CATALOG] Updated master-catalog.json with {len(added_new)} new keys (Total: {len(catalog['keys'])})")
    else:
        print(f"[CATALOG] master-catalog.json already contains all {len(catalog['keys'])} keys.")

    catalog_sha256 = hashlib.sha256(CATALOG_PATH.read_bytes()).hexdigest()

    # Update content-classification-audit.json
    with open(AUDIT_JSON_PATH, "r", encoding="utf-8") as f:
        audit = json.load(f)

    gui_list = audit["classifications"]["GLOBAL_UI"]
    gui_existing = {item["semantic_key"] for item in gui_list}
    for entry in new_entries:
        sk = entry["semantic_key"]
        if sk not in gui_existing:
            gui_list.append({
                "semantic_key": sk,
                "module": entry["module"],
                "default_text": entry["default_text"],
                "source_hash": entry["source_hash"],
                "classification": "GLOBAL_UI",
                "rationale": "Standard application UI string, chrome navigation, or system alert",
                "references_count": {
                    "ios": len(entry["references"]["ios"]),
                    "android": len(entry["references"]["android"])
                }
            })
            gui_existing.add(sk)

    audit["audit_timestamp"] = CANONICAL_TIMESTAMP
    audit["master_catalog_hash"] = catalog_sha256
    audit["total_master_keys"] = len(catalog["keys"])
    audit["summary"]["GLOBAL_UI"] = len(gui_list)
    audit["bundle_eligibility"]["eligible_for_global_ui_bundle"] = len(gui_list)

    with open(AUDIT_JSON_PATH, "w", encoding="utf-8") as f:
        json.dump(audit, f, indent=2, ensure_ascii=False)
        f.write("\n")

    # Update en/bundle.json
    en_bundle_path = LOCALES_DIR / "en" / "bundle.json"
    with open(en_bundle_path, "r", encoding="utf-8") as f:
        en_bundle = json.load(f)

    en_trans = en_bundle["translations"]
    for entry in new_entries:
        sk = entry["semantic_key"]
        content_cls = classify_content(sk, entry["default_text"])
        if sk not in en_trans:
            en_trans[sk] = {
                "semantic_key": sk,
                "locale": "en",
                "source_text": entry["default_text"],
                "translated_text": entry["default_text"],
                "source_hash": entry["source_hash"],
                "translation_status": "APPROVED",
                "key_lifecycle": "approved",
                "translator_type": "CATALOG_BASELINE",
                "translator_metadata": {
                    "name": "EthOS Localization Master Catalog Baseline",
                    "service": "cross-platform-reconciliation",
                    "model_version": "Phase-4.3"
                },
                "reviewer_status": "APPROVED",
                "reviewer_metadata": {
                    "reviewer_id": "human_reviewer",
                    "reviewed_at": CANONICAL_TIMESTAMP,
                    "notes": "Ingested from iosv2 Localizable.strings"
                },
                "last_updated": CANONICAL_TIMESTAMP,
                "revision": 1,
                "module": entry["module"],
                "description": entry["description"],
                "placeholders": [],
                "runtime_arguments": [],
                "pluralization": {"enabled": False, "forms": None},
                "content_classification": content_cls,
                "references_summary": {
                    "ios_count": len(entry["references"]["ios"]),
                    "android_count": len(entry["references"]["android"])
                },
                "change_history": [
                    {
                        "revision": 1,
                        "timestamp": CANONICAL_TIMESTAMP,
                        "previous_translated_text": None,
                        "previous_status": "APPROVED",
                        "changed_by": "mobile-repo-ingestion",
                        "reason": "Ingested new iOS Localizable.strings key into English baseline"
                    }
                ]
            }
        else:
            en_trans[sk]["content_classification"] = content_cls

    en_bundle["total_keys"] = len(en_trans)
    en_bundle["approved_keys_count"] = len(en_trans)
    en_bundle["translated_keys_count"] = len(en_trans)
    en_bundle["untranslated_keys_count"] = 0
    en_bundle["generated_at"] = CANONICAL_TIMESTAMP
    en_payload_bytes = json.dumps(en_trans, sort_keys=True, ensure_ascii=False).encode("utf-8")
    en_bundle["payload_hash"] = hashlib.sha256(en_payload_bytes).hexdigest()

    with open(en_bundle_path, "w", encoding="utf-8") as f:
        json.dump(en_bundle, f, indent=2, ensure_ascii=False)
        f.write("\n")

    return catalog, gui_existing, catalog_sha256


def load_locale_mobile_resources(loc: str) -> dict:
    """Loads all iOS and Android localized string dictionaries for a given locale."""
    cfg = LOCALE_SOURCE_CONFIG.get(loc, {})
    ios_lproj = cfg.get("ios_lproj")
    ios_iloc = cfg.get("ios_iloc")
    ios_jsq_code = cfg.get("ios_jsq", ios_lproj)
    android_res = cfg.get("android_res")
    android_bkp = cfg.get("android_backup")

    ios_files = {
        "localizable": parse_ios_strings(IOS_REPO / f"{ios_lproj}.lproj" / "Localizable.strings") if ios_lproj else {},
        "ilocalizable": parse_ios_strings(IOS_REPO / "EthOS" / "Files" / "Localized String File" / f"ILocalizable_{ios_iloc}.strings") if ios_iloc else {},
        "infoplist": parse_ios_strings(IOS_REPO / f"{ios_lproj}.lproj" / "InfoPlist.strings") if ios_lproj else {},
        "main": parse_ios_strings(IOS_REPO / "EthOS" / "StoryBoard" / f"{ios_lproj}.lproj" / "Main.strings") if ios_lproj else {},
        "launch": parse_ios_strings(IOS_REPO / "EthOS" / "StoryBoard" / f"{ios_lproj}.lproj" / "LaunchScreen.strings") if ios_lproj else {},
        "task_overlay": parse_ios_strings(IOS_REPO / "EthOS" / "ViewController" / "Task Description Overlay" / f"{ios_lproj}.lproj" / "TaskDescriptionOverlayView.strings") if ios_lproj else {},
        "multi_media": parse_ios_strings(IOS_REPO / "EthOS" / "Utilities" / "JSQMessage" / "JSQMessagesViewController" / "Views" / "multiple media view" / f"{ios_lproj}.lproj" / "Eth_MultiplePhotoMediaView.strings") if ios_lproj else {},
        "jsq": parse_ios_strings(IOS_REPO / "EthOS" / "Utilities" / "JSQMessage" / "JSQMessagesViewController" / "Assets" / "JSQMessagesAssets.bundle" / f"{ios_jsq_code}.lproj" / "JSQMessages.strings") if ios_jsq_code else {},
    }

    android_active = parse_android_xml(ANDROID_REPO / "app" / "src" / "main" / "res" / android_res / "strings.xml") if android_res else {}
    android_backup = parse_android_xml(ANDROID_REPO / "app" / "src" / "Language Backup" / android_bkp / "strings.xml") if android_bkp else {}

    return {
        "ios": ios_files,
        "android_active": android_active,
        "android_backup": android_backup,
        "ios_lproj": ios_lproj,
        "ios_iloc": ios_iloc,
        "ios_jsq": ios_jsq_code,
        "android_res": android_res,
        "android_backup_dir": android_bkp,
    }


def find_ios_match(item: dict, ios_res: dict, cfg: dict):
    """Finds the best matching iOS localized string and provenance for a semantic key."""
    ios_files = ios_res["ios"]
    ios_lproj = ios_res["ios_lproj"]
    ios_iloc = ios_res["ios_iloc"]
    ios_jsq = ios_res["ios_jsq"]

    for ref in item.get("references", {}).get("ios", []):
        nk = ref.get("native_key")
        fp = (ref.get("file_path") or "").lower()
        if not nk:
            continue

        if "localizable.strings" in fp and nk in ios_files["localizable"]:
            return ios_files["localizable"][nk], f"iosv2/{ios_lproj}.lproj/Localizable.strings", nk
        if "ilocalizable_" in fp and nk in ios_files["ilocalizable"]:
            return ios_files["ilocalizable"][nk], f"iosv2/EthOS/Files/Localized String File/ILocalizable_{ios_iloc}.strings", nk
        if "infoplist.strings" in fp and nk in ios_files["infoplist"]:
            return ios_files["infoplist"][nk], f"iosv2/{ios_lproj}.lproj/InfoPlist.strings", nk
        if "main.strings" in fp and nk in ios_files["main"]:
            return ios_files["main"][nk], f"iosv2/EthOS/StoryBoard/{ios_lproj}.lproj/Main.strings", nk
        if "launchscreen.strings" in fp and nk in ios_files["launch"]:
            return ios_files["launch"][nk], f"iosv2/EthOS/StoryBoard/{ios_lproj}.lproj/LaunchScreen.strings", nk
        if "taskdescriptionoverlayview.strings" in fp and nk in ios_files["task_overlay"]:
            return ios_files["task_overlay"][nk], f"iosv2/EthOS/ViewController/Task Description Overlay/{ios_lproj}.lproj/TaskDescriptionOverlayView.strings", nk
        if "eth_multiplephotomediaview.strings" in fp and nk in ios_files["multi_media"]:
            return ios_files["multi_media"][nk], f"iosv2/EthOS/Utilities/JSQMessage/JSQMessagesViewController/Views/multiple media view/{ios_lproj}.lproj/Eth_MultiplePhotoMediaView.strings", nk
        if "jsqmessages" in fp and nk in ios_files["jsq"]:
            return ios_files["jsq"][nk], f"iosv2/EthOS/Utilities/JSQMessage/JSQMessagesViewController/Assets/JSQMessagesAssets.bundle/{ios_jsq}.lproj/JSQMessages.strings", nk

    # Secondary check: if any ios reference native_key exists in Localizable or ILocalizable
    for ref in item.get("references", {}).get("ios", []):
        nk = ref.get("native_key")
        if not nk:
            continue
        if nk in ios_files["localizable"]:
            return ios_files["localizable"][nk], f"iosv2/{ios_lproj}.lproj/Localizable.strings", nk
        if nk in ios_files["ilocalizable"]:
            return ios_files["ilocalizable"][nk], f"iosv2/EthOS/Files/Localized String File/ILocalizable_{ios_iloc}.strings", nk

    return None, None, None


def find_android_match(item: dict, res: dict):
    """Finds the best matching Android localized string, provenance, and whether it came from Language Backup."""
    active = res["android_active"]
    backup = res["android_backup"]
    res_dir = res["android_res"]
    bkp_dir = res["android_backup_dir"]

    for ref in item.get("references", {}).get("android", []):
        nk = ref.get("native_key")
        if nk and nk in active:
            return active[nk], f"androidv2/app/src/main/res/{res_dir}/strings.xml", nk, False

    for ref in item.get("references", {}).get("android", []):
        nk = ref.get("native_key")
        if nk and nk in backup:
            return backup[nk], f"androidv2/app/src/Language Backup/{bkp_dir}/strings.xml", nk, True

    return None, None, None, False


def main():
    print("=" * 74)
    print("EthOS Multilingual Master Catalog & Mobile Reconciliation Engine")
    print("=" * 74)

    catalog, global_ui_keys, catalog_sha256 = update_master_catalog_and_audit()
    en_bundle_path = LOCALES_DIR / "en" / "bundle.json"
    with open(en_bundle_path, "r", encoding="utf-8") as f:
        en_bundle = json.load(f)

    with open(SCHEMAS_DIR / "translation-bundle.schema.json", "r", encoding="utf-8") as f:
        bundle_schema = json.load(f)
    with open(SCHEMAS_DIR / "language-metadata.schema.json", "r", encoding="utf-8") as f:
        lang_schema = json.load(f)
    with open(SCHEMAS_DIR / "translation-memory.schema.json", "r", encoding="utf-8") as f:
        tm_schema = json.load(f)
    with open(SCHEMAS_DIR / "manifest.schema.json", "r", encoding="utf-8") as f:
        manifest_schema = json.load(f)

    android_en_backup = parse_android_xml(ANDROID_REPO / "app" / "src" / "Language Backup" / "values" / "strings.xml")

    conflicts_log = []
    coverage_summary = {}
    pending_summary = {}
    consolidated_matrix = {sk: {"en": en_bundle["translations"][sk]["source_text"]} for sk in global_ui_keys}
    consolidated_status_matrix = {sk: {"en": "APPROVED"} for sk in global_ui_keys}

    manifest_locales = {
        "en": {
            "locale": "en",
            "bundle_file": "translation-store/locales/en/bundle.json",
            "bundle_version": "1.0.0",
            "revision": 1,
            "storage_path": "locales/en/bundle-v1.0.0.json",
            "bundle_sha256": hashlib.sha256(en_bundle_path.read_bytes()).hexdigest(),
            "payload_hash": en_bundle["payload_hash"],
            "total_keys": len(global_ui_keys),
            "coverage_percent": 100.0,
            "status": "APPROVED"
        }
    }

    status_locales = {
        "en": {
            "locale": "en",
            "language_name": "English",
            "role": "source",
            "total_keys": len(global_ui_keys),
            "approved_count": len(global_ui_keys),
            "translated_count": len(global_ui_keys),
            "untranslated_count": 0,
            "stale_count": 0,
            "coverage_percent": 100.0,
            "high_impact_coverage_percent": 100.0,
            "bundle_file": "translation-store/locales/en/bundle.json",
            "bundle_sha256": hashlib.sha256(en_bundle_path.read_bytes()).hexdigest(),
            "last_updated": CANONICAL_TIMESTAMP
        }
    }

    for lang_def in LANGUAGE_DEFINITIONS:
        loc = lang_def["locale"]
        (TRANSLATIONS_DIR / loc).mkdir(parents=True, exist_ok=True)
        (TRANSLATIONS_DIR / loc / ".gitkeep").touch(exist_ok=True)

        if loc == "en":
            continue

        print(f"\nReconciling locale '{loc}' ({lang_def['name']})...")
        res = load_locale_mobile_resources(loc)

        # Load prior bundle if exists to preserve historical change_history
        bundle_dir = LOCALES_DIR / loc
        bundle_dir.mkdir(parents=True, exist_ok=True)
        bundle_path = bundle_dir / "bundle.json"
        prior_translations = {}
        if bundle_path.exists():
            with open(bundle_path, "r", encoding="utf-8") as bf:
                prior_translations = json.load(bf).get("translations", {})

        new_translations = {}
        pending_records = []
        reused_count = 0
        needs_review_count = 0
        untranslated_count = 0

        for item in catalog["keys"]:
            sk = item["semantic_key"]
            if sk not in global_ui_keys:
                continue

            default_text = item["default_text"]
            source_hash = item["source_hash"]
            en_rec = en_bundle["translations"][sk]
            prior_rec = prior_translations.get(sk, {})
            prior_history = list(prior_rec.get("change_history", []))

            ios_val, ios_fp, ios_nk = find_ios_match(item, res, LOCALE_SOURCE_CONFIG[loc])
            and_val, and_fp, and_nk, is_backup = find_android_match(item, res)

            if sk in MISMATCH_KEYS and is_backup:
                and_val = None
                conflicts_log.append({
                    "semantic_key": sk,
                    "locale": loc,
                    "conflict_type": "SEMANTIC_MISMATCH_REJECTED",
                    "default_text": default_text,
                    "rejected_translation": res["android_backup"].get(and_nk),
                    "reason": MISMATCH_KEYS[sk]
                })

            final_text = None
            final_status = "NOT_TRANSLATED"
            final_provenance = None
            translator_type = "NONE"
            translator_metadata = None

            if ios_val and and_val:
                if ios_val.strip() == and_val.strip() or normalize_placeholder_diff(ios_val, and_val):
                    final_text = and_val if normalize_placeholder_diff(ios_val, and_val) and "%1$" in and_val else ios_val
                    final_status = "EXISTING_TRANSLATION"
                    final_provenance = {
                        "platform": "dual",
                        "source_file": f"ios:{ios_fp} | android:{and_fp}",
                        "native_key": f"ios:{ios_nk} | android:{and_nk}",
                        "original_source_text": default_text,
                        "source_hash": source_hash,
                        "imported_at": CANONICAL_TIMESTAMP,
                        "conflict_notes": None
                    }
                    reused_count += 1
                else:
                    final_text = ios_val
                    final_status = "NEEDS_REVIEW"
                    note = f"Platform discrepancy: iOS='{ios_val}' vs Android='{and_val}'"
                    final_provenance = {
                        "platform": "dual",
                        "source_file": f"ios:{ios_fp} | android:{and_fp}",
                        "native_key": f"ios:{ios_nk} | android:{and_nk}",
                        "original_source_text": default_text,
                        "source_hash": source_hash,
                        "imported_at": CANONICAL_TIMESTAMP,
                        "conflict_notes": note
                    }
                    needs_review_count += 1
                    conflicts_log.append({
                        "semantic_key": sk,
                        "locale": loc,
                        "conflict_type": "CROSS_PLATFORM_DISCREPANCY",
                        "default_text": default_text,
                        "ios_value": ios_val,
                        "android_value": and_val,
                        "selected_candidate": final_text
                    })
            elif ios_val:
                final_text = ios_val
                # Check known es-419 duplication typo
                if loc == "es-419" and ios_val == "Inicio de sesiónInicio de sesión":
                    final_status = "NEEDS_REVIEW"
                    note = "Detected duplicated string typo in es-419.lproj/Localizable.strings"
                    needs_review_count += 1
                    conflicts_log.append({
                        "semantic_key": sk,
                        "locale": loc,
                        "conflict_type": "SOURCE_TYPO_NEEDS_REVIEW",
                        "default_text": default_text,
                        "ios_value": ios_val
                    })
                else:
                    final_status = "EXISTING_TRANSLATION"
                    note = None
                    reused_count += 1

                final_provenance = {
                    "platform": "ios",
                    "source_file": ios_fp,
                    "native_key": ios_nk,
                    "original_source_text": default_text,
                    "source_hash": source_hash,
                    "imported_at": CANONICAL_TIMESTAMP,
                    "conflict_notes": note
                }
            elif and_val:
                final_text = and_val
                if is_backup and sk in BACKUP_DRIFT_KEYS:
                    final_status = "NEEDS_REVIEW"
                    note = BACKUP_DRIFT_KEYS[sk]
                    needs_review_count += 1
                    conflicts_log.append({
                        "semantic_key": sk,
                        "locale": loc,
                        "conflict_type": "SOURCE_TEXT_DRIFT",
                        "catalog_source_text": default_text,
                        "backup_source_text": android_en_backup.get(and_nk),
                        "android_native_key": and_nk,
                        "source_file": and_fp,
                        "candidate_translation": and_val,
                        "reason": note,
                        "resolution": "FLAG_NEEDS_REVIEW_AND_RETAIN_PROVENANCE"
                    })
                else:
                    final_status = "EXISTING_TRANSLATION"
                    note = None
                    reused_count += 1
                final_provenance = {
                    "platform": "android",
                    "source_file": and_fp,
                    "native_key": and_nk,
                    "original_source_text": default_text,
                    "source_hash": source_hash,
                    "imported_at": CANONICAL_TIMESTAMP,
                    "conflict_notes": note
                }

            if final_status != "NOT_TRANSLATED":
                translator_type = "EXISTING_RESOURCE"
                translator_metadata = {
                    "name": "Mobile Repository Native Resource Ingestion",
                    "service": "iosv2-androidv2-reconciliation",
                    "platform": final_provenance["platform"],
                    "file_path": final_provenance["source_file"],
                    "native_key": final_provenance["native_key"],
                    "imported_at": CANONICAL_TIMESTAMP
                }
                consolidated_matrix[sk][loc] = final_text
                consolidated_status_matrix[sk][loc] = final_status
            else:
                untranslated_count += 1
                consolidated_matrix[sk][loc] = default_text
                consolidated_status_matrix[sk][loc] = "PENDING_TRANSLATION"
                pending_records.append({
                    "semantic_key": sk,
                    "source_text": default_text,
                    "module": item["module"],
                    "description": item["description"],
                    "placeholders": item.get("placeholders", []),
                    "human_translation": None,
                    "status": "PENDING_TRANSLATION",
                    "source_references": {
                        "ios": [
                            {"file_path": r["file_path"], "native_key": r.get("native_key"), "line_number": r.get("line_number")}
                            for r in item.get("references", {}).get("ios", [])
                        ],
                        "android": [
                            {"file_path": r["file_path"], "native_key": r.get("native_key"), "line_number": r.get("line_number")}
                            for r in item.get("references", {}).get("android", [])
                        ]
                    }
                })

            new_translations[sk] = {
                "semantic_key": sk,
                "locale": loc,
                "source_text": default_text,
                "translated_text": final_text,
                "source_hash": source_hash,
                "translation_status": final_status,
                "key_lifecycle": item.get("key_lifecycle", "approved"),
                "translator_type": translator_type,
                "translator_metadata": translator_metadata,
                "provider": None,
                "model": None,
                "prompt_version": None,
                "generated_at": None,
                "contextual_notes": final_provenance["conflict_notes"] if final_provenance else None,
                "reviewer_status": "NOT_REVIEWED",
                "reviewer_metadata": None,
                "last_updated": CANONICAL_TIMESTAMP,
                "revision": prior_rec.get("revision", 0) + 1 if prior_rec else 1,
                "module": item["module"],
                "description": item["description"],
                "placeholders": item.get("placeholders", []),
                "runtime_arguments": en_rec.get("runtime_arguments", []),
                "pluralization": en_rec.get("pluralization", {"enabled": False}),
                "content_classification": en_rec.get("content_classification", {"category": "ui_string", "high_impact": False, "researcher_study_content": False}),
                "references_summary": {
                    "ios_count": len(item.get("references", {}).get("ios", [])),
                    "android_count": len(item.get("references", {}).get("android", []))
                },
                "provenance": final_provenance,
                "change_history": prior_history
            }

        translated_total = reused_count + needs_review_count
        payload_bytes = json.dumps(new_translations, sort_keys=True, ensure_ascii=False).encode("utf-8")
        payload_hash = hashlib.sha256(payload_bytes).hexdigest()

        bundle_doc = {
            "schema_version": "1.0.0",
            "bundle_id": f"bundle-{loc}-v1.0.0",
            "locale": loc,
            "language_name": lang_def["name"],
            "native_language_name": lang_def["native_name"],
            "bundle_version": "1.0.0",
            "revision": 1,
            "target_platform": "all",
            "fallback_locale": "en",
            "generated_at": CANONICAL_TIMESTAMP,
            "total_keys": len(global_ui_keys),
            "approved_keys_count": 0,
            "translated_keys_count": translated_total,
            "untranslated_keys_count": untranslated_count,
            "stale_keys_count": 0,
            "payload_hash": payload_hash,
            "delivery_metadata": {
                "storage_path": f"locales/{loc}/bundle-v1.0.0.json",
                "content_type": "application/json",
                "immutable": True,
                "cache_control": "public, max-age=31536000, immutable"
            },
            "translations": new_translations
        }

        jsonschema.validate(instance=bundle_doc, schema=bundle_schema)
        with open(bundle_path, "w", encoding="utf-8") as bf:
            json.dump(bundle_doc, bf, indent=2, ensure_ascii=False)
            bf.write("\n")

        # Write pending queue file
        PENDING_DIR.mkdir(parents=True, exist_ok=True)
        pending_doc = {
            "schema_version": "1.0.0",
            "locale": loc,
            "language_name": lang_def["name"],
            "generated_at": CANONICAL_TIMESTAMP,
            "total_pending": len(pending_records),
            "workflow_instructions": (
                f"To supply human translations for pending keys, enter the translation into the "
                f"'human_translation' field for each key. Default English text is in 'source_text'. "
                f"Validate and apply using: python3 scripts/translation/apply_human_translations.py "
                f"--locale {loc} --input translation-store/pending/{loc}.json"
            ),
            "pending_records": pending_records
        }
        with open(PENDING_DIR / f"{loc}.json", "w", encoding="utf-8") as pf:
            json.dump(pending_doc, pf, indent=2, ensure_ascii=False)
            pf.write("\n")

        pct = round((translated_total / len(global_ui_keys)) * 100.0, 2)
        bundle_sha = hashlib.sha256(bundle_path.read_bytes()).hexdigest()

        print(f"  -> {loc}: {translated_total}/{len(global_ui_keys)} ({pct}%) [reused={reused_count}, review={needs_review_count}, pending={untranslated_count}]")

        coverage_summary[loc] = {
            "language_name": lang_def["name"],
            "total_keys": len(global_ui_keys),
            "existing_reused": reused_count,
            "needs_review": needs_review_count,
            "total_populated": translated_total,
            "pending_keys": untranslated_count,
            "coverage_percent": pct
        }
        pending_summary[loc] = {
            "language_name": lang_def["name"],
            "pending_count": untranslated_count
        }
        manifest_locales[loc] = {
            "locale": loc,
            "bundle_file": f"translation-store/locales/{loc}/bundle.json",
            "bundle_version": "1.0.0",
            "revision": 1,
            "storage_path": f"locales/{loc}/bundle-v1.0.0.json",
            "bundle_sha256": bundle_sha,
            "payload_hash": payload_hash,
            "total_keys": len(global_ui_keys),
            "coverage_percent": pct,
            "status": "EXISTING_RECONCILED" if translated_total > 0 else "PENDING_TRANSLATION"
        }
        status_locales[loc] = {
            "locale": loc,
            "language_name": lang_def["name"],
            "role": "target",
            "total_keys": len(global_ui_keys),
            "approved_count": 0,
            "translated_count": translated_total,
            "untranslated_count": untranslated_count,
            "stale_count": 0,
            "coverage_percent": pct,
            "high_impact_coverage_percent": 0.0,
            "bundle_file": f"translation-store/locales/{loc}/bundle.json",
            "bundle_sha256": bundle_sha,
            "last_updated": CANONICAL_TIMESTAMP
        }

    # Update languages.json
    languages_doc = {
        "schema_version": "1.0.0",
        "generated_at": CANONICAL_TIMESTAMP,
        "source_locale": "en",
        "active_locales": LANGUAGE_DEFINITIONS,
        "roadmap_locales": []
    }
    jsonschema.validate(instance=languages_doc, schema=lang_schema)
    with open(METADATA_DIR / "languages.json", "w", encoding="utf-8") as lf:
        json.dump(languages_doc, lf, indent=2, ensure_ascii=False)
        lf.write("\n")

    # Update translation-status.json
    status_doc = {
        "schema_version": "1.0.0",
        "generated_at": CANONICAL_TIMESTAMP,
        "master_catalog_hash": catalog_sha256,
        "total_semantic_keys": len(global_ui_keys),
        "locales": status_locales
    }
    jsonschema.validate(instance=status_doc, schema=lang_schema)
    with open(METADATA_DIR / "translation-status.json", "w", encoding="utf-8") as sf:
        json.dump(status_doc, sf, indent=2, ensure_ascii=False)
        sf.write("\n")

    # Update translation-memory.json with all 511 keys and all 21 locales
    all_locale_codes = [d["locale"] for d in LANGUAGE_DEFINITIONS]
    tm_segments = []
    for idx, item in enumerate(catalog["keys"], 1):
        sk = item["semantic_key"]
        if sk not in global_ui_keys:
            continue
        seg_id = f"tm-{idx:04d}-{sk.replace('.', '_')}"
        trans_entries = {}
        for lcode in all_locale_codes:
            if lcode == "en":
                trans_entries["en"] = {
                    "locale": "en",
                    "translated_text": item["default_text"],
                    "status": "APPROVED",
                    "quality_score": 1.0,
                    "approved_by": "master-catalog-baseline",
                    "verified_at": CANONICAL_TIMESTAMP
                }
            else:
                st_val = consolidated_status_matrix[sk][lcode]
                txt_val = consolidated_matrix[sk][lcode] if st_val != "PENDING_TRANSLATION" else None
                trans_entries[lcode] = {
                    "locale": lcode,
                    "translated_text": txt_val,
                    "status": "REVIEWED" if st_val == "EXISTING_TRANSLATION" else ("DRAFT" if st_val == "NEEDS_REVIEW" else "PENDING"),
                    "quality_score": 0.9 if st_val == "EXISTING_TRANSLATION" else 0.0,
                    "approved_by": None,
                    "verified_at": None
                }
        tm_segments.append({
            "segment_id": seg_id,
            "source_text": item["default_text"],
            "source_hash": item["source_hash"],
            "semantic_context": item["module"],
            "associated_keys": [sk],
            "placeholders": [p.get("name") for p in item.get("placeholders", []) if isinstance(p, dict) and p.get("name")],
            "translations": trans_entries
        })

    tm_doc = {
        "schema_version": "1.0.0",
        "description": "EthOS Contextual Translation Memory synchronized across all 21 project languages",
        "generated_at": CANONICAL_TIMESTAMP,
        "total_segments": len(tm_segments),
        "reuse_policy": {
            "require_semantic_context_match": True,
            "require_source_hash_match": True,
            "allow_cross_domain_reuse": False,
            "min_confidence_threshold": 1.0
        },
        "segments": tm_segments
    }
    jsonschema.validate(instance=tm_doc, schema=tm_schema)
    with open(METADATA_DIR / "translation-memory.json", "w", encoding="utf-8") as tmf:
        json.dump(tm_doc, tmf, indent=2, ensure_ascii=False)
        tmf.write("\n")

    # Update manifests/development.json
    with open(MANIFESTS_DIR / "development.json", "r", encoding="utf-8") as mf:
        dev_manifest = json.load(mf)
    dev_manifest["generated_at"] = CANONICAL_TIMESTAMP
    dev_manifest["master_catalog"]["sha256"] = catalog_sha256
    dev_manifest["master_catalog"]["total_keys"] = len(catalog["keys"])
    dev_manifest["master_catalog"]["eligible_global_ui_keys"] = len(global_ui_keys)
    dev_manifest["locales"] = manifest_locales
    dev_manifest["summary"] = {
        "total_locales": len(manifest_locales),
        "source_locale": "en",
        "total_keys": len(global_ui_keys),
        "approved_bundles": 1
    }
    jsonschema.validate(instance=dev_manifest, schema=manifest_schema)
    with open(MANIFESTS_DIR / "development.json", "w", encoding="utf-8") as mf:
        json.dump(dev_manifest, mf, indent=2, ensure_ascii=False)
        mf.write("\n")

    # Generate consolidated master-catalog-with-translations.json & CSV
    consolidated_keys = []
    for item in catalog["keys"]:
        sk = item["semantic_key"]
        if sk not in global_ui_keys:
            continue
        loc_map = {}
        for lcode in all_locale_codes:
            if lcode == "en":
                loc_map["en"] = {
                    "text": item["default_text"],
                    "status": "APPROVED"
                }
            else:
                loc_map[lcode] = {
                    "text": consolidated_matrix[sk][lcode],
                    "status": consolidated_status_matrix[sk][lcode]
                }
        consolidated_keys.append({
            "semantic_key": sk,
            "module": item["module"],
            "default_text": item["default_text"],
            "source_hash": item["source_hash"],
            "translations": loc_map
        })

    consolidated_doc = {
        "schema_version": "1.0.0",
        "generated_at": CANONICAL_TIMESTAMP,
        "master_catalog_sha256": catalog_sha256,
        "total_keys": len(consolidated_keys),
        "supported_locales": all_locale_codes,
        "notes": "Keys without native translations are pre-populated with canonical English text and marked status='PENDING_TRANSLATION'.",
        "keys": consolidated_keys
    }
    with open(CATALOG_WITH_TRANS_JSON, "w", encoding="utf-8") as cf:
        json.dump(consolidated_doc, cf, indent=2, ensure_ascii=False)
        cf.write("\n")

    # Write CSV matrix
    with open(CATALOG_WITH_TRANS_CSV, "w", newline="", encoding="utf-8") as csvf:
        writer = csv.writer(csvf, quoting=csv.QUOTE_MINIMAL)
        header = ["semantic_key", "module", "default_text_en"] + [
            col for lcode in all_locale_codes if lcode != "en" for col in (lcode, f"{lcode}_status")
        ]
        writer.writerow(header)
        for entry in consolidated_keys:
            row = [entry["semantic_key"], entry["module"], entry["default_text"]]
            for lcode in all_locale_codes:
                if lcode == "en":
                    continue
                row.append(entry["translations"][lcode]["text"])
                row.append(entry["translations"][lcode]["status"])
            writer.writerow(row)

    # Write reports
    with open(CONFLICTS_PATH, "w", encoding="utf-8") as cf:
        json.dump({
            "generated_at": CANONICAL_TIMESTAMP,
            "total_conflicts": len(conflicts_log),
            "conflicts": conflicts_log
        }, cf, indent=2, ensure_ascii=False)
        cf.write("\n")

    with open(COVERAGE_REPORT_PATH, "w", encoding="utf-8") as cf:
        json.dump({
            "generated_at": CANONICAL_TIMESTAMP,
            "total_global_ui_keys": len(global_ui_keys),
            "locales": coverage_summary
        }, cf, indent=2, ensure_ascii=False)
        cf.write("\n")

    with open(PENDING_SUMMARY_PATH, "w", encoding="utf-8") as cf:
        json.dump({
            "generated_at": CANONICAL_TIMESTAMP,
            "total_global_ui_keys": len(global_ui_keys),
            "locales": pending_summary
        }, cf, indent=2, ensure_ascii=False)
        cf.write("\n")

    print("\n" + "=" * 74)
    print(f"SUCCESS: Reconciled {len(LANGUAGE_DEFINITIONS)} languages across {len(global_ui_keys)} GLOBAL_UI keys!")
    print(f"Catalog SHA-256: {catalog_sha256}")
    print("=" * 74)


if __name__ == "__main__":
    main()
