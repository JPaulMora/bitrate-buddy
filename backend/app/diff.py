import base64
from typing import Literal

import cv2
import numpy as np
from skimage.metrics import structural_similarity as ssim_fn

from app.security import validate_b64_payload, validate_decoded_dimensions

DiffMode = Literal["absdiff", "ssim_map"]


def decode_image_b64(data: str) -> np.ndarray:
    raw = validate_b64_payload(data)
    arr = np.frombuffer(raw, dtype=np.uint8)
    img = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    if img is None:
        raise ValueError("Could not decode image")
    h, w = img.shape[:2]
    validate_decoded_dimensions(w, h)
    return img


def encode_image_b64(img: np.ndarray) -> str:
    ok, buf = cv2.imencode(".png", img)
    if not ok:
        raise ValueError("Could not encode image")
    return base64.b64encode(buf.tobytes()).decode("ascii")


def align_sizes(a: np.ndarray, b: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    if a.shape[:2] == b.shape[:2]:
        return a, b
    b_resized = cv2.resize(b, (a.shape[1], a.shape[0]), interpolation=cv2.INTER_AREA)
    return a, b_resized


def compute_mse(a: np.ndarray, b: np.ndarray) -> float:
    a_f = a.astype(np.float64)
    b_f = b.astype(np.float64)
    return float(np.mean((a_f - b_f) ** 2))


def compute_ssim(a: np.ndarray, b: np.ndarray) -> float:
    gray_a = cv2.cvtColor(a, cv2.COLOR_BGR2GRAY)
    gray_b = cv2.cvtColor(b, cv2.COLOR_BGR2GRAY)
    score, _ = ssim_fn(gray_a, gray_b, full=True)
    return float(score)


def absdiff_map(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    a, b = align_sizes(a, b)
    diff = cv2.absdiff(a, b)
    gray = cv2.cvtColor(diff, cv2.COLOR_BGR2GRAY)
    heatmap = cv2.applyColorMap(gray, cv2.COLORMAP_JET)
    return heatmap


def ssim_disparity_map(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    a, b = align_sizes(a, b)
    gray_a = cv2.cvtColor(a, cv2.COLOR_BGR2GRAY)
    gray_b = cv2.cvtColor(b, cv2.COLOR_BGR2GRAY)
    _, ssim_map = ssim_fn(gray_a, gray_b, full=True)
    dissim = (1.0 - ssim_map).clip(0.0, 1.0)
    dissim_u8 = (dissim * 255).astype(np.uint8)
    return cv2.applyColorMap(dissim_u8, cv2.COLORMAP_INFERNO)


def compare_images(
    image_a_b64: str, image_b_b64: str, mode: DiffMode = "absdiff"
) -> dict:
    a = decode_image_b64(image_a_b64)
    b = decode_image_b64(image_b_b64)
    a, b = align_sizes(a, b)

    mse = compute_mse(a, b)
    ssim_score = compute_ssim(a, b)

    if mode == "ssim_map":
        result = ssim_disparity_map(a, b)
    else:
        result = absdiff_map(a, b)

    return {
        "image": encode_image_b64(result),
        "mse": mse,
        "ssim": ssim_score,
    }
