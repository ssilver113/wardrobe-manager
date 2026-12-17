# /// script
# requires-python = ">=3.10,<3.15"  # onnxruntime has no 3.15 wheels yet
# dependencies = ["rembg[cpu]>=2.0.60", "pillow>=10"]
# ///
"""Cut the person (or a garment) out of renders and photos: transparent background, trimmed to the subject.

    uv run tools/cutout.py IMAGE [IMAGE ...] [--out DIR] [--height 1600] [--model birefnet-general]

Writes <name>-cutout.webp next to each image (or into --out): lossy WebP with alpha, cropped to the person with a
small margin above and at the sides and a tight one under the feet, so every cut-out stands on the same floor line.

Each output line ends with floor={"x":…,"y":…,"w":…,"h":…}: where the app draws the soft floor shadow under this
cut-out (centre and size as fractions of the cut-out's width and height), measured from the feet: their span, and how
far one stands in front of the other. Store it on the outfit image as `floor`. --floor-only measures existing
cut-outs without cutting anything (no model needed).

The model (BiRefNet, about 1 GB) downloads on first use into C:/scripts/wardrobe-cutout/models on Windows
(~/.cache/wardrobe-cutout/models elsewhere), or into U2NET_HOME when that is set. Runs on the CPU, ~15 s per image.
"""
import argparse
import json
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


def floor_of(cut):
    """Where the feet stand, as the floor shadow's centre and size in fractions of the image, or None.

    The feet are the bottom 6% of the figure (up to 15% when that shows one foot only: walking, the other foot raised
    behind). The widest empty gap between them splits them into two feet; each one's
    lowest pixel is its sole. The shadow sits a little above the soles (the feet stand in it, it shows around them),
    spans the feet plus a margin, and gets taller when one foot stands in front of the other."""
    from PIL import Image

    w_, h_ = cut.size
    m = cut.getchannel("A").point(lambda v: 255 if v > 128 else 0)
    box = m.getbbox()
    if not box:
        return None
    x0, y0, x1, y1 = box
    fig = y1 - y0
    # a walking pose has one foot raised behind the other: when the bottom 6% holds one foot only, look higher
    for frac in (0.06, 0.09, 0.12, 0.15):
        band = m.crop((0, y1 - max(4, int(frac * fig)), w_, y1))
        occ = list(band.resize((w_, 1), Image.BOX).tobytes())
        cols = [i for i, v in enumerate(occ) if v > 8]
        if not cols:
            return None
        fx0, fx1 = cols[0], cols[-1] + 1
        gap, run = None, None
        for i in range(fx0, fx1 + 1):
            empty = i < fx1 and occ[i] <= 8
            if empty and run is None:
                run = i
            elif not empty and run is not None:
                if gap is None or i - run > gap[1] - gap[0]:
                    gap = (run, i)
                run = None
        if gap:
            break
    feet = [(fx0, gap[0]), (gap[1], fx1)] if gap else [(fx0, fx1)]
    soles = []
    for a, b in feet:
        bb = m.crop((a, y0, b, y1)).getbbox()
        soles.append(y0 + bb[3] if bb else y1)
    lo, hi = max(soles), min(soles)
    cy = (lo + hi) / 2 - 0.02 * fig
    sh = 0.045 * fig + 0.6 * (lo - hi)
    sw = min(w_, max(0.3 * w_, 1.45 * (fx1 - fx0)))
    if frac > 0.06:
        # walking: feet in line, the back one raised. Keep the shadow as wide as a standing pose's, on the floor
        # under the front foot (the user wanted these to look like the others, 2026-12-17)
        cy = lo - 0.02 * fig - 0.25 * (lo - hi)
        sh = 0.045 * fig + 0.3 * (lo - hi)
        sw = max(sw, 0.85 * w_)
    return {"x": round((fx0 + fx1) / 2 / w_, 4), "y": round(cy / h_, 4), "w": round(sw / w_, 4), "h": round(sh / h_, 4)}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("images", nargs="+", type=Path)
    ap.add_argument("--out", type=Path, help="folder for the cut-outs (default: next to each image)")
    ap.add_argument("--height", type=int, default=1600, help="height of the saved cut-out in px (default 1600)")
    ap.add_argument("--model", default="birefnet-general", help="rembg model (default birefnet-general)")
    ap.add_argument("--quality", type=int, default=90, help="WebP quality (default 90)")
    ap.add_argument("--floor-only", action="store_true", help="only measure the floor shadow of existing cut-outs")
    a = ap.parse_args()

    if a.floor_only:
        from PIL import Image

        for src in a.images:
            print(f"{src} floor={json.dumps(floor_of(Image.open(src).convert('RGBA')))}", flush=True)
        return 0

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
            fl = json.dumps(floor_of(cut))
            print(f"{src} -> {dst} {cut.width}x{cut.height} {time.time() - t:.1f}s floor={fl}", flush=True)
        except Exception as e:  # keep going with the rest
            failed += 1
            print(f"{src}: FAILED {e}", file=sys.stderr, flush=True)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
