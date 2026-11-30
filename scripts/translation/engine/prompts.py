"""
EthOS Translation Prompt Templates & Linguistic Guideline Engine
Version: v3.2.0
"""

import hashlib
import json
from .models import TranslationRequest

PROMPT_VERSION = "v3.2.0"

LOCALE_GUIDELINES = {
    "id": (
        "Indonesian (Bahasa Indonesia):\n"
        "- Register: Standard formal Indonesian ('Bahasa Indonesia baku') suitable for professional mobile UX.\n"
        "- Tone: Polite, direct, clear. Avoid Jakarta colloquialisms, informal slang, or casual particles.\n"
        "- Verb Forms: Standard imperative/infinitive forms for buttons (e.g. 'Masuk' for Sign In, 'Lanjutkan' for Continue, 'Batal' for Cancel, 'Kirim' for Send).\n"
        "- Pluralization: Indonesian nouns do not inflect for plurality; do not append synthetic markers.\n"
        "- EthOS Terms: 'Workspace' -> 'Ruang Kerja'; 'New Entry' -> 'Entri Baru'; 'My Tasks' -> 'Tugas Saya'; 'Next Step' -> 'Langkah Berikutnya'; 'Send' -> 'Kirim'."
    ),
    "vi": (
        "Vietnamese (Tiếng Việt):\n"
        "- Register: Courteous, professional modern mobile UX register.\n"
        "- Diacritics: Complete, precise tone marks and accents ('tiếng Việt có dấu chuẩn'). Never omit tone marks.\n"
        "- Tone: Professional, polite and concise for mobile screens.\n"
        "- Verb Forms: Standard action verbs (e.g. 'Đăng nhập' for Sign In, 'Tiếp tục' for Continue, 'Hủy' for Cancel, 'Gửi' for Send).\n"
        "- Pluralization: No morphological plural inflections.\n"
        "- EthOS Terms: 'Workspace' -> 'Không gian làm việc'; 'New Entry' -> 'Mục gửi mới'; 'My Tasks' -> 'Nhiệm vụ của tôi'; 'Next Step' -> 'Bước tiếp theo'; 'Send' -> 'Gửi'."
    ),
    "th": (
        "Thai (ภาษาไทย):\n"
        "- Register: Courteous, standard Thai mobile software UI register.\n"
        "- Tone: Natural, respectful, concise. Omit gendered conversational sentence-ending particles (ครับ/ค่ะ) in UI controls.\n"
        "- Typography: Thai script without Latin transliteration. Do not break compound words unnaturally.\n"
        "- Pluralization: Thai nouns do not decline for plurals; numeral classifiers indicate quantity.\n"
        "- EthOS Terms: 'Workspace' -> 'พื้นที่ทำงาน'; 'New Entry' -> 'รายการใหม่'; 'My Tasks' -> 'งานของฉัน'; 'Next Step' -> 'ขั้นตอนถัดไป'; 'Send' -> 'ส่ง'."
    ),
    "pl": (
        "Polish (Język polski):\n"
        "- Register: Standard professional software UI Polish.\n"
        "- Tone: Clear, formal and concise. Avoid awkward literal word-for-word Anglicisms.\n"
        "- Casing & Verbs: Imperative for call-to-action buttons (e.g. 'Zaloguj się' for Sign In, 'Kontynuuj' for Continue, 'Anuluj' for Cancel, 'Wyślij' for Send). Nominative for section titles and screen headers (e.g. 'Moje zadania', 'Szczegóły').\n"
        "- Action Disambiguation: Crucial distinction: 'Send' in chat composer -> 'Wyślij'; 'Send' for proceeding in a workflow -> 'Następny krok'.\n"
        "- EthOS Terms: 'Workspace' -> 'Obszar roboczy'; 'New Entry' -> 'Nowy wpis'; 'My Tasks' -> 'Moje zadania'; 'Next Step' -> 'Następny krok'; 'Send' -> 'Wyślij'."
    )
}

def build_system_prompt(locale: str, language_name: str) -> str:
    lang_rules = LOCALE_GUIDELINES.get(locale, f"Target Language: {language_name}. Use natural, professional native UI terminology.")
    
    return f"""You are an expert mobile UX localization translator specializing in the EthOS qualitative research mobile platform.
Your task is to provide accurate, culturally authentic, and contextually precise mobile UI translations from English into {language_name} ({locale}).

### CORE LOCALIZATION RULES:
1. PRESERVE MEANING, NOT SYNTAX: Do not translate word-for-word. Adapt phrasing naturally to standard {language_name} mobile UI terminology.
2. CONCISE MOBILE UI PHRASING: Mobile buttons, tabs, and headers must be compact, clear, and actionable. Avoid unnecessarily verbose translations that would truncate in mobile layouts.
3. PRESERVE PLACEHOLDERS VERBATIM:
   - Any dynamic placeholders (e.g. '%1$s', '%1$d', '%@', '{{name}}') MUST be preserved exactly with identical naming, specifiers, and syntax.
   - Do not translate or alter format specifiers.
4. PROTECTED BRAND NAMES:
   - 'EthOS' is a protected brand name and proper noun. Never translate, transliterate, or alter 'EthOS'.
5. PUNCTUATION & CAPITALIZATION:
   - Respect locale-appropriate UI capitalization (e.g. Polish uses sentence case for buttons and titles; English title case should not be forced onto target languages).
   - Preserve ellipsis ('..') and colon (':') if present in source text.
6. STRICT GLOSSARY ADHERENCE:
   - If glossary terms are provided, use the exact preferred translation for {locale} and strictly avoid prohibited alternatives.
7. ACTION DISAMBIGUATION:
   - Distinguish action keys carefully based on their semantic purpose (e.g. chat message sending vs proceeding to the next step).

### TARGET LANGUAGE GUIDELINES ({locale.upper()}):
{lang_rules}

### OUTPUT FORMAT:
You MUST respond with a valid JSON object strictly conforming to this structure:
{{
  "translated_text": "Translated string in {language_name}",
  "contextual_notes": "Brief explanation of linguistic choices or terminology applied",
  "confidence_score": 0.95
}}
"""

def build_user_prompt(request: TranslationRequest) -> str:
    prompt_payload = {
        "semantic_key": request.semantic_key,
        "source_text": request.source_text,
        "target_locale": request.locale,
        "target_language": request.language_name,
        "ui_context": {
            "module": request.module,
            "component_category": request.category,
            "description": request.description,
            "high_impact": request.high_impact
        }
    }
    
    if request.placeholders:
        prompt_payload["placeholders"] = request.placeholders
        
    if request.glossary_terms:
        prompt_payload["applicable_glossary"] = request.glossary_terms
        
    if request.tm_matches:
        prompt_payload["translation_memory_context"] = request.tm_matches

    user_text = f"""Please translate the following mobile UI string into {request.language_name} ({request.locale}):

{json.dumps(prompt_payload, indent=2, ensure_ascii=False)}

Respond strictly in valid JSON format with "translated_text", "contextual_notes", and "confidence_score"."""
    return user_text

def compute_prompt_hash(system_prompt: str, user_prompt: str) -> str:
    combined = f"{PROMPT_VERSION}|{system_prompt}|{user_prompt}"
    return hashlib.sha256(combined.encode("utf-8")).hexdigest()
