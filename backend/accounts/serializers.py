"""Serializers for authentication, profile, and AI settings endpoints."""
from rest_framework import serializers


class RegisterSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=150, min_length=1)
    email = serializers.EmailField(max_length=254)
    password = serializers.CharField(write_only=True, min_length=8)
    city = serializers.CharField(max_length=120, required=False, allow_blank=True, default="")


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField(max_length=254)
    password = serializers.CharField(write_only=True)


class PasswordResetRequestSerializer(serializers.Serializer):
    email = serializers.EmailField(max_length=254)


class PasswordResetConfirmSerializer(serializers.Serializer):
    uid = serializers.CharField()
    token = serializers.CharField()
    new_password = serializers.CharField(write_only=True, min_length=8)


class ProfileUpdateSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=150, required=False)
    email = serializers.EmailField(max_length=254, required=False)
    city = serializers.CharField(max_length=120, required=False, allow_blank=True)
    allow_corrections_for_training = serializers.BooleanField(required=False)
    styles = serializers.ListField(child=serializers.CharField(max_length=60), required=False)
    favorite_colors = serializers.ListField(
        child=serializers.CharField(max_length=40), required=False
    )


class ChangePasswordSerializer(serializers.Serializer):
    current_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True, min_length=8)


class DeleteAccountSerializer(serializers.Serializer):
    confirmation = serializers.CharField(max_length=254)


class AISettingsUpdateSerializer(serializers.Serializer):
    provider = serializers.ChoiceField(choices=["gemini", "claude", "openai", "fake"])
    model = serializers.CharField(max_length=100, required=False, allow_blank=True)
    api_key = serializers.CharField(write_only=True, required=False, allow_blank=True)
