"""Serializers for wardrobe endpoints."""
from rest_framework import serializers
from ai.schema import CATEGORIES


class ClothingUpdateSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=150, required=False)
    category = serializers.ChoiceField(choices=list(CATEGORIES), required=False)
    color = serializers.CharField(max_length=60, required=False)
    color_hex = serializers.RegexField(regex=r"^#[0-9A-Fa-f]{6}$", required=False)
    season = serializers.ListField(child=serializers.CharField(max_length=32), required=False)
    occasions = serializers.ListField(child=serializers.CharField(max_length=32), required=False)
    notes = serializers.CharField(required=False, allow_blank=True)
    needs_review = serializers.BooleanField(required=False)
