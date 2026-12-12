"""Idempotent demo account seeder with garments, preferences, AI settings, and wear history."""
from datetime import timedelta
from io import BytesIO
from pathlib import Path

from django.db import transaction
from django.utils import timezone
from PIL import Image, ImageDraw

from accounts.models import Preferences, User, UserAISettings
from history.models import OutfitHistory
from history.services import recompute_wear_counts
from recommendations.models import Outfit, OutfitFeedback, OutfitItem
from wardrobe.image_utils import hex_to_hsv, save_user_image
from wardrobe.models import Clothing

DEMO_EMAIL = "demo@fitflip.local"
DEMO_PASSWORD = "DemoPassword1"

_DEMO_GARMENTS = [
    {
        "name": "Classic White Crew Tee",
        "category": "T-shirt",
        "slot": "top",
        "color": "Off-White",
        "color_hex": "#F4F1EA",
        "occasions": ["Casual", "College"],
        "season": ["summer", "spring", "all-season"],
        "warmth": 1,
        "breathability": 5,
        "waterproof": False,
        "formality": 1,
        "is_neutral": True,
        "length": None,
        "style_tags": ["minimal", "casual"],
        "description": "A clean off-white cotton crew-neck T-shirt with short sleeves. Breathable everyday staple for warm days.",
    },
    {
        "name": "Sky Oxford Button-Down",
        "category": "shirt",
        "slot": "top",
        "color": "Sky Blue",
        "color_hex": "#8FB2D4",
        "occasions": ["Office", "Casual", "Party"],
        "season": ["all-season"],
        "warmth": 2,
        "breathability": 4,
        "waterproof": False,
        "formality": 4,
        "is_neutral": False,
        "length": None,
        "style_tags": ["minimal", "smart-casual"],
        "description": "A crisp sky-blue Oxford cotton button-down shirt with long sleeves. Pairs effortlessly with trousers or jeans.",
    },
    {
        "name": "Black Tailored Blazer",
        "category": "jacket",
        "slot": "outer",
        "color": "Charcoal Black",
        "color_hex": "#1F2024",
        "occasions": ["Office", "Formal", "Party"],
        "season": ["autumn", "winter", "all-season"],
        "warmth": 4,
        "breathability": 2,
        "waterproof": False,
        "formality": 5,
        "is_neutral": True,
        "length": "short",
        "style_tags": ["minimal", "formal"],
        "description": "A structured charcoal-black single-breasted blazer. Elevates shirts and trousers for office or formal events.",
    },
    {
        "name": "Olive Waterproof Shell",
        "category": "jacket",
        "slot": "outer",
        "color": "Olive",
        "color_hex": "#556B2F",
        "occasions": ["Casual", "College"],
        "season": ["monsoon", "autumn", "winter"],
        "warmth": 4,
        "breathability": 2,
        "waterproof": True,
        "formality": 2,
        "is_neutral": True,
        "length": "short",
        "style_tags": ["casual", "sporty"],
        "description": "A water-resistant olive hooded shell jacket. Ideal outer layer for rainy commutes and cool evenings.",
    },
    {
        "name": "Indigo Straight Jeans",
        "category": "jeans",
        "slot": "bottom",
        "color": "Indigo",
        "color_hex": "#2B3A55",
        "occasions": ["Casual", "College"],
        "season": ["all-season"],
        "warmth": 3,
        "breathability": 3,
        "waterproof": False,
        "formality": 2,
        "is_neutral": True,
        "length": "full",
        "style_tags": ["casual", "streetwear"],
        "description": "Full-length dark indigo denim jeans in a straight cut. Durable everyday bottom for moderate to cool weather.",
    },
    {
        "name": "Stone Pleated Trousers",
        "category": "trousers",
        "slot": "bottom",
        "color": "Stone",
        "color_hex": "#9C9488",
        "occasions": ["Office", "Formal", "Party"],
        "season": ["all-season"],
        "warmth": 2,
        "breathability": 4,
        "waterproof": False,
        "formality": 4,
        "is_neutral": True,
        "length": "full",
        "style_tags": ["minimal", "formal"],
        "description": "Full-length stone-grey tailored trousers with a relaxed drape. Breathable enough for warm office days.",
    },
    {
        "name": "White Canvas Sneakers",
        "category": "shoes",
        "slot": "footwear",
        "color": "White",
        "color_hex": "#EFECE6",
        "occasions": ["Casual", "College", "Sports"],
        "season": ["all-season"],
        "warmth": 2,
        "breathability": 4,
        "waterproof": False,
        "formality": 2,
        "is_neutral": True,
        "length": None,
        "style_tags": ["minimal", "casual", "sporty"],
        "description": "Low-top white canvas sneakers with a clean rubber sole. Versatile everyday footwear.",
    },
    {
        "name": "Tan Leather Loafers",
        "category": "shoes",
        "slot": "footwear",
        "color": "Tan",
        "color_hex": "#B88655",
        "occasions": ["Office", "Formal", "Party", "Casual"],
        "season": ["all-season"],
        "warmth": 2,
        "breathability": 3,
        "waterproof": True,
        "formality": 4,
        "is_neutral": True,
        "length": None,
        "style_tags": ["minimal", "formal"],
        "description": "Closed-toe tan leather loafers with a low stacked heel. Suited for office, smart-casual, and rainy commutes.",
    },
    {
        "name": "Terracotta Linen Dress",
        "category": "dress",
        "slot": "one_piece",
        "color": "Terracotta",
        "color_hex": "#B4532A",
        "occasions": ["Casual", "Party"],
        "season": ["summer", "spring"],
        "warmth": 1,
        "breathability": 5,
        "waterproof": False,
        "formality": 3,
        "is_neutral": False,
        "length": "knee",
        "style_tags": ["minimal", "casual"],
        "description": "A breathable terracotta linen midi dress with a relaxed silhouette. Ideal for warm days and casual gatherings.",
    },
]


DEMO_ASSETS_DIR = Path(__file__).resolve().parent / "demo_assets"


def _load_demo_image_bytes(spec: dict) -> bytes:
    """Load real bundled garment photo from demo_assets, falling back to silhouette card."""
    slug = spec["name"].lower().replace(" ", "_").replace("-", "_")
    asset_path = DEMO_ASSETS_DIR / f"{slug}.jpg"
    if asset_path.exists():
        return asset_path.read_bytes()
    return _render_garment_card_jpeg(spec["color_hex"], spec["slot"])


def _render_garment_card_jpeg(hex_color: str, slot: str) -> bytes:
    """Generate a clean editorial garment silhouette JPEG for demo items."""
    img = Image.new("RGB", (600, 800), (243, 237, 228))
    draw = ImageDraw.Draw(img)

    c = hex_color.lstrip("#")
    rgb = tuple(int(c[i : i + 2], 16) for i in (0, 2, 4))
    outline = (60, 54, 48)

    if slot in ("top", "outer"):
        # Torso + sleeves silhouette
        draw.polygon(
            [(180, 170), (245, 145), (355, 145), (420, 170), (500, 290), (435, 330), (395, 255), (395, 620), (205, 620), (205, 255), (165, 330), (100, 290)],
            fill=rgb,
            outline=outline,
        )
    elif slot == "bottom":
        # Trousers/jeans silhouette
        draw.polygon(
            [(190, 150), (410, 150), (430, 660), (325, 660), (300, 360), (275, 660), (170, 660)],
            fill=rgb,
            outline=outline,
        )
    elif slot == "one_piece":
        # Dress silhouette
        draw.polygon(
            [(220, 140), (380, 140), (400, 290), (465, 660), (135, 660), (200, 290)],
            fill=rgb,
            outline=outline,
        )
    else:
        # Footwear silhouette
        draw.rounded_rectangle([130, 380, 470, 540], radius=45, fill=rgb, outline=outline, width=4)
        draw.rectangle([130, 515, 470, 555], fill=(230, 224, 214), outline=outline)

    buf = BytesIO()
    img.save(buf, format="JPEG", quality=85)
    return buf.getvalue()


@transaction.atomic
def seed_demo_account() -> User:
    """Create or return the populated FitFlip demo account."""
    user, created = User.objects.get_or_create(
        email=DEMO_EMAIL,
        defaults={
            "name": "Avery (Demo)",
            "city": "Bengaluru",
            "role": "user",
        },
    )
    if created:
        user.set_password(DEMO_PASSWORD)
        user.save(update_fields=["password"])

    # Ensure Preferences exist
    if not Preferences.objects.filter(user=user).exists():
        for tag in ("minimal", "casual", "smart-casual"):
            Preferences.objects.create(
                user=user,
                style=tag,
                favorite_colors=["navy", "cream", "olive"],
            )

    # Ensure Demo AI Provider is configured so Upload works out of the box
    UserAISettings.objects.get_or_create(
        user=user,
        defaults={
            "provider": UserAISettings.PROVIDER_FAKE,
            "model": "fake-v1",
            "last_verified_at": timezone.now(),
        },
    )

    # Seed garments + outfits + history only if wardrobe is currently empty
    if not Clothing.objects.filter(user=user).exists():
        created_items: list[Clothing] = []
        for idx, spec in enumerate(_DEMO_GARMENTS):
            jpeg_bytes = _load_demo_image_bytes(spec)
            rel_path = save_user_image(user.user_id, jpeg_bytes)
            item = Clothing.objects.create(
                user=user,
                image_path=rel_path,
                image_phash=f"demo{idx:012x}",
                name=spec["name"],
                category=spec["category"],
                slot=spec["slot"],
                color=spec["color"],
                color_hex=spec["color_hex"],
                color_hsv=hex_to_hsv(spec["color_hex"]),
                season=spec["season"],
                occasions=spec["occasions"],
                confidence=0.95,
                ai_description=spec["description"],
                ai_profile={
                    "name": spec["name"],
                    "category": spec["category"],
                    "slot": spec["slot"],
                    "primary_color": {"name": spec["color"], "hex": spec["color_hex"]},
                    "is_neutral": spec["is_neutral"],
                    "warmth": spec["warmth"],
                    "breathability": spec["breathability"],
                    "waterproof": spec["waterproof"],
                    "formality": spec["formality"],
                    "length": spec["length"],
                    "occasions": spec["occasions"],
                    "seasons": spec["season"],
                    "style_tags": spec["style_tags"],
                    "description": spec["description"],
                    "confidence": 0.95,
                    "prompt_version": "v1.0",
                },
                needs_review=False,
            )
            created_items.append(item)

        # Saved & worn outfits for rich History + Dashboard + 7-day penalty demo
        by_name = {it.name: it for it in created_items}

        casual_items = [
            by_name["Classic White Crew Tee"],
            by_name["Indigo Straight Jeans"],
            by_name["White Canvas Sneakers"],
        ]
        casual_outfit = Outfit.objects.create(
            user=user,
            occasion="Casual",
            weather_band="warm",
            is_saved=True,
            signature="-".join(str(i.clothing_id) for i in sorted(casual_items, key=lambda x: x.clothing_id)),
            explanation="Neutral palette, breathable cotton tee, suits warm weather.",
        )
        OutfitItem.objects.bulk_create(
            [OutfitItem(outfit=casual_outfit, clothing=it, slot=it.slot) for it in casual_items]
        )
        OutfitFeedback.objects.create(outfit=casual_outfit, user=user, value=OutfitFeedback.LIKE)

        office_items = [
            by_name["Sky Oxford Button-Down"],
            by_name["Stone Pleated Trousers"],
            by_name["Tan Leather Loafers"],
        ]
        office_outfit = Outfit.objects.create(
            user=user,
            occasion="Office",
            weather_band="moderate",
            is_saved=True,
            signature="-".join(str(i.clothing_id) for i in sorted(office_items, key=lambda x: x.clothing_id)),
            explanation="Balanced contrast, fits office formality.",
        )
        OutfitItem.objects.bulk_create(
            [OutfitItem(outfit=office_outfit, clothing=it, slot=it.slot) for it in office_items]
        )

        today = timezone.localdate()
        OutfitHistory.objects.create(
            user=user,
            outfit=casual_outfit,
            worn_date=today - timedelta(days=2),
            weather_note="27°C",
            occasion="Casual",
        )
        OutfitHistory.objects.create(
            user=user,
            outfit=office_outfit,
            worn_date=today - timedelta(days=12),
            weather_note="22°C",
            occasion="Office",
        )
        recompute_wear_counts(user)

    return user
