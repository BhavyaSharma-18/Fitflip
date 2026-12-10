"""Image validation, EXIF stripping, resizing, perceptual hashing, and HSV utils."""
import colorsys
from io import BytesIO
from pathlib import Path
import uuid

from django.conf import settings
import imagehash
from PIL import Image, ImageOps, UnidentifiedImageError

MAX_UPLOAD_BYTES = 5 * 1024 * 1024  # 5 MB
ALLOWED_IMAGE_FORMATS = {"JPEG", "PNG", "WEBP"}
MAX_DIMENSION_PX = 1024
JPEG_QUALITY = 80


class ImageValidationError(ValueError):
    """Raised when an uploaded image fails size or magic-byte checks."""


def hex_to_hsv(hex_color: str) -> list[float]:
    """Compute [hue_deg (0-360), sat (0-1), val (0-1)] server-side from hex."""
    cleaned = (hex_color or "#808080").strip().lstrip("#")
    if len(cleaned) == 3:
        cleaned = "".join(c * 2 for c in cleaned)
    if len(cleaned) != 6:
        return [0.0, 0.0, 0.5]
    try:
        r = int(cleaned[0:2], 16) / 255.0
        g = int(cleaned[2:4], 16) / 255.0
        b = int(cleaned[4:6], 16) / 255.0
    except ValueError:
        return [0.0, 0.0, 0.5]
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    return [round(h * 360.0, 2), round(s, 4), round(v, 4)]


def process_uploaded_image(uploaded_file) -> tuple[bytes, str]:
    """
    Validate magic bytes & size (<=5MB), strip EXIF, resize to max 1024px JPEG q80,
    and return (processed_jpeg_bytes, phash_hex).
    """
    raw_bytes = uploaded_file.read()
    if not raw_bytes:
        raise ImageValidationError("Uploaded file is empty.")
    if len(raw_bytes) > MAX_UPLOAD_BYTES:
        raise ImageValidationError("Image exceeds the 5 MB size limit.")

    try:
        with Image.open(BytesIO(raw_bytes)) as img:
            img.verify()
        with Image.open(BytesIO(raw_bytes)) as img:
            if img.format not in ALLOWED_IMAGE_FORMATS:
                raise ImageValidationError(
                    "Unsupported image format. Please upload JPG, PNG, or WEBP."
                )
            # Apply EXIF orientation, then convert to RGB to strip all EXIF metadata
            img = ImageOps.exif_transpose(img)
            if img.mode != "RGB":
                img = img.convert("RGB")
            img.thumbnail((MAX_DIMENSION_PX, MAX_DIMENSION_PX), Image.Resampling.LANCZOS)

            phash_hex = str(imagehash.phash(img))
            out_buf = BytesIO()
            img.save(out_buf, format="JPEG", quality=JPEG_QUALITY, optimize=True)
            return out_buf.getvalue(), phash_hex
    except ImageValidationError:
        raise
    except (UnidentifiedImageError, OSError, ValueError) as exc:
        raise ImageValidationError(
            "Invalid image file. Please upload a valid JPG, PNG, or WEBP photo."
        ) from exc


def save_user_image(user_id: int, jpeg_bytes: bytes) -> str:
    """Save processed JPEG bytes under media/users/<user_id>/ and return relative path."""
    rel_dir = Path("users") / str(user_id)
    abs_dir = Path(settings.MEDIA_ROOT) / rel_dir
    abs_dir.mkdir(parents=True, exist_ok=True)
    filename = f"{uuid.uuid4().hex}.jpg"
    abs_path = abs_dir / filename
    abs_path.write_bytes(jpeg_bytes)
    return (rel_dir / filename).as_posix()


def delete_user_image(image_path: str) -> None:
    """Delete a stored user image file if it exists."""
    if not image_path:
        return
    abs_path = Path(settings.MEDIA_ROOT) / image_path
    if abs_path.exists() and abs_path.is_file():
        abs_path.unlink(missing_ok=True)


def phash_distance(hash_a: str, hash_b: str) -> int | None:
    """Compute Hamming distance between two hex perceptual hashes."""
    if not hash_a or not hash_b:
        return None
    try:
        return imagehash.hex_to_hash(hash_a) - imagehash.hex_to_hash(hash_b)
    except ValueError:
        return None
