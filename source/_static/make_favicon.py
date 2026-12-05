"""Generate the site icon (favicon.ico, favicon.svg, copy in ../_extra/) with Pillow. Run: python make_favicon.py"""

from pathlib import Path

from PIL import Image, ImageDraw

# Okabe-Ito colour-blind-safe pair on a dark ground: high contrast.
BG, NODE, EDGE = "#0b1f33", "#f0e442", "#56b4e9"
NODES = [(0.25, 0.27), (0.75, 0.27), (0.5, 0.78)]  # a small triangle of connected neurons

here = Path(__file__).parent


def render(size: int) -> Image.Image:
    """Draw the icon at ``size`` pixels, supersampled for smooth edges."""
    s = size * 8
    img = Image.new("RGBA", (s, s), BG)
    d = ImageDraw.Draw(img)
    pts = [(x * s, y * s) for x, y in NODES]
    for a, b in ((0, 1), (1, 2), (2, 0)):
        d.line([pts[a], pts[b]], fill=EDGE, width=int(s * 0.09))
    r = s * 0.14
    for x, y in pts:
        d.ellipse([x - r, y - r, x + r, y + r], fill=NODE)
    return img.resize((size, size), Image.LANCZOS)


def svg() -> str:
    """The same icon as SVG."""
    pts = [(x * 64, y * 64) for x, y in NODES]
    lines = "".join(
        f'<line x1="{pts[a][0]}" y1="{pts[a][1]}" x2="{pts[b][0]}" y2="{pts[b][1]}"/>' for a, b in ((0, 1), (1, 2), (2, 0))
    )
    dots = "".join(f'<circle cx="{x}" cy="{y}" r="9"/>' for x, y in pts)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" fill="{BG}"/>'
        f'<g stroke="{EDGE}" stroke-width="5.8">{lines}</g><g fill="{NODE}">{dots}</g></svg>\n'
    )


if __name__ == "__main__":
    ico = here / "favicon.ico"
    render(64).save(ico, sizes=[(16, 16), (32, 32), (48, 48), (64, 64)])
    (here / "favicon.svg").write_text(svg(), encoding="utf-8")
    (here.parent / "_extra" / "favicon.ico").write_bytes(ico.read_bytes())
