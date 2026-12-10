"""Outfit, OutfitItem, and OutfitFeedback models."""
from django.conf import settings
from django.db import models
from django.utils import timezone

from wardrobe.models import Clothing


class Outfit(models.Model):
    """Saved or recommended outfit combination."""

    outfit_id = models.AutoField(primary_key=True)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="outfits",
    )
    occasion = models.CharField(max_length=40, default="Casual")
    weather_band = models.CharField(max_length=32, default="moderate")
    is_saved = models.BooleanField(default=False)
    signature = models.CharField(max_length=128, blank=True, default="", db_index=True)
    explanation = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = "outfits"
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"Outfit {self.outfit_id} ({self.occasion})"


class OutfitItem(models.Model):
    """Join table linking outfits to clothing items."""

    id = models.AutoField(primary_key=True)
    outfit = models.ForeignKey(Outfit, on_delete=models.CASCADE, related_name="items")
    clothing = models.ForeignKey(
        Clothing, on_delete=models.CASCADE, related_name="outfit_links"
    )
    slot = models.CharField(max_length=32, default="top")

    class Meta:
        db_table = "outfit_items"
        unique_together = ("outfit", "clothing")


class OutfitFeedback(models.Model):
    """User like/dislike feedback on an outfit."""

    LIKE = "like"
    DISLIKE = "dislike"
    VALUE_CHOICES = [(LIKE, "Like"), (DISLIKE, "Dislike")]

    feedback_id = models.AutoField(primary_key=True)
    outfit = models.ForeignKey(Outfit, on_delete=models.CASCADE, related_name="feedbacks")
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="outfit_feedbacks",
    )
    value = models.CharField(max_length=16, choices=VALUE_CHOICES)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = "outfit_feedback"
        unique_together = ("outfit", "user")
