"""Basic validation for base64 image payloads sent to the API."""

import base64
import binascii
import re
from typing import Final

# ~10 MB decoded per image; ~14 MB base64 string
MAX_DECODED_BYTES: Final[int] = 10 * 1024 * 1024
MAX_B64_CHARS: Final[int] = 14_000_000
MAX_WIDTH: Final[int] = 4096
MAX_HEIGHT: Final[int] = 4096
MAX_PIXELS: Final[int] = 4096 * 4096

# PNG, JPEG, WebP magic bytes
_ALLOWED_SIGNATURES: Final[tuple[bytes, ...]] = (
    b"\x89PNG\r\n\x1a\n",
    b"\xff\xd8\xff",
    b"RIFF",  # WebP checked below
)

_B64_RE = re.compile(r"^[A-Za-z0-9+/]*={0,2}$")


def strip_data_url(data: str) -> str:
    data = data.strip()
    if "," in data:
        data = data.split(",", 1)[1]
    return data


def validate_b64_payload(data: str) -> bytes:
    """Decode and bounds-check base64 image data before OpenCV."""
    if not data or not isinstance(data, str):
        raise ValueError("Image payload is required")

    if len(data) > MAX_B64_CHARS:
        raise ValueError(f"Image payload exceeds maximum size ({MAX_B64_CHARS} chars)")

    payload = strip_data_url(data)
    if not payload:
        raise ValueError("Image payload is empty")

    if len(payload) % 4 != 0:
        raise ValueError("Invalid base64 encoding")

    if not _B64_RE.match(payload):
        raise ValueError("Invalid base64 characters")

    try:
        raw = base64.b64decode(payload, validate=True)
    except (binascii.Error, ValueError) as e:
        raise ValueError("Invalid base64 encoding") from e

    if len(raw) == 0:
        raise ValueError("Decoded image is empty")

    if len(raw) > MAX_DECODED_BYTES:
        raise ValueError(f"Image exceeds maximum size ({MAX_DECODED_BYTES} bytes)")

    if not _looks_like_image(raw):
        raise ValueError("Payload is not a supported image (PNG, JPEG, or WebP)")

    return raw


def _looks_like_image(raw: bytes) -> bool:
    if raw.startswith(b"\x89PNG\r\n\x1a\n"):
        return True
    if raw.startswith(b"\xff\xd8\xff"):
        return True
    if raw.startswith(b"RIFF") and len(raw) >= 12 and raw[8:12] == b"WEBP":
        return True
    return False


def validate_decoded_dimensions(width: int, height: int) -> None:
    if width <= 0 or height <= 0:
        raise ValueError("Invalid image dimensions")
    if width > MAX_WIDTH or height > MAX_HEIGHT:
        raise ValueError(f"Image dimensions exceed {MAX_WIDTH}x{MAX_HEIGHT}")
    if width * height > MAX_PIXELS:
        raise ValueError("Image pixel count too large")
