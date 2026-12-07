"""Show how a figure looks to colour-blind readers: one sheet with the original and three simulations.

For each PNG given, writes ``<name>_cvd.png`` into ``--out``: a 2 x 2 sheet with the original (top left) and the
image as seen with deuteranopia (no green cones), protanopia (no red cones) and tritanopia (no blue cones), each
panel labelled. Look at the sheet: every distinction the figure's meaning depends on (lines, classes, markers) must
still be visible in all four panels.

Models (both from the ``daltonlens`` package, which implements and compares the published CVD simulations):

* deuteranopia and protanopia: Machado, Oliveira & Fernandes (2009), "A physiologically-based model for simulation
  of color vision deficiency", IEEE TVCG 15(6):1291-1298, at severity 1.0 (full dichromacy);
* tritanopia: Brettel, Viénot & Mollon (1997), "Computerized simulation of color appearance for dichromats",
  JOSA A 14(10):2647-2655. Machado's model is not accurate for tritanopia (``daltonlens`` documentation), so the
  tritan panel uses Brettel's.

Usage::

    python colorblind_check.py source/_static/figures/stratification/rc1_CBb3_CBb4_CBb5_CBb6_strata.png --out <folder>

Transparent pixels are composited on white, as the site shows them. Panels wider than ``PANEL_MAX_WIDTH`` are
scaled down so the sheet stays readable. Needs ``daltonlens`` (``pip install daltonlens``; it brings ``numpy`` and
``Pillow``). Python 3.10 or later.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

try:
    from daltonlens import simulate
except ImportError:  # pragma: no cover - message for the reader
    sys.exit("colorblind_check: needs daltonlens; run: pip install daltonlens")

#: Widest panel on the sheet, in pixels; larger figures are scaled down (aspect kept) so four fit on one screen.
PANEL_MAX_WIDTH = 1000
#: Height of the label bar above each panel, and its font size, in pixels.
LABEL_HEIGHT = 48
FONT_SIZE = 30
#: Gap between panels, in pixels.
GAP = 16


def load_rgb(path: Path) -> Image.Image:
    """Open a PNG as RGB, compositing any transparency on white."""
    image = Image.open(path)
    if image.mode in ("RGBA", "LA", "P"):
        image = image.convert("RGBA")
        white = Image.new("RGBA", image.size, (255, 255, 255, 255))
        image = Image.alpha_composite(white, image)
    image = image.convert("RGB")
    if image.width > PANEL_MAX_WIDTH:
        height = round(image.height * PANEL_MAX_WIDTH / image.width)
        image = image.resize((PANEL_MAX_WIDTH, height), Image.Resampling.LANCZOS)
    return image


def simulations(image: Image.Image) -> list[tuple[str, Image.Image]]:
    """Return the original and the three dichromat simulations, each with its panel label."""
    rgb = np.asarray(image, dtype=np.uint8)
    machado = simulate.Simulator_Machado2009()
    brettel = simulate.Simulator_Brettel1997()
    panels = [
        ("Original", rgb),
        ("Deuteranopia (Machado 2009)", machado.simulate_cvd(rgb, simulate.Deficiency.DEUTAN, severity=1.0)),
        ("Protanopia (Machado 2009)", machado.simulate_cvd(rgb, simulate.Deficiency.PROTAN, severity=1.0)),
        ("Tritanopia (Brettel 1997)", brettel.simulate_cvd(rgb, simulate.Deficiency.TRITAN, severity=1.0)),
    ]
    return [(label, Image.fromarray(np.asarray(array, dtype=np.uint8))) for label, array in panels]


def sheet(panels: list[tuple[str, Image.Image]]) -> Image.Image:
    """Lay four labelled panels out 2 x 2 on a white sheet."""
    width, height = panels[0][1].size
    cell_h = LABEL_HEIGHT + height
    out = Image.new("RGB", (2 * width + 3 * GAP, 2 * cell_h + 3 * GAP), "white")
    draw = ImageDraw.Draw(out)
    font = ImageFont.load_default(size=FONT_SIZE)
    for index, (label, panel) in enumerate(panels):
        x = GAP + (index % 2) * (width + GAP)
        y = GAP + (index // 2) * (cell_h + GAP)
        draw.text((x, y + (LABEL_HEIGHT - FONT_SIZE) // 2), label, fill="black", font=font)
        out.paste(panel, (x, y + LABEL_HEIGHT))
        draw.rectangle((x - 1, y + LABEL_HEIGHT - 1, x + width, y + LABEL_HEIGHT + height), outline=(128, 128, 128))
    return out


def main() -> None:
    """Parse arguments and write one sheet per input PNG."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("png", nargs="+", type=Path, help="PNG figures or screenshots to check")
    parser.add_argument("--out", type=Path, default=Path("."), help="folder for the <name>_cvd.png sheets")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    for path in args.png:
        target = args.out / f"{path.stem}_cvd.png"
        sheet(simulations(load_rgb(path))).save(target, optimize=True)
        print(target)


if __name__ == "__main__":
    main()
