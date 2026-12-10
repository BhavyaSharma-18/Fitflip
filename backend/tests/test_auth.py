"""Milestone 1 tests: TC-01 (Register), TC-02 (Login & Lockout), TC-03 (Password Reset)."""
from datetime import timedelta
import re

from django.core import mail
from django.utils import timezone
import pytest
from rest_framework.test import APIClient

from accounts.models import User


@pytest.fixture
def api_client():
    return APIClient()


@pytest.mark.django_db
class TestAuthTC01Register:
    """TC-01: User registration validation and JWT issuance."""

    def test_register_success_issues_jwt_and_hashes_pbkdf2(self, api_client):
        resp = api_client.post(
            "/api/auth/register",
            {
                "name": "Avery",
                "email": "Avery@Example.com",
                "password": "Password1",
                "city": "Bengaluru",
            },
            format="json",
        )
        assert resp.status_code == 201
        data = resp.json()
        assert "access" in data
        assert "refresh" in data
        assert data["user"]["email"] == "avery@example.com"
        assert data["user"]["city"] == "Bengaluru"

        user = User.objects.get(email="avery@example.com")
        assert user.password.startswith("pbkdf2_sha256$")

    def test_register_duplicate_email_rejected(self, api_client):
        User.objects.create_user(email="dup@example.com", name="Dup", password="Password1")
        resp = api_client.post(
            "/api/auth/register",
            {"name": "Dup 2", "email": "dup@example.com", "password": "Password1"},
            format="json",
        )
        assert resp.status_code == 400
        assert "already exists" in resp.json()["detail"].lower()

    @pytest.mark.parametrize(
        "bad_password",
        [
            "short1",       # < 8 chars
            "onlyletters",  # no digit
            "12345678",     # no letter
        ],
    )
    def test_register_weak_password_rejected(self, api_client, bad_password):
        resp = api_client.post(
            "/api/auth/register",
            {"name": "Test", "email": "weak@example.com", "password": bad_password},
            format="json",
        )
        assert resp.status_code == 400


@pytest.mark.django_db
class TestAuthTC02LoginAndLockout:
    """TC-02: Login JWT and 5-failure / 15-minute lockout."""

    def test_login_success_and_reset_failures(self, api_client):
        user = User.objects.create_user(
            email="login@example.com", name="Login", password="Password1"
        )
        # 2 failed attempts first
        for _ in range(2):
            r = api_client.post(
                "/api/auth/login",
                {"email": "login@example.com", "password": "WrongPassword1"},
                format="json",
            )
            assert r.status_code == 401

        user.refresh_from_db()
        assert user.failed_login_attempts == 2

        # Valid login resets failure counter
        r = api_client.post(
            "/api/auth/login",
            {"email": "login@example.com", "password": "Password1"},
            format="json",
        )
        assert r.status_code == 200
        assert "access" in r.json()
        user.refresh_from_db()
        assert user.failed_login_attempts == 0
        assert user.locked_until is None

    def test_login_locks_after_5_failures_for_15_minutes(self, api_client):
        user = User.objects.create_user(
            email="lock@example.com", name="Lock", password="Password1"
        )
        for attempt in range(4):
            r = api_client.post(
                "/api/auth/login",
                {"email": "lock@example.com", "password": "WrongPassword1"},
                format="json",
            )
            assert r.status_code == 401, f"Attempt {attempt + 1} should be 401"

        # 5th failure triggers lock (423 Locked)
        r5 = api_client.post(
            "/api/auth/login",
            {"email": "lock@example.com", "password": "WrongPassword1"},
            format="json",
        )
        assert r5.status_code == 423
        assert "locked_until" in r5.json()

        # Even correct password is blocked while locked
        r_good = api_client.post(
            "/api/auth/login",
            {"email": "lock@example.com", "password": "Password1"},
            format="json",
        )
        assert r_good.status_code == 423

        # Simulate 16 minutes passing -> login succeeds
        user.refresh_from_db()
        user.locked_until = timezone.now() - timedelta(minutes=1)
        user.save(update_fields=["locked_until"])

        r_after = api_client.post(
            "/api/auth/login",
            {"email": "lock@example.com", "password": "Password1"},
            format="json",
        )
        assert r_after.status_code == 200
        assert "access" in r_after.json()


@pytest.mark.django_db
class TestAuthTC03PasswordReset:
    """TC-03: Password reset email token flow."""

    def test_password_reset_full_flow(self, api_client):
        User.objects.create_user(
            email="reset@example.com", name="Reset", password="OldPassword1"
        )
        resp = api_client.post(
            "/api/auth/password-reset",
            {"email": "reset@example.com"},
            format="json",
        )
        assert resp.status_code == 200
        assert len(mail.outbox) == 1
        body = mail.outbox[0].body
        match = re.search(r"uid=([^&\s]+)&token=([^\s]+)", body)
        assert match is not None
        uid, token = match.group(1), match.group(2)

        confirm_resp = api_client.post(
            "/api/auth/password-reset/confirm",
            {"uid": uid, "token": token, "new_password": "NewPassword2"},
            format="json",
        )
        assert confirm_resp.status_code == 200

        # Old password fails, new password succeeds
        assert (
            api_client.post(
                "/api/auth/login",
                {"email": "reset@example.com", "password": "OldPassword1"},
                format="json",
            ).status_code
            == 401
        )
        assert (
            api_client.post(
                "/api/auth/login",
                {"email": "reset@example.com", "password": "NewPassword2"},
                format="json",
            ).status_code
            == 200
        )

    def test_password_reset_invalid_token_rejected(self, api_client):
        resp = api_client.post(
            "/api/auth/password-reset/confirm",
            {"uid": "invalid", "token": "bad-token", "new_password": "NewPassword2"},
            format="json",
        )
        assert resp.status_code == 400


@pytest.mark.django_db
class TestDemoAccount:
    """Demo login seeds wardrobe, AI settings, outfits, and history idempotently."""

    def test_demo_login_seeds_full_working_account(self, api_client):
        resp = api_client.post("/api/auth/demo-login")
        assert resp.status_code == 200
        data = resp.json()
        assert data["user"]["email"] == "demo@fitflip.local"
        assert data["user"]["has_ai_key"] is True

        api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {data['access']}")

        clothes = api_client.get("/api/clothes")
        assert clothes.status_code == 200
        assert len(clothes.json()) == 9

        recs = api_client.get("/api/outfits/recommend?occasion=Casual&weather=warm")
        assert recs.status_code == 200
        assert len(recs.json()["outfits"]) >= 3

        insights = api_client.get("/api/history/insights")
        assert insights.status_code == 200
        assert insights.json()["total_items"] == 9
        assert insights.json()["utilisation_pct"] > 0

        # Idempotent second call
        resp2 = APIClient().post("/api/auth/demo-login")
        assert resp2.status_code == 200
        assert len(api_client.get("/api/clothes").json()) == 9
