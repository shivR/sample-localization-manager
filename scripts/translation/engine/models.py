"""
EthOS Translation Engine Data Models
Defines request, response, and provenance tracking structures.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
import hashlib

@dataclass
class PlaceholderSpec:
    name: str
    type: str
    position: int
    ios_specifier: Optional[str] = None
    android_specifier: Optional[str] = None
    example_value: Optional[str] = None

@dataclass
class TranslationRequest:
    semantic_key: str
    source_text: str
    locale: str
    language_name: str
    module: str
    description: str
    placeholders: List[Dict[str, Any]] = field(default_factory=list)
    glossary_terms: List[Dict[str, Any]] = field(default_factory=list)
    tm_matches: List[Dict[str, Any]] = field(default_factory=list)
    tone_and_style: str = "Standard formal mobile UI register"
    references_summary: Dict[str, int] = field(default_factory=dict)
    category: str = "ui_string"
    high_impact: bool = False

    def compute_request_hash(self) -> str:
        content = f"{self.semantic_key}|{self.source_text}|{self.locale}|{self.module}"
        return hashlib.sha256(content.encode("utf-8")).hexdigest()

@dataclass
class TranslationResponse:
    semantic_key: str
    locale: str
    source_text: str
    translated_text: str
    source_hash: str
    provider: str
    model: str
    prompt_version: str
    prompt_hash: str
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0
    latency_ms: float = 0.0
    confidence_score: float = 1.0
    contextual_notes: Optional[str] = None
    generated_at: Optional[str] = None
    raw_response: Dict[str, Any] = field(default_factory=dict)
    plurals: Optional[Dict[str, Any]] = None
    is_success: bool = True
    error_message: Optional[str] = None
