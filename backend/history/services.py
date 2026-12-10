"""Business logic for wear history, wear_count recomputation, and insights (FR-08)."""
from datetime import date, timedelta

from django.db import transaction
from django.db.models import Count
from django.http import Http404
from django.utils import timezone

from recommendations.models import Outfit
from wardrobe.models import Clothing
from wardrobe.services import serialize_clothing
from .models import OutfitHistory


def recompute_wear_counts(user) -> None:
    """Recompute Clothing.wear_count from OutfitHistory for all user items (SRS 7.2)."""
    counts = dict(
        OutfitHistory.objects.filter(user=user)
        .values("outfit__items__clothing_id")
        .annotate(total=Count("history_id"))
        .values_list("outfit__items__clothing_id", "total")
    )
    items = list(Clothing.objects.filter(user=user))
    to_update = []
    for item in items:
        new_count = int(counts.get(item.clothing_id, 0) or 0)
        if item.wear_count != new_count:
            item.wear_count = new_count
            to_update.append(item)
    if to_update:
        Clothing.objects.bulk_update(to_update, ["wear_count"])


def _serialize_history(entry: OutfitHistory, request=None) -> dict:
    items = [
        serialize_clothing(oi.clothing, request=request)
        for oi in entry.outfit.items.select_related("clothing").all()
    ]
    return {
        "history_id": entry.history_id,
        "outfit_id": entry.outfit_id,
        "worn_date": entry.worn_date.isoformat(),
        "weather_note": entry.weather_note,
        "occasion": entry.occasion,
        "items": items,
    }


@transaction.atomic
def log_outfit_worn(
    user,
    *,
    outfit_id: int,
    worn_date: date | None = None,
    weather_note: str = "",
    occasion: str = "",
    request=None,
) -> dict:
    """Record that an outfit was worn and recompute item wear_counts."""
    outfit = Outfit.objects.filter(outfit_id=outfit_id, user=user).first()
    if outfit is None:
        raise Http404("Outfit not found.")
    entry = OutfitHistory.objects.create(
        user=user,
        outfit=outfit,
        worn_date=worn_date or timezone.localdate(),
        weather_note=weather_note.strip(),
        occasion=(occasion or outfit.occasion or "").strip(),
    )
    recompute_wear_counts(user)
    return _serialize_history(entry, request=request)


def list_history(user, request=None) -> list[dict]:
    """List all worn outfit entries for the user."""
    entries = (
        OutfitHistory.objects.filter(user=user)
        .select_related("outfit")
        .prefetch_related("outfit__items__clothing")
    )
    return [_serialize_history(e, request=request) for e in entries]


@transaction.atomic
def delete_history_entry(user, history_id: int) -> None:
    """Delete a history entry and recompute wear_counts."""
    entry = OutfitHistory.objects.filter(history_id=history_id, user=user).first()
    if entry is None:
        raise Http404("History entry not found.")
    entry.delete()
    recompute_wear_counts(user)


def get_history_insights(user, request=None) -> dict:
    """Compute most/least worn, unworn 60+ days, and 90-day utilisation %."""
    items = list(Clothing.objects.filter(user=user))
    total_items = len(items)
    if total_items == 0:
        return {
            "total_items": 0,
            "utilisation_pct": 0.0,
            "most_worn": [],
            "least_worn": [],
            "unworn_60_days": [],
        }

    today = timezone.localdate()
    cutoff_60 = today - timedelta(days=60)
    cutoff_90 = today - timedelta(days=90)

    last_worn_map: dict[int, date] = {}
    worn_90_ids: set[int] = set()

    history_rows = (
        OutfitHistory.objects.filter(user=user)
        .prefetch_related("outfit__items")
        .order_by("-worn_date")
    )
    for row in history_rows:
        for oi in row.outfit.items.all():
            cid = oi.clothing_id
            if cid not in last_worn_map:
                last_worn_map[cid] = row.worn_date
            if row.worn_date >= cutoff_90:
                worn_90_ids.add(cid)

    utilisation_pct = round((len(worn_90_ids) / total_items) * 100.0, 1)

    sorted_desc = sorted(items, key=lambda it: (-it.wear_count, it.clothing_id))
    sorted_asc = sorted(items, key=lambda it: (it.wear_count, it.clothing_id))

    unworn_60 = [
        it
        for it in items
        if (it.clothing_id not in last_worn_map) or (last_worn_map[it.clothing_id] <= cutoff_60)
    ]

    return {
        "total_items": total_items,
        "utilisation_pct": utilisation_pct,
        "most_worn": [serialize_clothing(it, request=request) for it in sorted_desc[:5]],
        "least_worn": [serialize_clothing(it, request=request) for it in sorted_asc[:5]],
        "unworn_60_days": [serialize_clothing(it, request=request) for it in unworn_60],
    }
