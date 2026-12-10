"""OutfitHistory model for wear tracking (FR-08)."""
from django.conf import settings
from django.db import models
from django.utils import timezone

from recommendations.models import Outfit


class OutfitHistory(models.Model):
    """Records when an outfit was worn, driving wear_count and 7-day freshness."""

    history_id = models.AutoField(primary_key=True)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="outfit_history",
    )
    outfit = models.ForeignKey(
        Outfit, on_delete=models.CASCADE, related_name="history_entries"
    )
    worn_date = models.DateField(default=timezone.localdate)
    weather_note = models.CharField(max_length=120, blank=True, default="")
    occasion = models.CharField(max_length=40, blank=True, default="")
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = "outfit_history"
        ordering = ["-worn_date", "-created_at"]

    def __str__(self) -> str:
        return f"History {self.history_id}: outfit {self.outfit_id} on {self.worn_date}"
