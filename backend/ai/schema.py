"""Pydantic schema and normaliser for AI garment descriptions (Section 6.4)."""
from typing import Literal, Optional
from pydantic import BaseModel, Field, field_validator

CATEGORIES = (
    "T-shirt",
    "shirt",
    "kurta",
    "sweater",
    "hoodie",
    "jacket",
    "jeans",
    "trousers",
    "shorts",
    "skirt",
    "dress",
    "ethnic wear",
    "shoes",
    "accessories",
)

SLOTS = ("top", "bottom", "one_piece", "outer", "footwear", "accessory")
OCCASIONS = ("Casual", "College", "Office", "Party", "Formal", "Sports")
WEATHER_TAGS = ("hot", "warm", "moderate", "cold", "rainy")
SEASONS = ("summer", "winter", "monsoon", "spring", "autumn", "all-season")

CATEGORY_DEFAULT_SLOT = {
    "T-shirt": "top",
    "shirt": "top",
    "kurta": "top",
    "sweater": "top",
    "hoodie": "outer",
    "jacket": "outer",
    "jeans": "bottom",
    "trousers": "bottom",
    "shorts": "bottom",
    "skirt": "bottom",
    "dress": "one_piece",
    "ethnic wear": "one_piece",
    "shoes": "footwear",
    "accessories": "accessory",
}


def _normalize_hex(value: Optional[str], fallback: str = "#808080") -> str:
    if not value or not isinstance(value, str):
        return fallback
    cleaned = value.strip()
    if not cleaned.startswith("#"):
        cleaned = f"#{cleaned}"
    if len(cleaned) == 4:
        cleaned = "#" + "".join(c * 2 for c in cleaned[1:])
    if len(cleaned) != 7:
        return fallback
    try:
        int(cleaned[1:], 16)
    except ValueError:
        return fallback
    return cleaned.upper()


class ColorSpec(BaseModel):
    name: str = "Gray"
    hex: str = "#808080"

    @field_validator("name", mode="before")
    @classmethod
    def clean_name(cls, v):
        return str(v).strip() if v else "Gray"

    @field_validator("hex", mode="before")
    @classmethod
    def clean_hex(cls, v):
        return _normalize_hex(v)


class GarmentProfileSchema(BaseModel):
    name: str = "Clothing Item"
    category: str = "T-shirt"
    slot: str = "top"
    primary_color: ColorSpec = Field(default_factory=ColorSpec)
    secondary_colors: list[ColorSpec] = Field(default_factory=list)
    is_neutral: bool = False
    pattern: Optional[str] = "solid"
    material_guess: Optional[str] = None
    sleeve: Optional[Literal["none", "short", "long"]] = None
    length: Optional[Literal["short", "knee", "full"]] = None
    fit: Optional[str] = None
    warmth: int = 3
    breathability: int = 3
    waterproof: bool = False
    layer: Literal["base", "mid", "outer"] = "base"
    formality: int = 2
    occasions: list[str] = Field(default_factory=lambda: ["Casual"])
    seasons: list[str] = Field(default_factory=lambda: ["all-season"])
    suitable_weather: list[str] = Field(default_factory=lambda: ["moderate"])
    style_tags: list[str] = Field(default_factory=lambda: ["casual"])
    description: str = "A versatile wardrobe garment."
    confidence: float = 0.85

    @field_validator("category", mode="before")
    @classmethod
    def normalize_category(cls, v):
        if not v:
            return "T-shirt"
        v_str = str(v).strip()
        for cat in CATEGORIES:
            if cat.lower() == v_str.lower():
                return cat
        return "T-shirt"

    @field_validator("slot", mode="before")
    @classmethod
    def normalize_slot(cls, v, info):
        if v and str(v).strip().lower() in SLOTS:
            return str(v).strip().lower()
        cat = info.data.get("category", "T-shirt")
        return CATEGORY_DEFAULT_SLOT.get(cat, "top")

    @field_validator("warmth", "breathability", "formality", mode="before")
    @classmethod
    def clamp_1_to_5(cls, v):
        try:
            num = int(round(float(v)))
        except (TypeError, ValueError):
            return 3
        return max(1, min(5, num))

    @field_validator("confidence", mode="before")
    @classmethod
    def clamp_confidence(cls, v):
        try:
            num = float(v)
        except (TypeError, ValueError):
            return 0.5
        return max(0.0, min(1.0, round(num, 3)))

    @field_validator("occasions", mode="before")
    @classmethod
    def filter_occasions(cls, v):
        if not isinstance(v, list):
            return ["Casual"]
        allowed = {o.lower(): o for o in OCCASIONS}
        cleaned = [allowed[str(item).strip().lower()] for item in v if str(item).strip().lower() in allowed]
        return cleaned or ["Casual"]

    @field_validator("suitable_weather", mode="before")
    @classmethod
    def filter_weather(cls, v):
        if not isinstance(v, list):
            return ["moderate"]
        cleaned = [str(item).strip().lower() for item in v if str(item).strip().lower() in WEATHER_TAGS]
        return cleaned or ["moderate"]

    @field_validator("sleeve", mode="before")
    @classmethod
    def clean_sleeve(cls, v):
        if v is None:
            return None
        s = str(v).strip().lower()
        return s if s in ("none", "short", "long") else None

    @field_validator("length", mode="before")
    @classmethod
    def clean_length(cls, v):
        if v is None:
            return None
        s = str(v).strip().lower()
        return s if s in ("short", "knee", "full") else None

    @field_validator("layer", mode="before")
    @classmethod
    def clean_layer(cls, v):
        if v and str(v).strip().lower() in ("base", "mid", "outer"):
            return str(v).strip().lower()
        return "base"


def normalize_ai_output(raw_data: dict, prompt_version: str) -> dict:
    """Validate and normalise raw AI JSON into a clean dict with prompt_version."""
    model = GarmentProfileSchema.model_validate(raw_data)
    # Ensure slot stays consistent with category if model returned a mismatched slot
    data = model.model_dump()
    if data["category"] in CATEGORY_DEFAULT_SLOT and data["slot"] not in SLOTS:
        data["slot"] = CATEGORY_DEFAULT_SLOT[data["category"]]
    data["prompt_version"] = prompt_version
    return data
