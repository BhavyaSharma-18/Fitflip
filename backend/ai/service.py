"""AI service layer: key decryption, retry with backoff, and metadata-only logging."""
import logging
import time

from accounts.crypto import decrypt_api_key
from accounts.models import UserAISettings
from ai.prompts import PROMPT_VERSION
from ai.providers import AIProviderError, get_provider
from ai.schema import normalize_ai_output

logger = logging.getLogger("fitflip.ai")


def _load_provider_for_user(user):
    ai_settings = UserAISettings.objects.filter(user=user).first()
    if ai_settings is None:
        raise AIProviderError("invalid_key", "No AI provider is configured.")

    if ai_settings.provider == UserAISettings.PROVIDER_FAKE:
        return get_provider("fake", api_key="fake", model=ai_settings.model), ai_settings

    if not ai_settings.api_key_encrypted:
        raise AIProviderError("invalid_key", "No AI API key is configured.")

    plain_key = decrypt_api_key(ai_settings.api_key_encrypted)
    if not plain_key:
        raise AIProviderError("invalid_key", "No AI API key is configured.")

    return get_provider(ai_settings.provider, api_key=plain_key, model=ai_settings.model), ai_settings


def test_user_ai_connection(user) -> tuple[bool, str]:
    """Run a tiny text-only call with the user's stored key."""
    start = time.monotonic()
    provider_name = "none"
    try:
        provider, ai_settings = _load_provider_for_user(user)
        provider_name = ai_settings.provider
        ok, msg = provider.test_connection()
        latency_ms = int((time.monotonic() - start) * 1000)
        logger.info(
            "ai_test user_id=%s provider=%s latency_ms=%s outcome=ok",
            user.user_id,
            provider_name,
            latency_ms,
        )
        return ok, msg
    except AIProviderError as exc:
        latency_ms = int((time.monotonic() - start) * 1000)
        logger.warning(
            "ai_test user_id=%s provider=%s latency_ms=%s outcome=%s",
            user.user_id,
            provider_name,
            latency_ms,
            exc.code,
        )
        raise


def describe_garment_for_user(user, image_bytes: bytes, mime: str) -> dict:
    """Call vision AI once (with 1 retry on transient error) and normalise output."""
    start = time.monotonic()
    provider_name = "none"
    provider, ai_settings = _load_provider_for_user(user)
    provider_name = ai_settings.provider

    last_err = None
    for attempt in range(2):
        try:
            raw = provider.describe_garment(image_bytes, mime)
            profile = normalize_ai_output(raw, PROMPT_VERSION)
            latency_ms = int((time.monotonic() - start) * 1000)
            logger.info(
                "ai_describe user_id=%s provider=%s latency_ms=%s outcome=ok",
                user.user_id,
                provider_name,
                latency_ms,
            )
            return profile
        except AIProviderError as exc:
            last_err = exc
            if exc.code in ("invalid_key", "quota_exceeded") or attempt == 1:
                break
            time.sleep(0.5)
        except Exception as exc:
            last_err = AIProviderError("bad_output", "AI response could not be parsed.")
            if attempt == 1:
                break
            time.sleep(0.5)

    latency_ms = int((time.monotonic() - start) * 1000)
    logger.warning(
        "ai_describe user_id=%s provider=%s latency_ms=%s outcome=%s",
        user.user_id,
        provider_name,
        latency_ms,
        last_err.code if last_err else "unknown",
    )
    raise last_err
