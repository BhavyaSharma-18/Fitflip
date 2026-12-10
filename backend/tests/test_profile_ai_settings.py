"""Milestone 2 tests: Profile, Preferences, AI Settings, Key Encryption & Privacy."""
import json
import logging
from pathlib import Path

from django.conf import settings
import pytest
from rest_framework.test import APIClient

from accounts.models import Preferences, User, UserAISettings


@pytest.fixture
def auth_client():
    client = APIClient()
    resp = client.post(
        "/api/auth/register",
        {
            "name": "Morgan",
            "email": "morgan@example.com",
            "password": "Password1",
            "city": "Pune",
        },
        format="json",
    )
    assert resp.status_code == 201
    token = resp.json()["access"]
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
    user = User.objects.get(email="morgan@example.com")
    return client, user


@pytest.mark.django_db
class TestProfileAndPreferences:
    """FR-02: Profile, gender-neutral style tags, export, change password, delete."""

    def test_get_and_update_profile_and_preferences(self, auth_client):
        client, user = auth_client
        r_get = client.get("/api/profile")
        assert r_get.status_code == 200
        assert r_get.json()["email"] == "morgan@example.com"

        r_put = client.put(
            "/api/profile",
            {
                "name": "Morgan R.",
                "city": "Mumbai",
                "allow_corrections_for_training": True,
                "styles": ["minimal", "streetwear", "Minimal"],
                "favorite_colors": ["navy", "cream"],
            },
            format="json",
        )
        assert r_put.status_code == 200
        data = r_put.json()
        assert data["name"] == "Morgan R."
        assert data["city"] == "Mumbai"
        assert data["allow_corrections_for_training"] is True
        assert data["styles"] == ["minimal", "streetwear"]
        assert data["favorite_colors"] == ["navy", "cream"]
        assert Preferences.objects.filter(user=user).count() == 2

    def test_change_password(self, auth_client):
        client, _ = auth_client
        bad = client.post(
            "/api/profile/change-password",
            {"current_password": "Wrong123", "new_password": "NewPassword2"},
            format="json",
        )
        assert bad.status_code == 400

        ok = client.post(
            "/api/profile/change-password",
            {"current_password": "Password1", "new_password": "NewPassword2"},
            format="json",
        )
        assert ok.status_code == 200

        login_resp = APIClient().post(
            "/api/auth/login",
            {"email": "morgan@example.com", "password": "NewPassword2"},
            format="json",
        )
        assert login_resp.status_code == 200

    def test_delete_account_cascades_records_and_media(self, auth_client):
        client, user = auth_client
        user_media = Path(settings.MEDIA_ROOT) / "users" / str(user.user_id)
        user_media.mkdir(parents=True, exist_ok=True)
        (user_media / "test.jpg").write_bytes(b"fake-image")

        bad = client.delete(
            "/api/profile",
            {"confirmation": "nope"},
            format="json",
        )
        assert bad.status_code == 400

        ok = client.delete(
            "/api/profile",
            {"confirmation": "DELETE"},
            format="json",
        )
        assert ok.status_code == 204
        assert not User.objects.filter(user_id=user.user_id).exists()
        assert not user_media.exists()


@pytest.mark.django_db
class TestAISettingsAndKeySecurity:
    """Gate: key is encrypted at rest and NEVER appears in any response or log."""

    def test_save_test_export_and_delete_key_never_leaks_secret(self, auth_client, caplog):
        client, user = auth_client
        secret_key = "sk-super-secret-demo-key-9876"

        with caplog.at_level(logging.DEBUG):
            put_resp = client.put(
                "/api/ai-settings",
                {
                    "provider": "gemini",
                    "model": "gemini-2.5-flash",
                    "api_key": secret_key,
                },
                format="json",
            )
            assert put_resp.status_code == 200
            put_json = put_resp.json()
            assert put_json["has_key"] is True
            assert put_json["key_last4"] == "9876"
            assert secret_key not in json.dumps(put_json)

            # Verify encrypted at rest in DB
            db_obj = UserAISettings.objects.get(user=user)
            assert db_obj.api_key_encrypted != secret_key
            assert secret_key not in db_obj.api_key_encrypted

            # GET ai-settings never returns key
            get_resp = client.get("/api/ai-settings")
            assert get_resp.status_code == 200
            assert secret_key not in json.dumps(get_resp.json())

            # Export never returns raw or encrypted key
            export_resp = client.get("/api/profile/export")
            assert export_resp.status_code == 200
            export_dump = json.dumps(export_resp.json())
            assert secret_key not in export_dump
            assert db_obj.api_key_encrypted not in export_dump

        # Check logs never captured the secret key
        assert secret_key not in caplog.text

        # Switch to FakeProvider and test connection
        client.put("/api/ai-settings", {"provider": "fake"}, format="json")
        test_resp = client.post("/api/ai-settings/test")
        assert test_resp.status_code == 200
        assert test_resp.json()["ok"] is True

        # Delete key
        del_resp = client.delete("/api/ai-settings/key")
        assert del_resp.status_code == 200
        assert del_resp.json()["key_last4"] == ""
