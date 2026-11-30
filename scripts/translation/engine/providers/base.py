"""
Base Translation Provider Interface
Defines the abstract contract for AI translation adapters with retry, timeout,
and batch processing capabilities.
"""

from abc import ABC, abstractmethod
import time
import logging
from typing import List, Optional
from ..models import TranslationRequest, TranslationResponse

logger = logging.getLogger(__name__)

class BaseTranslationProvider(ABC):
    def __init__(self, model_name: Optional[str] = None, timeout_seconds: int = 30, max_retries: int = 3):
        self.model_name = model_name or self.default_model
        self.timeout_seconds = timeout_seconds
        self.max_retries = max_retries

    @property
    @abstractmethod
    def provider_name(self) -> str:
        """Identifier for the provider (e.g. 'openai', 'gemini', 'offline')."""
        pass

    @property
    @abstractmethod
    def default_model(self) -> str:
        """Default model identifier for this provider."""
        pass

    @abstractmethod
    def is_configured(self) -> bool:
        """Returns True if the required credentials/environment variables are present."""
        pass

    @abstractmethod
    def translate(self, request: TranslationRequest) -> TranslationResponse:
        """Executes a single translation request with error handling and retry."""
        pass

    def translate_batch(
        self, 
        requests: List[TranslationRequest], 
        delay_seconds: float = 0.2
    ) -> List[TranslationResponse]:
        """Translates a sequence of requests with inter-request rate limiting."""
        responses = []
        for i, req in enumerate(requests):
            resp = self.translate(req)
            responses.append(resp)
            if delay_seconds > 0 and i < len(requests) - 1:
                time.sleep(delay_seconds)
        return responses
