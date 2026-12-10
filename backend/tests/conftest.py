"""Shared pytest fixtures for FitFlip backend tests."""
from cryptography.fernet import Fernet
import pytest


@pytest.fixture(autouse=True)
def _fitflip_test_settings(settings, tmp_path):
    """Ensure tests use an isolated MEDIA_ROOT and a valid Fernet key."""
    if not settings.AI_KEY_ENCRYPTION_SECRET:
        settings.AI_KEY_ENCRYPTION_SECRET = Fernet.generate_key().decode("utf-8")
    settings.MEDIA_ROOT = tmp_path / "media"
    settings.MEDIA_ROOT.mkdir(parents=True, exist_ok=True)
