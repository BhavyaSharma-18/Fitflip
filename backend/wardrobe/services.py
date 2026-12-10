"""Business logic for wardrobe upload, describe-once AI pipeline, search, and CRUD."""
from pathlib import Path

from django.conf import settings
from django.db.models import Q
from django.http import Http404

from ai.providers import AIProviderError
from ai.schema import CATEGORY_DEFAULT_SLOT
from ai.service import describe_garment_for_user
from .image_utils import (
    delete_user_image,
    hex_to_hsv,
    phash_distance,
    process_uploaded_image,
    save_user_image,
)
from .models import Clothing

LOW_CONFIDENCE_THRESHOLD = 0.70
DUPLICATE_PHASH_THRESHOLD = 6


def serialize_clothing(item: Clothing, request=None) -> dict:
    """Serialize a Clothing record into API JSON."""
    media_url = f"{settings.MEDIA_URL}{item.image_path}"
    if request is not None:
        media_url = request.build_absolute_uri(media_url)
    return {
        "clothing_id": item.clothing_id,
        "name": item.name,
        "category": item.category,
        "slot": item.slot,
        "color": item.color,
        "color_hex": item.color_hex,
        "color_hsv": item.color_hsv,
        "season": item.season,
        "occasions": item.occasions,
        "confidence": item.confidence,
        "wear_count": item.wear_count,
        "notes": item.notes,
        "ai_description": item.ai_description,
        "ai_profile": item.ai_profile,
        "needs_review": item.needs_review,
        "user_corrected": item.user_corrected,
        "image_url": media_url,
        "added_on": item.added_on.isoformat(),
    }


def _find_duplicate(user, phash_hex: str) -> int | None:
    existing = Clothing.objects.filter(user=user).exclude(image_phash="").values(
        "clothing_id", "image_phash"
    )
    for row in existing:
        dist = phash_distance(phash_hex, row["image_phash"])
        if dist is not None and dist <= DUPLICATE_PHASH_THRESHOLD:
            return row["clothing_id"]
    return None


def _apply_profile_to_item(item: Clothing, profile: dict) -> None:
    primary = profile.get("primary_color") or {}
    color_name = primary.get("name", "Gray")
    color_hex = primary.get("hex", "#808080")
    confidence = float(profile.get("confidence", 0.5))

    item.name = profile.get("name") or item.name
    item.category = profile.get("category") or "T-shirt"
    item.slot = profile.get("slot") or CATEGORY_DEFAULT_SLOT.get(item.category, "top")
    item.color = color_name
    item.color_hex = color_hex
    item.color_hsv = hex_to_hsv(color_hex)
    item.season = profile.get("seasons") or ["all-season"]
    item.occasions = profile.get("occasions") or ["Casual"]
    item.confidence = confidence
    item.ai_profile = profile
    item.ai_description = profile.get("description") or ""
    item.needs_review = confidence < LOW_CONFIDENCE_THRESHOLD


def upload_and_describe_clothing(user, uploaded_file, request=None) -> dict:
    """Validate, resize, hash, store image, and run ONE AI description call (with fallback)."""
    jpeg_bytes, phash_hex = process_uploaded_image(uploaded_file)
    duplicate_id = _find_duplicate(user, phash_hex)
    rel_path = save_user_image(user.user_id, jpeg_bytes)

    item = Clothing(
        user=user,
        image_path=rel_path,
        image_phash=phash_hex,
        name="New Clothing Item",
        category="T-shirt",
        slot="top",
        color="Gray",
        color_hex="#808080",
        color_hsv=hex_to_hsv("#808080"),
        season=["all-season"],
        occasions=["Casual"],
        confidence=0.0,
        needs_review=True,
    )

    ai_error = None
    try:
        profile = describe_garment_for_user(user, jpeg_bytes, "image/jpeg")
        _apply_profile_to_item(item, profile)
    except AIProviderError as exc:
        ai_error = {"code": exc.code, "message": exc.message}
        item.needs_review = True

    item.save()
    payload = serialize_clothing(item, request=request)
    payload["duplicate_warning"] = duplicate_id is not None
    payload["duplicate_item_id"] = duplicate_id
    payload["ai_error"] = ai_error
    return payload


def list_clothing_items(user, params: dict, request=None) -> list[dict]:
    """Query user's wardrobe from DB only (never calls AI)."""
    qs = Clothing.objects.filter(user=user)

    category = (params.get("category") or "").strip()
    if category:
        qs = qs.filter(category__iexact=category)

    color = (params.get("color") or "").strip()
    if color:
        qs = qs.filter(color__icontains=color)

    wear_count = params.get("wear_count")
    if wear_count not in (None, ""):
        try:
            qs = qs.filter(wear_count=int(wear_count))
        except ValueError:
            pass

    q = (params.get("q") or "").strip()
    if q:
        qs = qs.filter(
            Q(name__icontains=q)
            | Q(category__icontains=q)
            | Q(color__icontains=q)
            | Q(ai_description__icontains=q)
            | Q(notes__icontains=q)
        )

    items = list(qs)

    season = (params.get("season") or "").strip().lower()
    if season:
        items = [
            it
            for it in items
            if any(str(s).lower() == season for s in (it.season or []))
        ]

    occasion = (params.get("occasion") or "").strip().lower()
    if occasion:
        items = [
            it
            for it in items
            if any(str(o).lower() == occasion for o in (it.occasions or []))
        ]

    return [serialize_clothing(it, request=request) for it in items]


def get_owned_clothing(user, clothing_id: int) -> Clothing:
    """Fetch a Clothing item owned by user or raise 404 (NFR-05)."""
    item = Clothing.objects.filter(clothing_id=clothing_id, user=user).first()
    if item is None:
        raise Http404("Clothing item not found.")
    return item


def update_clothing_item(user, clothing_id: int, data: dict, request=None) -> dict:
    """Update item fields and record user corrections for category/colour."""
    item = get_owned_clothing(user, clothing_id)
    corrected = False

    if "name" in data:
        item.name = data["name"].strip() or item.name
    if "category" in data:
        new_cat = data["category"]
        if new_cat != item.category:
            corrected = True
        item.category = new_cat
        item.slot = CATEGORY_DEFAULT_SLOT.get(new_cat, item.slot)
    if "color" in data:
        new_color = data["color"].strip()
        if new_color.lower() != item.color.lower():
            corrected = True
        item.color = new_color
    if "color_hex" in data:
        item.color_hex = data["color_hex"]
        item.color_hsv = hex_to_hsv(item.color_hex)
    if "season" in data:
        item.season = data["season"]
    if "occasions" in data:
        item.occasions = data["occasions"]
    if "notes" in data:
        item.notes = data["notes"]
    if "needs_review" in data:
        item.needs_review = bool(data["needs_review"])

    if corrected:
        item.user_corrected = True
        item.needs_review = False

    item.save()
    return serialize_clothing(item, request=request)


def delete_clothing_item(user, clothing_id: int) -> None:
    """Delete a clothing item, its image file, and any outfits that become empty."""
    item = get_owned_clothing(user, clothing_id)
    image_path = item.image_path
    affected_outfit_ids = list(
        item.outfit_links.values_list("outfit_id", flat=True)
    ) if hasattr(item, "outfit_links") else []
    item.delete()
    delete_user_image(image_path)

    if affected_outfit_ids:
        from recommendations.models import Outfit

        for outfit in Outfit.objects.filter(outfit_id__in=affected_outfit_ids):
            if not outfit.items.exists():
                outfit.delete()


def redescribe_clothing_item(user, clothing_id: int, request=None) -> dict:
    """Explicit user-triggered re-description using the stored image."""
    item = get_owned_clothing(user, clothing_id)
    abs_path = Path(settings.MEDIA_ROOT) / item.image_path
    if not abs_path.exists():
        raise AIProviderError("bad_output", "Stored image file is missing.")
    image_bytes = abs_path.read_bytes()
    profile = describe_garment_for_user(user, image_bytes, "image/jpeg")
    _apply_profile_to_item(item, profile)
    item.user_corrected = False
    item.save()
    return serialize_clothing(item, request=request)
