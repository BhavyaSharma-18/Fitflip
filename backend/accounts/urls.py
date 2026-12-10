"""URL routes for accounts app."""
from django.urls import path

from .views import (
    AISettingsKeyDeleteView,
    AISettingsTestView,
    AISettingsView,
    ChangePasswordView,
    DemoLoginView,
    LoginView,
    PasswordResetConfirmView,
    PasswordResetRequestView,
    ProfileExportView,
    ProfileView,
    RegisterView,
)

urlpatterns = [
    path("auth/register", RegisterView.as_view(), name="auth-register"),
    path("auth/login", LoginView.as_view(), name="auth-login"),
    path("auth/demo-login", DemoLoginView.as_view(), name="auth-demo-login"),
    path("auth/password-reset", PasswordResetRequestView.as_view(), name="auth-password-reset"),
    path(
        "auth/password-reset/confirm",
        PasswordResetConfirmView.as_view(),
        name="auth-password-reset-confirm",
    ),
    path("profile", ProfileView.as_view(), name="profile"),
    path("profile/change-password", ChangePasswordView.as_view(), name="profile-change-password"),
    path("profile/export", ProfileExportView.as_view(), name="profile-export"),
    path("ai-settings", AISettingsView.as_view(), name="ai-settings"),
    path("ai-settings/test", AISettingsTestView.as_view(), name="ai-settings-test"),
    path("ai-settings/key", AISettingsKeyDeleteView.as_view(), name="ai-settings-key-delete"),
]
