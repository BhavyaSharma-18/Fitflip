"""Serializers for recommendations endpoints."""
from rest_framework import serializers


class OutfitSaveSerializer(serializers.Serializer):
    outfit_id = serializers.IntegerField(required=False)
    clothing_ids = serializers.ListField(
        child=serializers.IntegerField(), required=False, min_length=1
    )
    occasion = serializers.CharField(max_length=40, required=False, default="Casual")
    weather_band = serializers.CharField(max_length=32, required=False, default="moderate")
    explanation = serializers.CharField(required=False, allow_blank=True, default="")


class OutfitFeedbackSerializer(serializers.Serializer):
    value = serializers.ChoiceField(choices=["like", "dislike"])
