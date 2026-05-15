import base64

import numpy as np
import pytest

from tests.conftest import png_b64_from_array


def test_health(client):
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json() == {"ok": True}


def test_diff_identical_images(client):
    img = np.zeros((32, 32, 3), dtype=np.uint8)
    b64 = png_b64_from_array(img)
    res = client.post(
        "/api/diff",
        json={"image_a": b64, "image_b": b64, "mode": "absdiff"},
    )
    assert res.status_code == 200
    body = res.json()
    assert body["mse"] == 0.0
    assert body["ssim"] == pytest.approx(1.0, abs=1e-6)
    assert "image" in body and len(body["image"]) > 0


def test_diff_rejects_oversized_payload(client):
    huge = "A" * 15_000_001
    res = client.post(
        "/api/diff",
        json={"image_a": huge, "image_b": huge, "mode": "absdiff"},
    )
    assert res.status_code == 400
    assert "maximum size" in res.json()["detail"].lower()


def test_diff_rejects_non_image_bytes(client):
    bad = base64.b64encode(b"not an image at all").decode("ascii")
    res = client.post(
        "/api/diff",
        json={"image_a": bad, "image_b": bad, "mode": "absdiff"},
    )
    assert res.status_code == 400
    assert "not a supported image" in res.json()["detail"].lower()
