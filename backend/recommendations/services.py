"""Service layer for outfit recommendations, saving, and feedback."""
from django.db import transaction
from django.http import Http404

from accounts.models import Preferences
from history.models import OutfitHistory
from wardrobe.models import Clothing
from wardrobe.services import serialize_clothing
from .engine import generate_recommendations
from .models import Outfit, OutfitFeedback, OutfitItem


def _serialize_outfit(outfit: Outfit, request=None) -> dict:
    items = [
        serialize_clothing(link.clothing, request=request)
        for link in outfit.items.select_related("clothing").all()
    ]
    return {
        "outfit_id": outfit.outfit_id,
        "occasion": outfit.occasion,
        "weather_band": outfit.weather_band,
        "is_saved": outfit.is_saved,
        "signature": outfit.signature,
        "explanation": outfit.explanation,
        "created_at": outfit.created_at.isoformat(),
        "items": items,
    }


def get_recommendations_for_user(
    user,
    *,
    occasion: str = "Casual",
    weather: str | None = "moderate",
    temp_c: float | None = None,
    rainy: bool = False,
    exclude_signatures: set[str] | None = None,
    request=None,
) -> dict:
    """Compute recommendations from DB records only and persist candidate Outfits for feedback/save."""
    items = list(Clothing.objects.filter(user=user))
    prefs = list(Preferences.objects.filter(user=user))
    user_styles = {p.style for p in prefs if p.style}
    fav_colors = set(prefs[0].favorite_colors) if prefs else set()

    liked_ids: set[int] = set()
    disliked_ids: set[int] = set()
    feedbacks = OutfitFeedback.objects.filter(user=user).prefetch_related("outfit__items")
    for fb in feedbacks:
        cids = [oi.clothing_id for oi in fb.outfit.items.all()]
        if fb.value == OutfitFeedback.LIKE:
            liked_ids.update(cids)
        elif fb.value == OutfitFeedback.DISLIKE:
            disliked_ids.update(cids)

    last_worn_map = {}
    history_rows = (
        OutfitHistory.objects.filter(user=user)
        .prefetch_related("outfit__items")
        .order_by("-worn_date")
    )
    for row in history_rows:
        for oi in row.outfit.items.all():
            if oi.clothing_id not in last_worn_map:
                last_worn_map[oi.clothing_id] = row.worn_date

    result = generate_recommendations(
        items=items,
        occasion=occasion or "Casual",
        weather=weather,
        temp_c=temp_c,
        rainy=rainy,
        user_styles=user_styles,
        fav_colors=fav_colors,
        liked_ids=liked_ids,
        disliked_ids=disliked_ids,
        last_worn_map=last_worn_map,
        exclude_signatures=exclude_signatures,
    )

    serialized_outfits = []
    for entry in result["outfits"]:
        outfit, created = Outfit.objects.get_or_create(
            user=user,
            signature=entry["signature"],
            occasion=result["occasion"],
            weather_band=result["weather_band"],
            defaults={"explanation": entry["explanation"]},
        )
        if created:
            OutfitItem.objects.bulk_create(
                [
                    OutfitItem(outfit=outfit, clothing=it, slot=it.slot)
                    for it in entry["items"]
                ]
            )
        elif entry["explanation"] != outfit.explanation:
            outfit.explanation = entry["explanation"]
            outfit.save(update_fields=["explanation"])

        data = _serialize_outfit(outfit, request=request)
        data["score"] = entry["score"]
        data["breakdown"] = entry["breakdown"]
        serialized_outfits.append(data)

    return {
        "weather_band": result["weather_band"],
        "rainy": result["rainy"],
        "occasion": result["occasion"],
        "missing_categories": result["missing_categories"],
        "message": result["message"],
        "outfits": serialized_outfits,
    }


@transaction.atomic
def save_outfit_for_user(
    user,
    *,
    outfit_id: int | None = None,
    clothing_ids: list[int] | None = None,
    occasion: str = "Casual",
    weather_band: str = "moderate",
    explanation: str = "",
    request=None,
) -> dict:
    """Mark an existing outfit saved or create & save an outfit from clothing_ids."""
    if outfit_id is not None:
        outfit = Outfit.objects.filter(outfit_id=outfit_id, user=user).first()
        if outfit is None:
            raise Http404("Outfit not found.")
        outfit.is_saved = True
        outfit.save(update_fields=["is_saved"])
        return _serialize_outfit(outfit, request=request)

    cids = list(dict.fromkeys(clothing_ids or []))
    owned_items = list(Clothing.objects.filter(user=user, clothing_id__in=cids))
    if len(owned_items) != len(cids) or not owned_items:
        raise Http404("One or more clothing items not found.")

    sig = "-".join(str(x) for x in sorted(cids))
    outfit = Outfit.objects.create(
        user=user,
        occasion=occasion,
        weather_band=weather_band,
        is_saved=True,
        signature=sig,
        explanation=explanation,
    )
    OutfitItem.objects.bulk_create(
        [OutfitItem(outfit=outfit, clothing=it, slot=it.slot) for it in owned_items]
    )
    return _serialize_outfit(outfit, request=request)


def list_saved_outfits(user, request=None) -> list[dict]:
    """List outfits saved by the user."""
    outfits = Outfit.objects.filter(user=user, is_saved=True).prefetch_related("items__clothing")
    return [_serialize_outfit(o, request=request) for o in outfits]


def record_outfit_feedback(user, outfit_id: int, value: str) -> dict:
    """Record like or dislike feedback for an outfit owned by the user."""
    outfit = Outfit.objects.filter(outfit_id=outfit_id, user=user).first()
    if outfit is None:
        raise Http404("Outfit not found.")
    fb, _ = OutfitFeedback.objects.update_or_create(
        outfit=outfit,
        user=user,
        defaults={"value": value},
    )
    return {
        "feedback_id": fb.feedback_id,
        "outfit_id": outfit.outfit_id,
        "value": fb.value,
    }
