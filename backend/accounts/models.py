"""User, Preferences, and UserAISettings models for FitFlip."""
from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager
from django.contrib.auth.models import PermissionsMixin
from django.db import models
from django.utils import timezone


class UserManager(BaseUserManager):
    """Manager for FitFlip custom User model using email as username."""

    def create_user(self, email: str, name: str, password: str | None = None, **extra_fields):
        if not email:
            raise ValueError("Email address is required.")
        email = self.normalize_email(email).lower()
        user = self.model(email=email, name=name.strip(), **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email: str, name: str, password: str | None = None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("role", "admin")
        return self.create_user(email=email, name=name, password=password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    """Custom user model matching SRS 7.1 + MVP privacy & lockout fields."""

    user_id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=150)
    email = models.EmailField(unique=True, max_length=254)
    city = models.CharField(max_length=120, blank=True, default="")
    role = models.CharField(max_length=20, default="user")
    created_at = models.DateTimeField(default=timezone.now)
    allow_corrections_for_training = models.BooleanField(default=False)

    # Login lockout tracking (FR-01)
    failed_login_attempts = models.PositiveIntegerField(default=0)
    locked_until = models.DateTimeField(null=True, blank=True)

    # Django admin/auth flags
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["name"]

    class Meta:
        db_table = "users"

    def __str__(self) -> str:
        return f"{self.email} ({self.user_id})"


class Preferences(models.Model):
    """User style preferences (one row per style tag) and favourite colours."""

    preference_id = models.AutoField(primary_key=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="preferences")
    style = models.CharField(max_length=60)
    favorite_colors = models.JSONField(default=list, blank=True)

    class Meta:
        db_table = "preferences"
        unique_together = ("user", "style")

    def __str__(self) -> str:
        return f"{self.user_id}:{self.style}"


class UserAISettings(models.Model):
    """1:1 user AI provider configuration with Fernet-encrypted API key."""

    PROVIDER_GEMINI = "gemini"
    PROVIDER_CLAUDE = "claude"
    PROVIDER_OPENAI = "openai"
    PROVIDER_FAKE = "fake"

    PROVIDER_CHOICES = [
        (PROVIDER_GEMINI, "Google Gemini"),
        (PROVIDER_CLAUDE, "Anthropic Claude"),
        (PROVIDER_OPENAI, "OpenAI"),
        (PROVIDER_FAKE, "Demo / Test Provider"),
    ]

    user = models.OneToOneField(
        User, on_delete=models.CASCADE, primary_key=True, related_name="ai_settings"
    )
    provider = models.CharField(max_length=32, choices=PROVIDER_CHOICES, default=PROVIDER_GEMINI)
    model = models.CharField(max_length=100, default="gemini-2.5-flash")
    api_key_encrypted = models.TextField(blank=True, default="")
    key_last4 = models.CharField(max_length=4, blank=True, default="")
    updated_at = models.DateTimeField(auto_now=True)
    last_verified_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "user_ai_settings"

    def __str__(self) -> str:
        return f"AI Settings for user {self.user_id} ({self.provider})"
