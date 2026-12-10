"""Deterministic FakeProvider for tests and offline demos without an API key."""
import hashlib
from .base import BaseAIProvider

_SAMPLES = [
    {
        "name": "Classic White Crew Tee",
        "category": "T-shirt",
        "slot": "top",
        "primary_color": {"name": "White", "hex": "#F8F8F5"},
        "secondary_colors": [],
        "is_neutral": True,
        "pattern": "solid",
        "material_guess": "cotton",
        "sleeve": "short",
        "length": None,
        "fit": "regular",
        "warmth": 1,
        "breathability": 5,
        "waterproof": False,
        "layer": "base",
        "formality": 1,
        "occasions": ["Casual", "College"],
        "seasons": ["summer", "spring"],
        "suitable_weather": ["hot", "warm", "moderate"],
        "style_tags": ["minimal", "casual"],
        "description": "A clean white short-sleeve cotton T-shirt with a crew neckline. Easy to pair across casual and warm-weather outfits.",
        "confidence": 0.94,
    },
    {
        "name": "Indigo Straight Jeans",
        "category": "jeans",
        "slot": "bottom",
        "primary_color": {"name": "Navy", "hex": "#2B3A55"},
        "secondary_colors": [],
        "is_neutral": True,
        "pattern": "solid",
        "material_guess": "denim",
        "sleeve": None,
        "length": "full",
        "fit": "regular",
        "warmth": 3,
        "breathability": 3,
        "waterproof": False,
        "layer": "base",
        "formality": 2,
        "occasions": ["Casual", "College"],
        "seasons": ["all-season"],
        "suitable_weather": ["warm", "moderate", "cold"],
        "style_tags": ["casual", "streetwear"],
        "description": "Full-length dark indigo denim jeans in a straight cut. Durable everyday bottom suited for mild to cool days.",
        "confidence": 0.92,
    },
    {
        "name": "Olive Waterproof Shell Jacket",
        "category": "jacket",
        "slot": "outer",
        "primary_color": {"name": "Olive", "hex": "#556B2F"},
        "secondary_colors": [],
        "is_neutral": True,
        "pattern": "solid",
        "material_guess": "nylon",
        "sleeve": "long",
        "length": "short",
        "fit": "regular",
        "warmth": 4,
        "breathability": 2,
        "waterproof": True,
        "layer": "outer",
        "formality": 2,
        "occasions": ["Casual", "College"],
        "seasons": ["monsoon", "winter", "autumn"],
        "suitable_weather": ["cold", "rainy", "moderate"],
        "style_tags": ["minimal", "sporty"],
        "description": "A long-sleeve olive outer jacket with water-resistant finish. Designed for rainy commutes and cool layering.",
        "confidence": 0.90,
    },
    {
        "name": "Tan Leather Loafers",
        "category": "shoes",
        "slot": "footwear",
        "primary_color": {"name": "Tan", "hex": "#B88655"},
        "secondary_colors": [],
        "is_neutral": True,
        "pattern": "solid",
        "material_guess": "leather",
        "sleeve": None,
        "length": None,
        "fit": None,
        "warmth": 2,
        "breathability": 3,
        "waterproof": True,
        "layer": "base",
        "formality": 4,
        "occasions": ["Office", "Party", "Formal", "Casual"],
        "seasons": ["all-season"],
        "suitable_weather": ["warm", "moderate", "cold", "rainy"],
        "style_tags": ["minimal", "formal"],
        "description": "Closed-toe tan leather loafers with a low stacked sole. Works smoothly for office, smart-casual, and formal looks.",
        "confidence": 0.91,
    },
]


class FakeProvider(BaseAIProvider):
    name = "fake"
    default_model = "fake-v1"

    def describe_garment(self, image_bytes: bytes, mime: str) -> dict:
        digest = hashlib.sha256(image_bytes).digest()
        idx = digest[0] % len(_SAMPLES)
        return dict(_SAMPLES[idx])

    def test_connection(self) -> tuple[bool, str]:
        return True, "Demo provider connected."
