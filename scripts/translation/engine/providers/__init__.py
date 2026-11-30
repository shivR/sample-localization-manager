"""
EthOS Translation Provider Adapters Registry
"""

from .base import BaseTranslationProvider
from .openai_provider import OpenAIProvider
from .gemini_provider import GeminiProvider
from .offline_provider import OfflineDeterministicProvider

def get_provider(preferred_provider: str = "auto", model_name: str = None) -> BaseTranslationProvider:
    """
    Factory function to obtain a configured translation provider.
    Priority order in 'auto' mode:
      1. Gemini (if GEMINI_API_KEY / GOOGLE_API_KEY is configured)
      2. OpenAI (if OPENAI_API_KEY is configured)
      3. Offline deterministic provider (always configured, zero-credential fallback)
    """
    if preferred_provider == "gemini":
        prov = GeminiProvider(model_name=model_name)
        if prov.is_configured():
            return prov
        raise ValueError("Gemini provider requested but GEMINI_API_KEY is not configured in environment.")

    if preferred_provider == "openai":
        prov = OpenAIProvider(model_name=model_name)
        if prov.is_configured():
            return prov
        raise ValueError("OpenAI provider requested but OPENAI_API_KEY is not configured in environment.")

    if preferred_provider == "offline":
        return OfflineDeterministicProvider(model_name=model_name)

    # 'auto' mode
    gemini = GeminiProvider(model_name=model_name)
    if gemini.is_configured():
        return gemini

    openai = OpenAIProvider(model_name=model_name)
    if openai.is_configured():
        return openai

    # Fallback to offline provider
    return OfflineDeterministicProvider(model_name=model_name)
