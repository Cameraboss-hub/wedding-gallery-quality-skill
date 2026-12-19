"""Image-quality analysis: resolution, sharpness, exposure and colour.

Core analysis uses Pillow + NumPy only. OpenCV is used opportunistically
for sharpness when installed, with an equivalent NumPy fallback, so the
toolkit runs on a plain Python install.
"""
from __future__ import annotations

import hashlib
from dataclasses import asdict, dataclass, field
from pathlib import Path

import numpy as np
from PIL import Image

try:  # optional acceleration / cross-check
    import cv2  # type: ignore
except Exception:  # pragma: no cover - depends on environment
    cv2 = None

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".tif", ".tiff", ".webp", ".bmp"}


@dataclass
class ImageReport:
    path: str
    filename: str
    width: int
    height: int
    megapixels: float
    orientation: str
    file_size_kb: float
    sharpness: float          # variance of Laplacian (higher = sharper)
    mean_luminance: float     # 0-255
    shadow_clip_pct: float    # % pixels near black
    highlight_clip_pct: float # % pixels near white
    mean_saturation: float    # 0-255 (HSV S channel)
    colour_cast: str          # neutral / warm / cool / green / magenta
    score: float              # 0-100 composite
    flags: list[str] = field(default_factory=list)
    sha256: str = ""
    dhash: str = ""

    def to_dict(self) -> dict:
        d = asdict(self)
        d["flags"] = ";".join(self.flags)
        return d


def _laplacian_variance(gray: np.ndarray) -> float:
    if cv2 is not None:
        return float(cv2.Laplacian(gray, cv2.CV_64F).var())
    g = gray.astype(np.float64)
    lap = (-4 * g[1:-1, 1:-1] + g[:-2, 1:-1] + g[2:, 1:-1]
           + g[1:-1, :-2] + g[1:-1, 2:])
    return float(lap.var()) if lap.size else 0.0


def dhash(image: Image.Image, hash_size: int = 8) -> str:
    """Difference hash for near-duplicate detection."""
    small = image.convert("L").resize((hash_size + 1, hash_size), Image.LANCZOS)
    pixels = np.asarray(small, dtype=np.int16)
    diff = pixels[:, 1:] > pixels[:, :-1]
    bits = "".join("1" if b else "0" for b in diff.flatten())
    return f"{int(bits, 2):0{hash_size * hash_size // 4}x}"


def hamming(a: str, b: str) -> int:
    return bin(int(a, 16) ^ int(b, 16)).count("1")


def analyse_image(path: str | Path, *, min_long_edge: int = 2000,
                  blur_threshold: float = 60.0) -> ImageReport:
    path = Path(path)
    data = path.read_bytes()
    with Image.open(path) as img:
        img = img.convert("RGB")
        width, height = img.size
        # Analyse a downscaled copy for speed; metrics are scale-stable enough
        # for triage and this keeps 45MP wedding files fast.
        thumb = img.copy()
        thumb.thumbnail((1024, 1024), Image.LANCZOS)
        arr = np.asarray(thumb).astype(np.float64)
        gray = np.asarray(thumb.convert("L"))
        hsv = np.asarray(thumb.convert("HSV")).astype(np.float64)
        phash = dhash(img)

    luminance = arr @ np.array([0.2126, 0.7152, 0.0722])
    mean_lum = float(luminance.mean())
    shadow_pct = float((luminance < 8).mean() * 100)
    highlight_pct = float((luminance > 247).mean() * 100)
    saturation = float(hsv[:, :, 1].mean())
    sharpness = _laplacian_variance(gray)

    r, g, b = (float(arr[:, :, i].mean()) for i in range(3))
    if abs(r - b) < 8 and abs(g - (r + b) / 2) < 8:
        cast = "neutral"
    elif r - b >= 8:
        cast = "warm"
    elif b - r >= 8:
        cast = "cool"
    elif g > r and g > b:
        cast = "green"
    else:
        cast = "magenta"

    flags: list[str] = []
    long_edge = max(width, height)
    if long_edge < min_long_edge:
        flags.append("low_resolution")
    if sharpness < blur_threshold:
        flags.append("possibly_blurry")
    if mean_lum < 55:
        flags.append("underexposed")
    if mean_lum > 205:
        flags.append("overexposed")
    if shadow_pct > 12:
        flags.append("crushed_shadows")
    if highlight_pct > 12:
        flags.append("blown_highlights")
    if saturation < 25:
        flags.append("low_saturation")

    # Composite score: resolution 25, sharpness 35, exposure 25, colour 15.
    res_score = min(long_edge / 4000, 1.0) * 25
    sharp_score = min(np.log10(sharpness + 1) / 3.0, 1.0) * 35
    exposure_score = max(0.0, 25 - abs(mean_lum - 128) / 128 * 25
                         - max(shadow_pct, highlight_pct) * 0.4)
    colour_score = min(saturation / 110, 1.0) * 15
    score = round(float(res_score + sharp_score + exposure_score + colour_score), 1)

    return ImageReport(
        path=str(path), filename=path.name, width=width, height=height,
        megapixels=round(width * height / 1_000_000, 2),
        orientation="landscape" if width > height else "portrait" if height > width else "square",
        file_size_kb=round(len(data) / 1024, 1),
        sharpness=round(sharpness, 1), mean_luminance=round(mean_lum, 1),
        shadow_clip_pct=round(shadow_pct, 2),
        highlight_clip_pct=round(highlight_pct, 2),
        mean_saturation=round(saturation, 1), colour_cast=cast,
        score=score, flags=flags,
        sha256=hashlib.sha256(data).hexdigest(), dhash=phash,
    )


def scan_folder(folder: str | Path, recursive: bool = True) -> list[ImageReport]:
    folder = Path(folder)
    if not folder.is_dir():
        raise NotADirectoryError(folder)
    paths = folder.rglob("*") if recursive else folder.glob("*")
    reports = []
    for p in sorted(paths):
        if p.is_file() and p.suffix.lower() in IMAGE_EXTENSIONS:
            try:
                reports.append(analyse_image(p))
            except Exception as exc:  # corrupt file: record, don't crash scan
                reports.append(ImageReport(
                    path=str(p), filename=p.name, width=0, height=0,
                    megapixels=0, orientation="unknown", file_size_kb=round(p.stat().st_size/1024,1),
                    sharpness=0, mean_luminance=0, shadow_clip_pct=0,
                    highlight_clip_pct=0, mean_saturation=0, colour_cast="unknown",
                    score=0, flags=[f"unreadable:{type(exc).__name__}"]))
    return reports
