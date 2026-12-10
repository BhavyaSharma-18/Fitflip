"""Provider registry for vision AI adapters."""
from .base import AIProviderError, BaseAIProvider
from .claude import ClaudeProvider
from .fake import FakeProvider
from .gemini import GeminiProvider
from .openai_provider import OpenAIProvider

PROVIDER_REGISTRY: dict[str, type[BaseAIProvider]] = {
    "gemini": GeminiProvider,
    "claude": ClaudeProvider,
    "openai": OpenAIProvider,
    "fake": FakeProvider,
}

DEFAULT_MODELS: dict[str, str] = {
    name: cls.default_model for name, cls in PROVIDER_REGISTRY.items()
}


def get_provider(provider_name: str, api_key: str, model: str | None = None) -> BaseAIProvider:
    cls = PROVIDER_REGISTRY.get(provider_name)
    if cls is None:
        raise AIProviderError("bad_output", f"Unsupported AI provider: {provider_name}")
    return cls(api_key=api_key, model=model or cls.default_model)
