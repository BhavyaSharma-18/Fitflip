"""Base interface and errors for FitFlip vision AI providers."""
from abc import ABC, abstractmethod


class AIProviderError(Exception):
    """Normalized AI provider error with friendly error codes."""

    def __init__(self, code: str, message: str):
        self.code = code  # invalid_key | quota_exceeded | timeout | bad_output
        self.message = message
        super().__init__(message)


class BaseAIProvider(ABC):
    """Abstract base class for vision AI provider adapters."""

    name: str = "base"
    default_model: str = ""

    def __init__(self, api_key: str, model: str | None = None):
        self.api_key = api_key
        self.model = model or self.default_model

    @abstractmethod
    def describe_garment(self, image_bytes: bytes, mime: str) -> dict:
        """Analyze a single garment image and return raw JSON matching the schema."""

    @abstractmethod
    def test_connection(self) -> tuple[bool, str]:
        """Run a lightweight text-only check to verify the API key."""
