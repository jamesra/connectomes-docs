"""Mark the controls a reviewer uses on two screenshots of the segmentation gallery.

Reads two screenshots of the TEM gallery on RC1 (1092 px wide): the card grid with its filter panel, and the card
viewer. Blanks the signed-in user name in the header, outlines each control in yellow with a black edge, and puts a
numbered badge in a gap beside it; controls a reviewer should leave alone get a "!" badge. The numbers match the lists on
how-to/review-masks-in-the-segmentation-gallery.md.

    python media/scripts/gallery_review_callouts.py --grid <grid.jpg> --viewer <viewer.jpg> --out <folder>

Writes gallery-grid-callouts.png and gallery-viewer-callouts.png into --out.
"""
import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

# The header text that shows the signed-in user (identical place on both screenshots).
USER_NAME_BOX = (925, 6, 1028, 34)

# (badge text, [(box, badge centre)]). Boxes are (x0, y0, x1, y1) in screenshot pixels; each badge sits in a gap
# beside its box so it never covers a control's label.
GRID_CALLOUTS = [
    ("1", [((12, 66, 306, 94), (115, 48))]),                        # Training set, Volume
    ("2", [((320, 70, 398, 124), (372, 56))]),                      # View: Approved / Rejected / Unknown
    ("3", [((406, 66, 518, 94), (452, 56))]),                       # Split
    ("4", [((760, 66, 980, 94), (835, 56)),                         # Structure
           ((12, 150, 172, 174), (75, 140)),                        # Location
           ((352, 150, 570, 174), (380, 140))]),                    # Z
    ("5", [((400, 198, 460, 292), (438, 186)),                      # Size
           ((528, 182, 590, 218), (590, 180))]),                    # Colour-blind
    ("6", [((20, 340, 60, 380), (78, 360))]),                       # card: Approve
    ("7", [((411, 340, 451, 380), (393, 360))]),                    # card: Reject
    ("8", [((15, 775, 70, 796), (42, 758))]),                       # card: #location link (opens Viking)
    ("9", [((435, 775, 458, 796), (446, 758))]),                    # card: Refresh mask
    ("!", [((12, 198, 148, 222), (100, 186)),                       # Accept all, Reject all
           ((154, 198, 246, 246), (230, 186)),                      # Update all, Update visible
           ((814, 150, 996, 174), (900, 140))]),                    # Export, Repair pack, Import
]

VIEWER_CALLOUTS = [
    ("1", [((12, 216, 114, 318), (128, 232))]),                     # Approve
    ("2", [((895, 216, 997, 318), (880, 232))]),                    # Reject
    ("3", [((999, 216, 1092, 318), (1046, 334))]),                  # Refresh mask
    ("4", [((124, 540, 154, 580), (139, 522)),                      # previous
           ((852, 540, 884, 580), (868, 522))]),                    # next
    ("5", [((818, 932, 1080, 1102), (800, 1015))]),                 # keyboard keys
]

EDGE = (0, 0, 0)
FILL = (255, 214, 10)


def font(size):
    for name in ("arialbd.ttf", "DejaVuSans-Bold.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def badge(draw, x, y, text, f):
    r = 13
    draw.ellipse((x - r - 2, y - r - 2, x + r + 2, y + r + 2), fill=EDGE)
    draw.ellipse((x - r, y - r, x + r, y + r), fill=FILL)
    draw.text((x, y), text, fill=EDGE, font=f, anchor="mm")


def mark(src, dst, callouts, width):
    img = Image.open(src).convert("RGB")
    if img.width != width:
        raise SystemExit(f"{src} is {img.width} px wide; the boxes are drawn for {width} px")
    draw = ImageDraw.Draw(img)
    draw.rectangle(USER_NAME_BOX, fill=img.getpixel((USER_NAME_BOX[0] - 4, USER_NAME_BOX[1] + 4)))
    f = font(16)
    for text, marks in callouts:
        for (x0, y0, x1, y1), _ in marks:
            draw.rectangle((x0 - 1, y0 - 1, x1 + 1, y1 + 1), outline=EDGE, width=5)
            draw.rectangle((x0, y0, x1, y1), outline=FILL, width=3)
        for _, (bx, by) in marks:
            badge(draw, bx, by, text, f)
    img.save(dst, optimize=True)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--grid", required=True, type=Path, help="screenshot of the card grid and filter panel")
    p.add_argument("--viewer", required=True, type=Path, help="screenshot of the card viewer")
    p.add_argument("--out", required=True, type=Path, help="output folder")
    a = p.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    mark(a.grid, a.out / "gallery-grid-callouts.png", GRID_CALLOUTS, 1092)
    mark(a.viewer, a.out / "gallery-viewer-callouts.png", VIEWER_CALLOUTS, 1092)


if __name__ == "__main__":
    main()
