"""Business logic for authentication, profile, preferences, and AI settings."""
from datetime import timedelta
from pathlib import Path
import re
import shutil

from django.conf import settings
from django.contrib.auth.tokens import PasswordResetTokenGenerator
from django.core.mail import send_mail
from django.db import transaction
from django.utils import timezone
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from rest_framework_simplejwt.tokens import RefreshToken

from ai.providers import AIProviderError, DEFAULT_MODELS
from .crypto import encrypt_api_key
from .models import Preferences, User, UserAISettings

_PASSWORD_LETTER_RE = re.compile(r"[A-Za-z]")
_PASSWORD_DIGIT_RE = re.compile(r"\d")


class AccountValidationError(ValueError):
    """Raised when account input fails business validation."""


class AccountLockedError(Exception):
    """Raised when an account is temporarily locked due to failed logins."""

    def __init__(self, locked_until):
        self.locked_until = locked_until
        remaining_minutes = max(
            1, int((locked_until - timezone.now()).total_seconds() // 60) + 1
        )
        super().__init__(
            f"Too many failed login attempts. Try again in {remaining_minutes} minute(s)."
        )


class AuthenticationFailedError(Exception):
    """Raised when email or password is incorrect."""


def validate_password_strength(password: str) -> None:
    """Enforce min 8 chars with at least one letter and one digit (FR-01)."""
    if not password or len(password) < 8:
        raise AccountValidationError("Password must be at least 8 characters long.")
    if not _PASSWORD_LETTER_RE.search(password):
        raise AccountValidationError("Password must contain at least one letter.")
    if not _PASSWORD_DIGIT_RE.search(password):
        raise AccountValidationError("Password must contain at least one digit.")


def _serialize_user_summary(user: User) -> dict:
    ai_settings = UserAISettings.objects.filter(user=user).first()
    has_ai_key = bool(
        ai_settings
        and (
            ai_settings.provider == UserAISettings.PROVIDER_FAKE
            or ai_settings.api_key_encrypted
        )
    )
    return {
        "user_id": user.user_id,
        "name": user.name,
        "email": user.email,
        "city": user.city,
        "role": user.role,
        "allow_corrections_for_training": user.allow_corrections_for_training,
        "has_ai_key": has_ai_key,
    }


def issue_tokens_for_user(user: User) -> dict:
    """Create JWT access (24h) and refresh tokens for a user."""
    refresh = RefreshToken.for_user(user)
    return {
        "access": str(refresh.access_token),
        "refresh": str(refresh),
        "user": _serialize_user_summary(user),
    }


def register_user(*, name: str, email: str, password: str, city: str = "") -> dict:
    """Register a new user account and issue JWT tokens."""
    normalized_email = email.strip().lower()
    if User.objects.filter(email=normalized_email).exists():
        raise AccountValidationError("An account with this email already exists.")
    validate_password_strength(password)
    user = User.objects.create_user(
        email=normalized_email,
        name=name.strip(),
        password=password,
        city=city.strip(),
    )
    return issue_tokens_for_user(user)


def authenticate_user(*, email: str, password: str) -> dict:
    """Authenticate a user with 5-attempt / 15-minute lockout enforcement."""
    normalized_email = email.strip().lower()
    user = User.objects.filter(email=normalized_email).first()
    if user is None:
        raise AuthenticationFailedError("Invalid email or password.")

    now = timezone.now()
    if user.locked_until and user.locked_until > now:
        raise AccountLockedError(user.locked_until)

    if user.locked_until and user.locked_until <= now:
        user.locked_until = None
        user.failed_login_attempts = 0
        user.save(update_fields=["locked_until", "failed_login_attempts"])

    if not user.check_password(password) or not user.is_active:
        user.failed_login_attempts += 1
        max_failures = getattr(settings, "LOGIN_MAX_FAILURES", 5)
        lockout_minutes = getattr(settings, "LOGIN_LOCKOUT_MINUTES", 15)
        update_fields = ["failed_login_attempts"]
        if user.failed_login_attempts >= max_failures:
            user.locked_until = now + timedelta(minutes=lockout_minutes)
            update_fields.append("locked_until")
        user.save(update_fields=update_fields)
        if user.locked_until and user.locked_until > now:
            raise AccountLockedError(user.locked_until)
        raise AuthenticationFailedError("Invalid email or password.")

    if user.failed_login_attempts > 0 or user.locked_until is not None:
        user.failed_login_attempts = 0
        user.locked_until = None
        user.save(update_fields=["failed_login_attempts", "locked_until"])

    return issue_tokens_for_user(user)


_token_generator = PasswordResetTokenGenerator()


def request_password_reset(email: str) -> None:
    """Send a one-time password reset link if an account exists for the email."""
    normalized_email = email.strip().lower()
    user = User.objects.filter(email=normalized_email, is_active=True).first()
    if user is None:
        return

    uid = urlsafe_base64_encode(force_bytes(user.pk))
    token = _token_generator.make_token(user)
    reset_url = f"{settings.FRONTEND_URL.rstrip('/')}/reset-password?uid={uid}&token={token}"

    send_mail(
        subject="FitFlip Password Reset",
        message=(
            f"Hi {user.name},\n\n"
            f"Use the link below to reset your FitFlip password:\n{reset_url}\n\n"
            "If you did not request this, you can safely ignore this email."
        ),
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
        fail_silently=False,
    )


def confirm_password_reset(*, uid: str, token: str, new_password: str) -> None:
    """Validate reset token and update the user's password."""
    validate_password_strength(new_password)
    try:
        user_id = force_str(urlsafe_base64_decode(uid))
        user = User.objects.get(pk=user_id, is_active=True)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist) as exc:
        raise AccountValidationError("Invalid or expired password reset link.") from exc

    if not _token_generator.check_token(user, token):
        raise AccountValidationError("Invalid or expired password reset link.")

    user.set_password(new_password)
    user.failed_login_attempts = 0
    user.locked_until = None
    user.save(update_fields=["password", "failed_login_attempts", "locked_until"])


def get_profile(user: User) -> dict:
    """Return profile, style preferences, and favourite colours."""
    prefs = list(Preferences.objects.filter(user=user).order_by("preference_id"))
    styles = [p.style for p in prefs if p.style]
    favorite_colors = prefs[0].favorite_colors if prefs else []
    data = _serialize_user_summary(user)
    data["styles"] = styles
    data["favorite_colors"] = favorite_colors
    return data


@transaction.atomic
def update_profile(
    user: User,
    *,
    name: str | None = None,
    email: str | None = None,
    city: str | None = None,
    allow_corrections_for_training: bool | None = None,
    styles: list[str] | None = None,
    favorite_colors: list[str] | None = None,
) -> dict:
    """Update user profile and sync Preferences rows."""
    update_fields = []
    if name is not None:
        cleaned_name = name.strip()
        if not cleaned_name:
            raise AccountValidationError("Name cannot be empty.")
        user.name = cleaned_name
        update_fields.append("name")

    if email is not None:
        cleaned_email = email.strip().lower()
        if User.objects.filter(email=cleaned_email).exclude(pk=user.pk).exists():
            raise AccountValidationError("An account with this email already exists.")
        user.email = cleaned_email
        update_fields.append("email")

    if city is not None:
        user.city = city.strip()
        update_fields.append("city")

    if allow_corrections_for_training is not None:
        user.allow_corrections_for_training = bool(allow_corrections_for_training)
        update_fields.append("allow_corrections_for_training")

    if update_fields:
        user.save(update_fields=update_fields)

    if styles is not None or favorite_colors is not None:
        existing_prefs = list(Preferences.objects.filter(user=user))
        current_colors = (
            favorite_colors
            if favorite_colors is not None
            else (existing_prefs[0].favorite_colors if existing_prefs else [])
        )
        current_colors = [str(c).strip() for c in current_colors if str(c).strip()]

        if styles is not None:
            cleaned_styles = []
            seen = set()
            for s in styles:
                tag = str(s).strip().lower()
                if tag and tag not in seen:
                    seen.add(tag)
                    cleaned_styles.append(tag)
            Preferences.objects.filter(user=user).delete()
            if cleaned_styles:
                Preferences.objects.bulk_create(
                    [
                        Preferences(user=user, style=tag, favorite_colors=current_colors)
                        for tag in cleaned_styles
                    ]
                )
            elif current_colors:
                Preferences.objects.create(user=user, style="", favorite_colors=current_colors)
        else:
            if existing_prefs:
                Preferences.objects.filter(user=user).update(favorite_colors=current_colors)
            elif current_colors:
                Preferences.objects.create(user=user, style="", favorite_colors=current_colors)

    return get_profile(user)


def change_password(user: User, *, current_password: str, new_password: str) -> None:
    """Verify current password and set a new validated password."""
    if not user.check_password(current_password):
        raise AccountValidationError("Current password is incorrect.")
    validate_password_strength(new_password)
    user.set_password(new_password)
    user.save(update_fields=["password"])


def delete_account(user: User, *, confirmation: str) -> None:
    """Delete user account, cascading DB rows and media/users/<id>/ files."""
    if confirmation.strip() not in ("DELETE", user.email):
        raise AccountValidationError("Type DELETE to confirm account deletion.")
    user_media_dir = Path(settings.MEDIA_ROOT) / "users" / str(user.user_id)
    user.delete()
    if user_media_dir.exists() and user_media_dir.is_dir():
        shutil.rmtree(user_media_dir, ignore_errors=True)


def get_ai_settings(user: User) -> dict:
    """Return user AI settings without ever exposing the raw or encrypted key."""
    obj = UserAISettings.objects.filter(user=user).first()
    if obj is None:
        return {
            "provider": UserAISettings.PROVIDER_GEMINI,
            "model": DEFAULT_MODELS[UserAISettings.PROVIDER_GEMINI],
            "has_key": False,
            "key_last4": "",
            "updated_at": None,
            "last_verified_at": None,
        }
    return {
        "provider": obj.provider,
        "model": obj.model,
        "has_key": bool(obj.api_key_encrypted or obj.provider == UserAISettings.PROVIDER_FAKE),
        "key_last4": obj.key_last4,
        "updated_at": obj.updated_at.isoformat() if obj.updated_at else None,
        "last_verified_at": obj.last_verified_at.isoformat() if obj.last_verified_at else None,
    }


def update_ai_settings(
    user: User,
    *,
    provider: str,
    model: str | None = None,
    api_key: str | None = None,
) -> dict:
    """Create or update AI settings, encrypting any newly supplied API key."""
    if provider not in DEFAULT_MODELS:
        raise AccountValidationError(f"Unsupported provider: {provider}")
    cleaned_model = (model or "").strip() or DEFAULT_MODELS[provider]

    obj, _ = UserAISettings.objects.get_or_create(
        user=user,
        defaults={"provider": provider, "model": cleaned_model},
    )
    obj.provider = provider
    obj.model = cleaned_model

    if api_key is not None and api_key.strip():
        plain = api_key.strip()
        obj.api_key_encrypted = encrypt_api_key(plain)
        obj.key_last4 = plain[-4:] if len(plain) >= 4 else plain
        obj.last_verified_at = None

    obj.save()
    return get_ai_settings(user)


def test_ai_settings(user: User) -> tuple[bool, str]:
    """Run a lightweight text-only test against the configured AI provider."""
    from ai.service import test_user_ai_connection

    try:
        ok, message = test_user_ai_connection(user)
    except AIProviderError as exc:
        return False, exc.message

    UserAISettings.objects.filter(user=user).update(last_verified_at=timezone.now())
    return ok, message


def delete_ai_key(user: User) -> dict:
    """Remove the user's stored AI API key."""
    obj = UserAISettings.objects.filter(user=user).first()
    if obj:
        obj.api_key_encrypted = ""
        obj.key_last4 = ""
        obj.last_verified_at = None
        obj.save(update_fields=["api_key_encrypted", "key_last4", "last_verified_at", "updated_at"])
    return get_ai_settings(user)


def export_user_data(user: User) -> dict:
    """Export all user-owned data as JSON (NFR-06) without secrets."""
    profile = get_profile(user)
    ai_meta = get_ai_settings(user)

    wardrobe_items = []
    if hasattr(user, "clothing_items"):
        wardrobe_items = list(
            user.clothing_items.values(
                "clothing_id",
                "name",
                "category",
                "color",
                "color_hex",
                "season",
                "occasions",
                "confidence",
                "wear_count",
                "notes",
                "ai_description",
                "ai_profile",
                "needs_review",
                "user_corrected",
                "added_on",
            )
        )

    outfits = []
    if hasattr(user, "outfits"):
        outfits = list(user.outfits.values("outfit_id", "occasion", "created_at"))

    history_entries = []
    if hasattr(user, "outfit_history"):
        history_entries = list(
            user.outfit_history.values(
                "history_id", "outfit_id", "worn_date", "weather_note", "occasion"
            )
        )

    return {
        "exported_at": timezone.now().isoformat(),
        "profile": profile,
        "ai_settings": ai_meta,
        "wardrobe": wardrobe_items,
        "outfits": outfits,
        "history": history_entries,
    }
