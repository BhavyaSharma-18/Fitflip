"""Milestone 4, 5, and 6 tests: Recommendations (TC-08..12), History (TC-13..14), Isolation (TC-16), Scale (TC-17)."""
from datetime import timedelta
import time
from unittest.mock import patch

from django.utils import timezone
import pytest
from rest_framework.test import APIClient

from accounts.models import User
from history.models import OutfitHistory
from recommendations.engine import classify_weather, generate_recommendations
from wardrobe.image_utils import hex_to_hsv
from wardrobe.models import Clothing


def _add_item(user, **kwargs) -> Clothing:
    defaults = {
        "user": user,
        "image_path": "users/1/sample.jpg",
        "name": "Item",
        "category": "T-shirt",
        "slot": "top",
        "color": "White",
        "color_hex": "#FFFFFF",
        "color_hsv": hex_to_hsv("#FFFFFF"),
        "occasions": ["Casual"],
        "season": ["all-season"],
        "ai_profile": {
            "warmth": 2,
            "breathability": 4,
            "waterproof": False,
            "formality": 2,
            "is_neutral": True,
            "length": "full",
            "style_tags": ["minimal"],
        },
    }
    defaults.update(kwargs)
    return Clothing.objects.create(**defaults)


@pytest.fixture
def rec_client():
    client = APIClient()
    resp = client.post(
        "/api/auth/register",
        {"name": "Jordan", "email": "jordan@example.com", "password": "Password1"},
        format="json",
    )
    assert resp.status_code == 201
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {resp.json()['access']}")
    user = User.objects.get(email="jordan@example.com")
    return client, user


@pytest.mark.django_db
class TestRecommendationsTC08to12:
    """TC-08, TC-09, TC-11, TC-12: local scoring engine, weather, occasions, zero AI."""

    def test_missing_category_names_exact_slot(self, rec_client):
        client, user = rec_client
        _add_item(user, name="White Tee", category="T-shirt", slot="top")
        # Missing bottom and footwear
        resp = client.get("/api/outfits/recommend?occasion=Casual&weather=warm")
        assert resp.status_code == 200
        data = resp.json()
        assert data["outfits"] == []
        assert "bottom" in data["missing_categories"]
        assert "footwear" in data["missing_categories"]
        assert "missing" in data["message"].lower()

    def test_hot_excludes_jackets_and_rain_prefers_waterproof(self, rec_client):
        client, user = rec_client
        _add_item(user, name="Linen Shirt", category="shirt", slot="top", ai_profile={"warmth": 1, "breathability": 5, "formality": 2, "is_neutral": True})
        _add_item(user, name="Chinos", category="trousers", slot="bottom", ai_profile={"warmth": 2, "breathability": 4, "formality": 3, "length": "full", "is_neutral": True})
        _add_item(user, name="Leather Jacket", category="jacket", slot="outer", ai_profile={"warmth": 5, "breathability": 1, "waterproof": False, "formality": 3, "is_neutral": True})
        _add_item(user, name="Rain Shell", category="jacket", slot="outer", ai_profile={"warmth": 3, "breathability": 3, "waterproof": True, "formality": 2, "is_neutral": True})
        _add_item(user, name="Sneakers", category="shoes", slot="footwear", ai_profile={"warmth": 2, "breathability": 3, "waterproof": False, "formality": 2, "is_neutral": True})
        _add_item(user, name="Waterproof Boots", category="shoes", slot="footwear", ai_profile={"warmth": 3, "breathability": 2, "waterproof": True, "formality": 2, "is_neutral": True})

        with patch("ai.service.describe_garment_for_user") as mock_ai:
            hot_resp = client.get("/api/outfits/recommend?occasion=Casual&temp_c=34")
            assert hot_resp.status_code == 200
            hot_data = hot_resp.json()
            assert hot_data["weather_band"] == "hot"
            assert len(hot_data["outfits"]) >= 1
            for outfit in hot_data["outfits"]:
                cats = [it["category"] for it in outfit["items"]]
                assert "jacket" not in cats

            rain_resp = client.get("/api/outfits/recommend?occasion=Casual&weather=moderate&rainy=true")
            assert rain_resp.status_code == 200
            top_rain = rain_resp.json()["outfits"][0]
            top_names = [it["name"] for it in top_rain["items"]]
            assert "Waterproof Boots" in top_names
            mock_ai.assert_not_called()

    def test_office_excludes_low_formality_and_regenerate_excludes_shown(self, rec_client):
        client, user = rec_client
        _add_item(user, name="Gym Tee", category="T-shirt", slot="top", occasions=["Sports", "Casual"], ai_profile={"warmth": 1, "breathability": 5, "formality": 1, "is_neutral": True})
        _add_item(user, name="Oxford Shirt", category="shirt", slot="top", occasions=["Office", "Formal"], ai_profile={"warmth": 2, "breathability": 4, "formality": 4, "is_neutral": True})
        _add_item(user, name="Polo Shirt", category="shirt", slot="top", occasions=["Office", "Casual"], ai_profile={"warmth": 2, "breathability": 4, "formality": 3, "is_neutral": True})
        _add_item(user, name="Dress Trousers", category="trousers", slot="bottom", occasions=["Office", "Formal"], ai_profile={"warmth": 2, "breathability": 3, "formality": 4, "length": "full", "is_neutral": True})
        _add_item(user, name="Loafers", category="shoes", slot="footwear", occasions=["Office", "Formal"], ai_profile={"warmth": 2, "breathability": 3, "formality": 4, "is_neutral": True})

        r1 = client.get("/api/outfits/recommend?occasion=Office&weather=moderate")
        assert r1.status_code == 200
        outfits = r1.json()["outfits"]
        assert len(outfits) == 2
        for o in outfits:
            assert "Gym Tee" not in [it["name"] for it in o["items"]]

        first_sig = outfits[0]["signature"]
        r2 = client.get(f"/api/outfits/recommend?occasion=Office&weather=moderate&exclude={first_sig}")
        assert r2.status_code == 200
        sigs2 = [o["signature"] for o in r2.json()["outfits"]]
        assert first_sig not in sigs2

    def test_weather_thresholds(self):
        assert classify_weather(temp_c=32)[0] == "hot"
        assert classify_weather(temp_c=28)[0] == "warm"
        assert classify_weather(temp_c=18)[0] == "moderate"
        assert classify_weather(temp_c=10)[0] == "cold"


@pytest.mark.django_db
class TestHistoryAndInsightsTC13to14:
    """TC-13, TC-14: wear counts, delete recomputation, 7-day penalty, insights."""

    def test_mark_worn_recomputes_counts_and_7_day_penalty(self, rec_client):
        client, user = rec_client
        top1 = _add_item(user, name="Shirt A", category="shirt", slot="top")
        top2 = _add_item(user, name="Shirt B", category="shirt", slot="top")
        bot = _add_item(user, name="Jeans", category="jeans", slot="bottom")
        shoe = _add_item(user, name="Shoes", category="shoes", slot="footwear")

        # Save outfit with Shirt A
        save_resp = client.post(
            "/api/outfits",
            {"clothing_ids": [top1.clothing_id, bot.clothing_id, shoe.clothing_id], "occasion": "Casual"},
            format="json",
        )
        assert save_resp.status_code == 201
        outfit_id = save_resp.json()["outfit_id"]

        # Feedback like
        fb = client.post(f"/api/outfits/{outfit_id}/feedback", {"value": "like"}, format="json")
        assert fb.status_code == 200

        # Mark worn today
        hist_resp = client.post(
            "/api/history",
            {"outfit_id": outfit_id, "weather_note": "24C", "occasion": "Casual"},
            format="json",
        )
        assert hist_resp.status_code == 201
        history_id = hist_resp.json()["history_id"]

        top1.refresh_from_db()
        assert top1.wear_count == 1

        # Insights check: 3 of 4 items worn in 90 days = 75.0%
        ins = client.get("/api/history/insights").json()
        assert ins["total_items"] == 4
        assert ins["utilisation_pct"] == 75.0
        assert any(it["clothing_id"] == top2.clothing_id for it in ins["unworn_60_days"])

        # 7-day penalty: Shirt B should have higher freshness than Shirt A
        recs = generate_recommendations(
            items=[top1, top2, bot, shoe],
            occasion="Casual",
            weather="moderate",
            last_worn_map={top1.clothing_id: timezone.localdate()},
        )
        fresh_a = next(o["breakdown"]["freshness"] for o in recs["outfits"] if any(i.clothing_id == top1.clothing_id for i in o["items"]))
        fresh_b = next(o["breakdown"]["freshness"] for o in recs["outfits"] if any(i.clothing_id == top2.clothing_id for i in o["items"]))
        assert fresh_b > fresh_a

        # Delete history entry -> wear_count recomputed back to 0
        del_resp = client.delete(f"/api/history/{history_id}")
        assert del_resp.status_code == 204
        top1.refresh_from_db()
        assert top1.wear_count == 0


@pytest.mark.django_db
class TestIsolationAndScaleTC16to17:
    """TC-16 (404 on other user's data) & TC-17 (<=3s on 100-item wardrobe)."""

    def test_cross_user_access_returns_404(self, rec_client):
        client_a, user_a = rec_client
        item_a = _add_item(user_a, name="Private Shirt", category="shirt", slot="top")

        client_b = APIClient()
        reg_b = client_b.post(
            "/api/auth/register",
            {"name": "Other", "email": "other@example.com", "password": "Password1"},
            format="json",
        )
        client_b.credentials(HTTP_AUTHORIZATION=f"Bearer {reg_b.json()['access']}")

        assert client_b.get(f"/api/clothes/{item_a.clothing_id}").status_code == 404
        assert client_b.put(f"/api/clothes/{item_a.clothing_id}", {"name": "Hack"}, format="json").status_code == 404
        assert client_b.delete(f"/api/clothes/{item_a.clothing_id}").status_code == 404

    def test_100_item_wardrobe_recommends_under_3_seconds(self, rec_client):
        client, user = rec_client
        bulk = []
        for i in range(40):
            bulk.append(Clothing(user=user, image_path="u/t.jpg", name=f"Top {i}", category="shirt", slot="top", color="White", color_hex="#FFFFFF", color_hsv=[0.0, 0.0, 1.0], occasions=["Casual", "Office"], ai_profile={"warmth": 2, "breathability": 4, "formality": 3, "is_neutral": True}))
        for i in range(30):
            bulk.append(Clothing(user=user, image_path="u/b.jpg", name=f"Bottom {i}", category="trousers", slot="bottom", color="Navy", color_hex="#223355", color_hsv=[220.0, 0.6, 0.3], occasions=["Casual", "Office"], ai_profile={"warmth": 2, "breathability": 3, "formality": 3, "length": "full", "is_neutral": True}))
        for i in range(15):
            bulk.append(Clothing(user=user, image_path="u/o.jpg", name=f"Outer {i}", category="jacket", slot="outer", color="Black", color_hex="#111111", color_hsv=[0.0, 0.0, 0.1], occasions=["Casual"], ai_profile={"warmth": 4, "breathability": 2, "formality": 3, "is_neutral": True}))
        for i in range(15):
            bulk.append(Clothing(user=user, image_path="u/s.jpg", name=f"Shoe {i}", category="shoes", slot="footwear", color="Brown", color_hex="#664422", color_hsv=[30.0, 0.6, 0.4], occasions=["Casual", "Office"], ai_profile={"warmth": 2, "breathability": 3, "formality": 3, "is_neutral": True}))
        Clothing.objects.bulk_create(bulk)

        t0 = time.monotonic()
        resp = client.get("/api/outfits/recommend?occasion=Casual&weather=moderate")
        elapsed = time.monotonic() - t0

        assert resp.status_code == 200
        assert len(resp.json()["outfits"]) >= 3
        assert elapsed < 3.0
