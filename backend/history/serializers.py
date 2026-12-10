"""Serializers for history endpoints."""
from rest_framework import serializers


class HistoryCreateSerializer(serializers.Serializer):
    outfit_id = serializers.IntegerField()
    worn_date = serializers.DateField(required=False)
    weather_note = serializers.CharField(max_length=120, required=False, allow_blank=True, default="")
    occasion = serializers.CharField(max_length=40, required=False, allow_blank=True, default="")
