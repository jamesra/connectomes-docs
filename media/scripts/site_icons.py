"""Generate the site icons with Pillow from the landing page's network graph (landing/network.jpg's source picture).

The mark is the whole RC1 connectivity web, exported from Viking in 2014 (Viking-Net4.8
``Documentation/source/export/Network_2014_11_25.png``), cropped square around the web. Its edges are one or two
pixels wide in a 1897 px picture, so a plain resize to 16-72 px averages them into noise; each edge is first widened
with a maximum filter (``EDGE_WIDEN`` px) so the web's outline and its brightest branches stay crisp when small.

Outputs: source/_static/site-mark.png (72 px, drawn at 36 px beside the site name: sharp on 2x screens),
source/_static/favicon.ico (16/32/48/64), source/_extra/favicon.ico (site root) and source/_extra/apple-touch-icon.png
(180 px).

Run: python media/scripts/site_icons.py
"""

from pathlib import Path

from PIL import Image, ImageEnhance, ImageFilter

NETWORK = Path(r"D:\src\git\Viking-Net4.8\Documentation\source\export\Network_2014_11_25.png")
CROP = (300, 0, 1700, 1288)  # the web, square-padded below; drops the long single edges at the far left and right
EDGE_WIDEN = 11  # MaxFilter size in source pixels
BRIGHTNESS = 1.25

SOURCE = Path(__file__).resolve().parents[2] / "source"
STATIC, EXTRA = SOURCE / "_static", SOURCE / "_extra"


def master() -> Image.Image:
    """The cropped, square, edge-widened web on black, at source resolution."""
    web = Image.open(NETWORK).convert("RGB").crop(CROP)
    web = web.filter(ImageFilter.MaxFilter(EDGE_WIDEN))
    web = ImageEnhance.Brightness(web).enhance(BRIGHTNESS)
    side = max(web.size)
    square = Image.new("RGB", (side, side), "black")
    square.paste(web, ((side - web.width) // 2, (side - web.height) // 2))
    return square


def render(img: Image.Image, size: int) -> Image.Image:
    """``img`` at ``size`` pixels."""
    return img.resize((size, size), Image.LANCZOS)


if __name__ == "__main__":
    web = master()
    render(web, 72).save(STATIC / "site-mark.png", optimize=True)
    ico = STATIC / "favicon.ico"
    render(web, 64).save(ico, sizes=[(16, 16), (32, 32), (48, 48), (64, 64)])
    (EXTRA / "favicon.ico").write_bytes(ico.read_bytes())
    render(web, 180).save(EXTRA / "apple-touch-icon.png", optimize=True)
