# /// script
# requires-python = ">=3.10,<3.15"  # onnxruntime has no 3.15 wheels yet
# dependencies = ["rembg[cpu]>=2.0.60", "pillow>=10"]
# ///
"""Cut the person (or a garment) out of renders and photos: transparent background, trimmed to the subject.

    uv run tools/cutout.py IMAGE [IMAGE ...] [--out DIR] [--height 1600] [--model birefnet-general]

Writes <name>-cutout.webp next to each image (or into --out): lossy WebP with alpha, cropped to the person with a
small margin above and at the sides and a tight one under the feet, so every cut-out stands on the same floor line.
The app draws it on the card with a soft floor shadow.

The model (BiRefNet, about 1 GB) downloads on first use into C:/scripts/wardrobe-cutout/models on Windows
(~/.cache/wardrobe-cutout/models elsewhere), or into U2NET_HOME when that is set. Runs on the CPU, ~15 s per image.
"""
import argparse
import os
import sys
import time
from pathlib import Path


def model_home() -> Path:
    if os.environ.get("U2NET_HOME"):
        return Path(os.environ["U2NET_HOME"])
    # A visible folder on Windows rather than AppData, so a 1 GB download can't hide (README.txt sits beside it).
    base = Path("C:/scripts") if os.name == "nt" else Path.home() / ".cache"
    return base / "wardrobe-cutout" / "models"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("images", nargs="+", type=Path)
    ap.add_argument("--out", type=Path, help="folder for the cut-outs (default: next to each image)")
    ap.add_argument("--height", type=int, default=1600, help="height of the saved cut-out in px (default 1600)")
    ap.add_argument("--model", default="birefnet-general", help="rembg model (default birefnet-general)")
    ap.add_argument("--quality", type=int, default=90, help="WebP quality (default 90)")
    a = ap.parse_args()

    os.environ["U2NET_HOME"] = str(model_home())
    from PIL import Image  # imported late so --help is instant
    from rembg import new_session, remove

    session = new_session(a.model)
    failed = 0
    for src in a.images:
        t = time.time()
        try:
            im = Image.open(src).convert("RGB")
            cut = remove(im, session=session)
            box = cut.getchannel("A").point(lambda v: 255 if v > 24 else 0).getbbox()
            if not box:
                raise ValueError("no person found")
            x0, y0, x1, y1 = box
            m = int(0.03 * (y1 - y0))
            cut = cut.crop((max(0, x0 - m), max(0, y0 - m), min(cut.width, x1 + m), min(cut.height, y1 + m // 3)))
            if cut.height > a.height:
                cut = cut.resize((round(cut.width * a.height / cut.height), a.height), Image.LANCZOS)
            out_dir = a.out or src.parent
            out_dir.mkdir(parents=True, exist_ok=True)
            dst = out_dir / f"{src.stem}-cutout.webp"
            cut.save(dst, "WEBP", quality=a.quality, alpha_quality=100, method=6)
            print(f"{src} -> {dst} {cut.width}x{cut.height} {time.time() - t:.1f}s", flush=True)
        except Exception as e:  # keep going with the rest
            failed += 1
            print(f"{src}: FAILED {e}", file=sys.stderr, flush=True)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
