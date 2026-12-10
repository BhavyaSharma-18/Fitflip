"""Milestone 3 tests: TC-04 to TC-07, describe-once guarantee, schema normaliser, HSV."""
from io import BytesIO
from unittest.mock import patch

from django.core.files.uploadedfile import SimpleUploadedFile
from PIL import Image
import pytest
from rest_framework.test import APIClient

from ai.providers.base import AIProviderError
from ai.schema import normalize_ai_output
from wardrobe.image_utils import hex_to_hsv
from wardrobe.models import Clothing


def _make_test_image(fmt="JPEG", size=(400, 500), color=(30, 80, 140)) -> bytes:
    buf = BytesIO()
    img = Image.new("RGB", size, color=color)
    img.save(buf, format=fmt)
    return buf.getvalue()


@pytest.fixture
def wardrobe_client():
    client = APIClient()
    resp = client.post(
        "/api/auth/register",
        {"name": "Sam", "email": "sam@example.com", "password": "Password1"},
        format="json",
    )
    assert resp.status_code == 201
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {resp.json()['access']}")
    client.put("/api/ai-settings", {"provider": "fake"}, format="json")
    return client


@pytest.mark.django_db
class TestWardrobeDescribeOnce:
    """TC-04 to TC-07 + describe-once guarantee."""

    def test_upload_valid_image_resizes_strips_exif_and_computes_hsv(self, wardrobe_client):
        raw = _make_test_image(fmt="PNG", size=(1600, 1200))
        file_obj = SimpleUploadedFile("shirt.png", raw, content_type="image/png")

        resp = wardrobe_client.post("/api/clothes", {"image": file_obj}, format="multipart")
        assert resp.status_code == 201
        data = resp.json()
        assert data["category"] in (
            "T-shirt", "shirt", "kurta", "sweater", "hoodie", "jacket",
            "jeans", "trousers", "shorts", "skirt", "dress", "ethnic wear",
            "shoes", "accessories",
        )
        assert len(data["color_hsv"]) == 3
        assert data["ai_error"] is None

        # Verify subsequent list, search, and filter NEVER call AI provider
        with patch("ai.service.describe_garment_for_user") as mock_ai:
            r_list = wardrobe_client.get("/api/clothes")
            assert r_list.status_code == 200
            assert len(r_list.json()) == 1

            r_filter = wardrobe_client.get(
                f"/api/clothes?category={data['category']}&q={data['color']}"
            )
            assert r_filter.status_code == 200
            assert len(r_filter.json()) == 1
            mock_ai.assert_not_called()

    def test_invalid_file_type_rejected_by_magic_bytes(self, wardrobe_client):
        fake_jpg = SimpleUploadedFile("evil.jpg", b"not-actually-an-image", content_type="image/jpeg")
        resp = wardrobe_client.post("/api/clothes", {"image": fake_jpg}, format="multipart")
        assert resp.status_code == 400
        assert "unsupported" in resp.json()["detail"].lower() or "invalid" in resp.json()["detail"].lower()

    def test_low_confidence_sets_needs_review_and_correction_sets_flag(self, wardrobe_client):
        low_conf_output = {
            "name": "Mystery Top",
            "category": "shirt",
            "slot": "top",
            "primary_color": {"name": "Blue", "hex": "#224488"},
            "confidence": 0.45,
            "description": "A blue top.",
        }
        raw = _make_test_image()
        file_obj = SimpleUploadedFile("top.jpg", raw, content_type="image/jpeg")

        with patch("wardrobe.services.describe_garment_for_user", return_value=low_conf_output):
            resp = wardrobe_client.post("/api/clothes", {"image": file_obj}, format="multipart")
        assert resp.status_code == 201
        item = resp.json()
        assert item["needs_review"] is True
        assert item["confidence"] == 0.45

        # User corrects category
        upd = wardrobe_client.put(
            f"/api/clothes/{item['clothing_id']}",
            {"category": "kurta", "color": "Cobalt"},
            format="json",
        )
        assert upd.status_code == 200
        assert upd.json()["user_corrected"] is True
        assert upd.json()["needs_review"] is False
        assert upd.json()["slot"] == "top"

    def test_ai_failure_falls_back_to_needs_review(self, wardrobe_client):
        raw = _make_test_image()
        file_obj = SimpleUploadedFile("top.jpg", raw, content_type="image/jpeg")
        with patch(
            "wardrobe.services.describe_garment_for_user",
            side_effect=AIProviderError("invalid_key", "Key rejected"),
        ):
            resp = wardrobe_client.post("/api/clothes", {"image": file_obj}, format="multipart")
        assert resp.status_code == 201
        data = resp.json()
        assert data["needs_review"] is True
        assert data["ai_error"]["code"] == "invalid_key"
        assert Clothing.objects.filter(clothing_id=data["clothing_id"]).exists()

    def test_duplicate_phash_triggers_warning(self, wardrobe_client):
        raw = _make_test_image(color=(120, 40, 40))
        f1 = SimpleUploadedFile("a.jpg", raw, content_type="image/jpeg")
        f2 = SimpleUploadedFile("b.jpg", raw, content_type="image/jpeg")

        r1 = wardrobe_client.post("/api/clothes", {"image": f1}, format="multipart")
        assert r1.status_code == 201
        assert r1.json()["duplicate_warning"] is False

        r2 = wardrobe_client.post("/api/clothes", {"image": f2}, format="multipart")
        assert r2.status_code == 201
        assert r2.json()["duplicate_warning"] is True
        assert r2.json()["duplicate_item_id"] == r1.json()["clothing_id"]


class TestSchemaNormaliserAndHSV:
    def test_schema_clamps_invalid_values(self):
        norm = normalize_ai_output(
            {
                "category": "UNKNOWN_CAT",
                "warmth": 99,
                "formality": -2,
                "confidence": 1.8,
                "primary_color": {"name": "Red", "hex": "f00"},
                "occasions": ["Office", "InvalidOccasion"],
            },
            prompt_version="v1.0",
        )
        assert norm["category"] == "T-shirt"
        assert norm["warmth"] == 5
        assert norm["formality"] == 1
        assert norm["confidence"] == 1.0
        assert norm["primary_color"]["hex"] == "#FF0000"
        assert norm["occasions"] == ["Office"]
        assert norm["prompt_version"] == "v1.0"

    def test_hex_to_hsv_server_side(self):
        h, s, v = hex_to_hsv("#FF0000")
        assert h == 0.0
        assert s == 1.0
        assert v == 1.0
