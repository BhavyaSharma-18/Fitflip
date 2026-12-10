"""Versioned prompt for single-garment vision AI analysis."""

PROMPT_VERSION = "v1.0"

GARMENT_ANALYSIS_PROMPT = """
Describe only the single garment in the photo.
Answer ONLY with a valid JSON object matching this exact schema (no markdown fences, no extra text).
Use null for anything not visible. Never guess brands, logos, or people.

Allowed values:
- category: one of ["T-shirt", "shirt", "kurta", "sweater", "hoodie", "jacket", "jeans", "trousers", "shorts", "skirt", "dress", "ethnic wear", "shoes", "accessories"]
- slot: one of ["top", "bottom", "one_piece", "outer", "footwear", "accessory"]
- sleeve: "none" | "short" | "long" | null
- length: "short" | "knee" | "full" | null
- layer: "base" | "mid" | "outer"
- warmth: integer 1 (very light) to 5 (heavy winter)
- breathability: integer 1 (low) to 5 (very breathable)
- formality: integer 1 (very casual/athletic) to 5 (black-tie/formal)
- occasions: subset of ["Casual", "College", "Office", "Party", "Formal", "Sports"]
- suitable_weather: subset of ["hot", "warm", "moderate", "cold", "rainy"]
- description: two plain, inclusive sentences describing the garment for alt text.
- confidence: float 0.0 to 1.0 representing your certainty in the category and primary color.

Schema:
{
  "name": "short descriptive garment name",
  "category": "...",
  "slot": "...",
  "primary_color": {"name": "Color Name", "hex": "#RRGGBB"},
  "secondary_colors": [{"name": "Color Name", "hex": "#RRGGBB"}],
  "is_neutral": true,
  "pattern": "solid | striped | checked | floral | graphic | null",
  "material_guess": "cotton | denim | linen | wool | polyester | leather | null",
  "sleeve": "short | long | none | null",
  "length": "short | knee | full | null",
  "fit": "slim | regular | relaxed | oversized | null",
  "warmth": 3,
  "breathability": 3,
  "waterproof": false,
  "layer": "base",
  "formality": 2,
  "occasions": ["Casual"],
  "seasons": ["summer", "spring"],
  "suitable_weather": ["warm", "moderate"],
  "style_tags": ["minimal", "casual"],
  "description": "Two plain sentences describing the garment.",
  "confidence": 0.9
}
""".strip()
