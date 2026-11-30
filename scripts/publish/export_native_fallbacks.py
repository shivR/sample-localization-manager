#!/usr/bin/env python3
"""
EthOS Native Fallback Exporter (Phase 4 Task 4.3)
Generates native embedded fallback resources from the central translation store
for both iOS (Localizable.strings) and Android (strings.xml).

Usage:
  python3 scripts/publish/export_native_fallbacks.py --platform all --output-dir exports/native
  python3 scripts/publish/export_native_fallbacks.py --platform ios --output-dir iosv2
  python3 scripts/publish/export_native_fallbacks.py --platform android --output-dir androidv2
"""

import sys
import os
import argparse
import json
import xml.sax.saxutils as xml_utils
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
STORE_ROOT = REPO_ROOT / "translation-store"
LOCALES_DIR = STORE_ROOT / "locales"
CATALOG_PATH = REPO_ROOT / "catalog" / "master-catalog.json"

SUPPORTED_LOCALES = [
    "en", "de", "es", "es-419", "fr", "hi", "it", "ja", "ko", "nl", "pt", "zh",
    "id", "vi", "th", "pl", "ar", "nb", "ru", "sv", "ur"
]

# Mapping from BCP 47 locale to Android values qualifier
ANDROID_LOCALE_QUALIFIERS = {
    "en": "values",
    "de": "values-de",
    "es": "values-es",
    "es-419": "values-b+es+419",
    "fr": "values-fr",
    "hi": "values-hi",
    "it": "values-it",
    "ja": "values-ja",
    "ko": "values-ko",
    "nl": "values-nl",
    "pt": "values-pt",
    "zh": "values-zh",
    "id": "values-id",
    "vi": "values-vi",
    "th": "values-th",
    "pl": "values-pl",
    "ar": "values-ar",
    "nb": "values-nb",
    "ru": "values-ru",
    "sv": "values-sv",
    "ur": "values-ur"
}

# Mapping from BCP 47 locale to iOS lproj folder
IOS_LOCALE_FOLDERS = {
    "en": "en.lproj",
    "de": "de.lproj",
    "es": "es.lproj",
    "es-419": "es-419.lproj",
    "fr": "fr.lproj",
    "hi": "hi.lproj",
    "it": "it.lproj",
    "ja": "ja.lproj",
    "ko": "ko.lproj",
    "nl": "nl.lproj",
    "pt": "pt-BR.lproj",
    "zh": "zh-Hans.lproj",
    "id": "id.lproj",
    "vi": "vi.lproj",
    "th": "th.lproj",
    "pl": "pl.lproj",
    "ar": "ar.lproj",
    "nb": "nb.lproj",
    "ru": "ru.lproj",
    "sv": "sv.lproj",
    "ur": "ur.lproj"
}

def escape_ios_string(text: str) -> str:
    """Escapes special characters for iOS .strings files."""
    if not text:
        return ""
    return text.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n').replace('\r', '\\r')

def escape_android_string(text: str) -> str:
    """Escapes special characters for Android strings.xml files."""
    if not text:
        return ""
    # XML escaping for &, <, >
    escaped = xml_utils.escape(text)
    # Android resource escaping for apostrophes and quotes
    escaped = escaped.replace("'", "\\'").replace('"', '\\"')
    # Newlines
    escaped = escaped.replace('\n', '\\n').replace('\r', '')
    return escaped

def semantic_key_to_android_name(key: str) -> str:
    """Converts a dot-delimited semantic key to a valid Android resource name."""
    sanitized = key.replace('.', '_').replace('-', '_')
    if not sanitized.startswith("ethos_"):
        sanitized = f"ethos_{sanitized}"
    return sanitized

def load_bundle_strings(locale: str) -> dict:
    """Loads approved translations for a locale from the translation store."""
    bundle_path = LOCALES_DIR / locale / "bundle.json"
    if not bundle_path.exists():
        print(f"Warning: Bundle not found for locale '{locale}' at {bundle_path}", file=sys.stderr)
        return {}
    
    with open(bundle_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    
    strings = {}
    translations = data.get("translations", {})
    for key, record in translations.items():
        status = record.get("translation_status")
        val = record.get("translated_text")
        if locale == "en":
            val = record.get("source_text")
        
        # Only export approved translations (for English, all baseline keys are approved)
        if val and (locale == "en" or status == "APPROVED"):
            strings[key] = val
    return strings

def export_ios(output_base: Path, locales: list):
    """Exports iOS Localizable.strings files."""
    print("--- Exporting iOS Native Fallback Resources ---")
    for locale in locales:
        folder_name = IOS_LOCALE_FOLDERS.get(locale, f"{locale}.lproj")
        target_dir = output_base / folder_name
        target_dir.mkdir(parents=True, exist_ok=True)
        target_file = target_dir / "Localizable.strings"

        strings = load_bundle_strings(locale)
        lines = [
            "/*",
            f" * EthOS Auto-Generated Localization Fallback Resource",
            f" * Locale: {locale}",
            f" * Generated from EthOS Central Translation Store (Phase 4 Task 4.3)",
            " * Do NOT edit directly. Modify in ethos-localization repository.",
            " */",
            ""
        ]

        for key in sorted(strings.keys()):
            val = strings[key]
            escaped_val = escape_ios_string(val)
            lines.append(f'"{key}" = "{escaped_val}";')

        with open(target_file, "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")

        print(f"  [PASS] Exported {len(strings)} strings for iOS '{locale}' -> {target_file}")

def export_android(output_base: Path, locales: list):
    """Exports Android strings.xml files."""
    print("--- Exporting Android Native Fallback Resources ---")
    res_base = output_base
    if not res_base.name == "res" and (res_base / "res").exists():
        res_base = res_base / "res"
    elif not res_base.name == "res" and (res_base / "app" / "src" / "main" / "res").exists():
        res_base = res_base / "app" / "src" / "main" / "res"

    for locale in locales:
        qualifier = ANDROID_LOCALE_QUALIFIERS.get(locale, f"values-{locale}")
        target_dir = res_base / qualifier
        target_dir.mkdir(parents=True, exist_ok=True)
        target_file = target_dir / "strings_ethos.xml"

        strings = load_bundle_strings(locale)
        lines = [
            '<?xml version="1.0" encoding="utf-8"?>',
            '<!--',
            f'  EthOS Auto-Generated Localization Fallback Resource',
            f'  Locale: {locale}',
            f'  Generated from EthOS Central Translation Store (Phase 4 Task 4.3)',
            '  Do NOT edit directly. Modify in ethos-localization repository.',
            '-->',
            '<resources>'
        ]

        for key in sorted(strings.keys()):
            val = strings[key]
            res_name = semantic_key_to_android_name(key)
            escaped_val = escape_android_string(val)
            lines.append(f'    <string name="{res_name}">{escaped_val}</string>')

        lines.append('</resources>')

        with open(target_file, "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")

        print(f"  [PASS] Exported {len(strings)} strings for Android '{locale}' -> {target_file}")

def main():
    parser = argparse.ArgumentParser(description="EthOS Native Fallback Exporter")
    parser.add_argument("--platform", choices=["ios", "android", "all"], default="all", help="Target platform")
    parser.add_argument("--locales", nargs="+", default=SUPPORTED_LOCALES, help="Locales to export (default: all)")
    parser.add_argument("--output-dir", required=True, help="Base output directory for generated files")

    args = parser.parse_args()
    output_dir = Path(args.output_dir).resolve()

    if args.platform in ("ios", "all"):
        export_ios(output_dir / "ios" if args.platform == "all" else output_dir, args.locales)

    if args.platform in ("android", "all"):
        export_android(output_dir / "android" if args.platform == "all" else output_dir, args.locales)

    print("\nSUCCESS: Native fallback resources export complete.")

if __name__ == "__main__":
    main()
