"""Fernet encryption utilities for user AI provider API keys."""
import base64
import hashlib

from cryptography.fernet import Fernet, InvalidToken
from django.conf import settings


def _get_fernet() -> Fernet:
    raw_secret = (getattr(settings, "AI_KEY_ENCRYPTION_SECRET", "") or "").strip()
    if raw_secret:
        key_bytes = raw_secret.encode("utf-8")
        return Fernet(key_bytes)
    if not settings.DEBUG:
        raise RuntimeError(
            "AI_KEY_ENCRYPTION_SECRET must be configured when DEBUG is False."
        )
    # Deterministic dev/test fallback derived from SECRET_KEY
    digest = hashlib.sha256(settings.SECRET_KEY.encode("utf-8")).digest()
    dev_key = base64.urlsafe_b64encode(digest)
    return Fernet(dev_key)


def encrypt_api_key(plain_key: str) -> str:
    """Encrypt a plaintext API key for storage at rest."""
    token = _get_fernet().encrypt(plain_key.strip().encode("utf-8"))
    return token.decode("utf-8")


def decrypt_api_key(encrypted_key: str) -> str:
    """Decrypt a stored API key in memory only."""
    if not encrypted_key:
        return ""
    try:
        plain = _get_fernet().decrypt(encrypted_key.encode("utf-8"))
        return plain.decode("utf-8")
    except InvalidToken as exc:
        raise ValueError("Stored API key could not be decrypted.") from exc
