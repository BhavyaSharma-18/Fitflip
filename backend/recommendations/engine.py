"""Local rule-based outfit recommendation engine (Section 11, zero AI calls)."""
from datetime import date, timedelta
from itertools import product

from django.conf import settings
from django.utils import timezone

OCCASION_FORMALITY_TARGETS = {
    "Casual": (1.0, 2.5),
    "College": (1.5, 2.5),
    "Office": (3.5, 4.5),
    "Party": (3.0, 4.5),
    "Formal": (4.5, 5.0),
    "Sports": (1.0, 2.0),
}

WEATHER_TARGETS = {
    # (target_warmth, target_breathability)
    "hot": (1.2, 4.5),
    "warm": (2.0, 3.8),
    "moderate": (3.0, 3.0),
    "cold": (4.5, 2.0),
}


def classify_weather(
    weather: str | None = None,
    temp_c: float | None = None,
    rainy: bool = False,
) -> tuple[str, bool]:
    """Classify manual weather chips and optional Celsius temperature (FR-06.2)."""
    is_rainy = bool(rainy) or (weather or "").strip().lower() == "rainy"

    if temp_c is not None:
        if temp_c >= 32:
            return "hot", is_rainy
        if temp_c >= 24:
            return "warm", is_rainy
        if temp_c >= 15:
            return "moderate", is_rainy
        return "cold", is_rainy

    cleaned = (weather or "moderate").strip().lower()
    if cleaned in ("hot", "warm", "moderate", "cold"):
        return cleaned, is_rainy
    return "moderate", is_rainy


def _is_neutral_hsv(hsv: list[float]) -> bool:
    if not hsv or len(hsv) < 3:
        return True
    _, s, v = hsv[0], hsv[1], hsv[2]
    return s < 0.20 or v > 0.90 or v < 0.15


def _hue_diff(h1: float, h2: float) -> float:
    diff = abs(h1 - h2) % 360.0
    return min(diff, 360.0 - diff)


def score_color_harmony(items: list) -> tuple[float, str]:
    """Compute pairwise HSV colour harmony across outfit items."""
    if len(items) < 2:
        return 0.8, "Clean palette"

    pair_scores = []
    neutral_count = sum(
        1 for it in items if (it.ai_profile or {}).get("is_neutral") or _is_neutral_hsv(it.color_hsv)
    )
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            a, b = items[i], items[j]
            a_neutral = (a.ai_profile or {}).get("is_neutral") or _is_neutral_hsv(a.color_hsv)
            b_neutral = (b.ai_profile or {}).get("is_neutral") or _is_neutral_hsv(b.color_hsv)
            if a_neutral or b_neutral:
                pair_scores.append(0.90)
                continue
            h1 = (a.color_hsv or [0])[0]
            h2 = (b.color_hsv or [0])[0]
            diff = _hue_diff(h1, h2)
            if diff <= 10:
                pair_scores.append(0.85)  # monochrome
            elif diff <= 30:
                pair_scores.append(0.80)  # analogous
            elif 150 <= diff <= 210:
                pair_scores.append(0.75)  # complementary
            elif diff >= 60:
                pair_scores.append(0.30)  # clashing saturated pair
            else:
                pair_scores.append(0.50)

    avg = sum(pair_scores) / len(pair_scores) if pair_scores else 0.7
    if neutral_count >= len(items) - 1:
        label = "Neutral palette"
    elif avg >= 0.8:
        label = "Harmonious colour pairing"
    elif avg >= 0.7:
        label = "Balanced contrast"
    else:
        label = "Bold colour mix"
    return round(avg, 4), label


def _item_passes_hard_filters(item, occasion: str, band: str) -> bool:
    profile = item.ai_profile or {}
    cat = (item.category or "").lower()
    slot = (item.slot or "").lower()
    formality = float(profile.get("formality", 2))
    warmth = float(profile.get("warmth", 3))
    length = profile.get("length")
    item_occasions = [str(o).lower() for o in (item.occasions or [])]

    # Weather exclusions (Appendix B)
    if band == "hot":
        if cat in ("jacket", "sweater", "hoodie") or slot == "outer":
            return False

    if band == "cold":
        if slot == "bottom" and cat == "shorts":
            return False
        if slot == "bottom" and length == "short":
            return False

    # Occasion exclusions
    occ_lower = occasion.lower()
    if occ_lower == "sports":
        if "sports" not in item_occasions:
            return False
    elif occ_lower == "office":
        if formality < 3 and "office" not in item_occasions:
            return False
    elif occ_lower == "formal":
        if formality < 4 and "formal" not in item_occasions:
            return False

    return True


def _score_item_weather(item, band: str, is_rainy: bool) -> float:
    profile = item.ai_profile or {}
    warmth = float(profile.get("warmth", 3))
    breathability = float(profile.get("breathability", 3))
    waterproof = bool(profile.get("waterproof", False))
    target_w, target_b = WEATHER_TARGETS.get(band, (3.0, 3.0))

    w_score = max(0.0, 1.0 - abs(warmth - target_w) / 4.0)
    b_score = max(0.0, 1.0 - abs(breathability - target_b) / 4.0)
    score = 0.55 * w_score + 0.45 * b_score
    if is_rainy:
        if waterproof:
            score = min(1.0, score + 0.25)
        elif (item.slot or "") == "footwear" and "sandal" in (item.name or "").lower():
            score = max(0.0, score - 0.3)
    return round(score, 4)


def _score_item_occasion(item, occasion: str) -> float:
    profile = item.ai_profile or {}
    formality = float(profile.get("formality", 2))
    low, high = OCCASION_FORMALITY_TARGETS.get(occasion, (1.5, 3.0))
    if low <= formality <= high:
        form_score = 1.0
    else:
        dist = min(abs(formality - low), abs(formality - high))
        form_score = max(0.0, 1.0 - dist / 4.0)

    item_occasions = [str(o).lower() for o in (item.occasions or [])]
    tag_match = 1.0 if occasion.lower() in item_occasions else 0.4
    return round(0.6 * form_score + 0.4 * tag_match, 4)


def _score_item_preference(
    item,
    user_styles: set[str],
    fav_colors: set[str],
    liked_ids: set[int],
    disliked_ids: set[int],
) -> float:
    profile = item.ai_profile or {}
    item_styles = {str(s).lower() for s in profile.get("style_tags", [])}
    style_overlap = 1.0 if (user_styles and item_styles & user_styles) else 0.5
    color_match = 1.0 if (fav_colors and (item.color or "").lower() in fav_colors) else 0.5
    base = 0.5 * style_overlap + 0.5 * color_match
    if item.clothing_id in liked_ids:
        base = min(1.0, base + 0.2)
    if item.clothing_id in disliked_ids:
        base = max(0.0, base - 0.25)
    return round(base, 4)


def _score_item_freshness(
    item,
    last_worn_map: dict[int, date],
    today: date,
) -> tuple[float, int | None]:
    last_date = last_worn_map.get(item.clothing_id)
    if last_date is None:
        days_since = None
        recency = 1.0
    else:
        days_since = max(0, (today - last_date).days)
        if days_since < 7:
            # 7-day repeat-wear penalty (FR-08.4)
            recency = 0.1 * (days_since / 7.0)
        else:
            recency = min(1.0, 0.5 + (days_since - 7) / 40.0)

    wear_penalty = min(0.5, (item.wear_count or 0) * 0.04)
    return round(max(0.0, recency - wear_penalty), 4), days_since


def _item_pre_score(item, occasion: str, band: str, is_rainy: bool, last_worn_map, today) -> float:
    w = _score_item_weather(item, band, is_rainy)
    o = _score_item_occasion(item, occasion)
    f, _ = _score_item_freshness(item, last_worn_map, today)
    return 0.4 * w + 0.4 * o + 0.2 * f


def generate_recommendations(
    *,
    items: list,
    occasion: str = "Casual",
    weather: str | None = "moderate",
    temp_c: float | None = None,
    rainy: bool = False,
    user_styles: set[str] | None = None,
    fav_colors: set[str] | None = None,
    liked_ids: set[int] | None = None,
    disliked_ids: set[int] | None = None,
    last_worn_map: dict[int, date] | None = None,
    exclude_signatures: set[str] | None = None,
    limit: int = 5,
) -> dict:
    """Generate 3-5 ranked outfits from stored item profiles only."""
    band, is_rainy = classify_weather(weather=weather, temp_c=temp_c, rainy=rainy)
    user_styles = {s.lower() for s in (user_styles or set())}
    fav_colors = {c.lower() for c in (fav_colors or set())}
    liked_ids = liked_ids or set()
    disliked_ids = disliked_ids or set()
    last_worn_map = last_worn_map or {}
    exclude_signatures = exclude_signatures or set()
    today = timezone.localdate()

    filtered = [it for it in items if _item_passes_hard_filters(it, occasion, band)]

    slots = {"top": [], "bottom": [], "one_piece": [], "outer": [], "footwear": []}
    for it in filtered:
        s = (it.slot or "top").lower()
        if s in slots:
            slots[s].append(it)

    # Check missing categories cleanly
    has_two_piece = bool(slots["top"] and slots["bottom"] and slots["footwear"])
    has_one_piece = bool(slots["one_piece"] and slots["footwear"])

    if not has_two_piece and not has_one_piece:
        missing = []
        if not slots["top"] and not slots["one_piece"]:
            missing.append("top (or dress)")
        if not slots["bottom"] and not slots["one_piece"]:
            missing.append("bottom")
        if not slots["footwear"]:
            missing.append("footwear")
        if band == "cold" and not slots["bottom"] and any((it.slot or "") == "bottom" for it in items):
            missing = ["full-length bottom for cold weather"] + [m for m in missing if m != "bottom"]
        msg = (
            f"Not enough suitable items for {occasion} ({band}) — missing: {', '.join(missing)}."
        )
        return {
            "weather_band": band,
            "rainy": is_rainy,
            "occasion": occasion,
            "missing_categories": missing,
            "message": msg,
            "outfits": [],
        }

    # Pre-select top 8 items per slot to avoid combinatorial blow-up on 100+ item wardrobes
    for s in slots:
        slots[s].sort(
            key=lambda it: (
                -_item_pre_score(it, occasion, band, is_rainy, last_worn_map, today),
                it.clothing_id,
            )
        )
        slots[s] = slots[s][:8]

    candidates = []
    if has_two_piece:
        # Without outer layer
        for t, b, f in product(slots["top"], slots["bottom"], slots["footwear"]):
            candidates.append([t, b, f])
        # With outer layer when cold/rainy or moderate
        if slots["outer"] and band in ("cold", "moderate") or (is_rainy and slots["outer"]):
            for t, b, o, f in product(
                slots["top"][:4], slots["bottom"][:4], slots["outer"][:4], slots["footwear"][:4]
            ):
                candidates.append([t, b, o, f])

    if has_one_piece:
        for d, f in product(slots["one_piece"], slots["footwear"]):
            candidates.append([d, f])
        if slots["outer"] and (band == "cold" or is_rainy):
            for d, o, f in product(slots["one_piece"][:4], slots["outer"][:4], slots["footwear"][:4]):
                candidates.append([d, o, f])

    weights = getattr(
        settings,
        "RECOMMENDATION_WEIGHTS",
        {
            "color_harmony": 0.30,
            "weather_fit": 0.25,
            "occasion_fit": 0.20,
            "preference_match": 0.15,
            "freshness": 0.10,
        },
    )

    scored = []
    seen_sigs = set()
    for combo in candidates:
        sig = "-".join(str(x) for x in sorted(it.clothing_id for it in combo))
        if sig in seen_sigs or sig in exclude_signatures:
            continue
        seen_sigs.add(sig)

        # Cold weather requires a warm layer (warmth >= 3 on top/outer)
        if band == "cold":
            max_warmth = max((it.ai_profile or {}).get("warmth", 3) for it in combo)
            if max_warmth < 3:
                continue

        c_score, color_label = score_color_harmony(combo)
        w_score = sum(_score_item_weather(it, band, is_rainy) for it in combo) / len(combo)
        o_score = sum(_score_item_occasion(it, occasion) for it in combo) / len(combo)
        p_score = sum(
            _score_item_preference(it, user_styles, fav_colors, liked_ids, disliked_ids)
            for it in combo
        ) / len(combo)

        fresh_vals = [_score_item_freshness(it, last_worn_map, today) for it in combo]
        f_score = sum(fv[0] for fv in fresh_vals) / len(fresh_vals)

        total = (
            weights["color_harmony"] * c_score
            + weights["weather_fit"] * w_score
            + weights["occasion_fit"] * o_score
            + weights["preference_match"] * p_score
            + weights["freshness"] * f_score
        )

        # Build templated explanation
        temp_phrase = f"{int(round(temp_c))}°C" if temp_c is not None else f"{band} weather"
        if is_rainy:
            temp_phrase += " & rain"
        fresh_item = None
        fresh_days = None
        for it, (_, days) in zip(combo, fresh_vals):
            if days is not None and days >= 7 and (fresh_days is None or days > fresh_days):
                fresh_item = it
                fresh_days = days

        parts = [color_label, f"suits {temp_phrase}", f"fits {occasion.lower()} formality"]
        if fresh_item and fresh_days:
            parts.append(f"you have not worn {fresh_item.name} in {fresh_days} days")
        explanation = ", ".join(parts) + "."

        primary_top = next(
            (it.clothing_id for it in combo if (it.slot or "") in ("top", "one_piece")),
            combo[0].clothing_id,
        )
        scored.append(
            {
                "signature": sig,
                "score": round(total, 4),
                "primary_top_id": primary_top,
                "items": combo,
                "explanation": explanation,
                "breakdown": {
                    "color_harmony": round(c_score, 3),
                    "weather_fit": round(w_score, 3),
                    "occasion_fit": round(o_score, 3),
                    "preference_match": round(p_score, 3),
                    "freshness": round(f_score, 3),
                },
            }
        )

    # Deterministic sort: highest score, then signature tie-breaker
    scored.sort(key=lambda entry: (-entry["score"], entry["signature"]))

    # Diversity cap: same top at most twice
    selected = []
    top_counts: dict[int, int] = {}
    for entry in scored:
        tid = entry["primary_top_id"]
        if top_counts.get(tid, 0) >= 2:
            continue
        top_counts[tid] = top_counts.get(tid, 0) + 1
        selected.append(entry)
        if len(selected) >= limit:
            break

    return {
        "weather_band": band,
        "rainy": is_rainy,
        "occasion": occasion,
        "missing_categories": [],
        "message": "" if selected else "No matching outfits found after filters.",
        "outfits": selected,
    }
