"""Generate synthetic sample images so anyone can try the toolkit.

Usage: python examples/make_sample_images.py sample_gallery/
Creates sharp, blurred, dark, bright and duplicate test frames.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter


def main(out: str = "sample_gallery") -> None:
    out_dir = Path(out)
    out_dir.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(42)

    # Sharp, colourful "good" frame: checker + gradient
    yy, xx = np.mgrid[0:1600, 0:2400]
    checker = ((xx // 16 + yy // 16) % 2) * 110
    texture = rng.integers(0, 45, size=(1600, 2400))
    arr = np.stack([90 + checker + texture, 70 + xx // 30 + texture,
                    60 + yy // 40 + texture], axis=-1)
    good = Image.fromarray(np.clip(arr, 0, 255).astype("uint8"))
    good.save(out_dir / "IMG_0001_sharp.jpg", quality=92)
    good.save(out_dir / "IMG_0002_sharp_copy.jpg", quality=92)  # duplicate
    good.filter(ImageFilter.GaussianBlur(6)).save(
        out_dir / "IMG_0003_blurry.jpg", quality=92)

    dark = Image.fromarray((rng.random((1200, 1800, 3)) * 35).astype("uint8"))
    dark.save(out_dir / "IMG_0004_dark.jpg", quality=92)
    bright = Image.fromarray((225 + rng.random((1200, 1800, 3)) * 30).astype("uint8"))
    bright.save(out_dir / "IMG_0005_bright.jpg", quality=92)
    blocks = rng.integers(0, 255, size=(27, 40, 3)).astype("uint8")
    small_arr = np.asarray(Image.fromarray(blocks).resize((640, 427), Image.NEAREST))
    small = Image.fromarray(small_arr.astype("uint8"))
    small.save(out_dir / "IMG_0006_small.jpg", quality=92)
    print(f"Wrote 6 sample images to {out_dir}/")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "sample_gallery")
