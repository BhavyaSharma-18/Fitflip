"""Clothing model for FitFlip digital wardrobe."""
from django.conf import settings
from django.db import models
from django.utils import timezone


class Clothing(models.Model):
    """Wardrobe garment item with stored AI profile and denormalised columns."""

    clothing_id = models.AutoField(primary_key=True)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="clothing_items",
    )
    image_path = models.CharField(max_length=500)
    image_phash = models.CharField(max_length=64, blank=True, default="", db_index=True)

    name = models.CharField(max_length=150, default="Clothing Item")
    category = models.CharField(max_length=40, default="T-shirt")
    slot = models.CharField(max_length=32, default="top")
    color = models.CharField(max_length=60, default="Gray")
    color_hex = models.CharField(max_length=7, default="#808080")
    color_hsv = models.JSONField(default=list, blank=True)

    season = models.JSONField(default=list, blank=True)
    occasions = models.JSONField(default=list, blank=True)
    confidence = models.FloatField(default=1.0)
    wear_count = models.PositiveIntegerField(default=0)
    notes = models.TextField(blank=True, default="")

    ai_profile = models.JSONField(default=dict, blank=True)
    ai_description = models.TextField(blank=True, default="")
    needs_review = models.BooleanField(default=False)
    user_corrected = models.BooleanField(default=False)
    added_on = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = "clothing"
        indexes = [
            models.Index(fields=["user", "category"], name="clothing_user_cat_idx"),
        ]
        ordering = ["-added_on"]

    def __str__(self) -> str:
        return f"{self.name} ({self.category})"
