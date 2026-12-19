---
page-kind: how-to
sources:
  - connectomes-docs:scripts/check_a11y.py (pa11y-ci, WCAG2AA, errors only, no colour scheme set)
  - connectomes-docs:source/conf.py (html_theme_options sets fonts only, no colours)
  - connectomes-docs:source/_static/site.css (landing hero: gradient, background-clip text backdrop, secondary button)
  - "furo 2025.12.19: _static/styles/furo.css in the build (color-background-primary, color-background-secondary, light then dark)"
  - "Checked 2026-12-07: pa11y 10.0.0 (npx pa11y) with --include-warnings on index.html, explanation/nornir-tem-pipeline.html and how-to/find-a-cell.html, in light and dark; a scratch page with a dark-mode-only grey; the contrast script below run on furo.css and 1280 px screenshots of the landing page in both schemes"
---

# Check contrast the accessibility check cannot measure

Find text on this site whose contrast the automatic check skips, and measure it: text over a photo or gradient,
partly transparent colours, the other colour scheme, and the theme colours themselves.

[The site's accessibility check](run-the-sites-accessibility-check-and-read-its-output.md) fails a page when it can
compute a contrast ratio below WCAG AA: 4.5:1 for normal text, 3:1 for large text. Where it can't compute one, it
gives a warning, and the script prints errors only. A low-vision reader then meets text nobody measured. Do this
check when you change `site.css`, the theme or its colours, or put text over an image.

## What the check skips

| Case | What pa11y does | Where on this site |
|---|---|---|
| Text over a background image or gradient | Warning `G18.BgImage`, or nothing when the image is on another element | The landing page's hero: a photo and a gradient under white text |
| Partly transparent text or background | Warning `G18.Alpha`: "This element's text or background contains transparency." | The hero's "Start the tutorial" button (`rgba` background) |
| Absolutely positioned text | Warning `G18.Abs`: "This element is absolutely positioned and the background color can not be determined." | Furo's hidden search button and "View this page" label (screen-reader only; nothing to fix) |
| The other colour scheme | Not checked: one run measures one scheme | Every page; furo has a light and a dark scheme |
| Text inside an image or movie | Not checked: it is pixels | Figure labels, burned-in movie captions |

`check_a11y.py` doesn't choose a colour scheme. The headless browser follows the computer's own setting: on Windows
with dark apps it checks the dark scheme (seen 2026-12-07), and on a computer without a setting, such as the build
on GitHub, the light one. A colour that fails only in the other scheme passes your local run and fails, or never
gets checked, elsewhere.

## 1. Serve the build

Build the site (step 1 of [Add or change a page on this site](contribute-to-this-site.md)), then serve it in a
second shell and leave it running:

```bash
python -m http.server 8000 --bind 127.0.0.1 --directory _build/html
```

## 2. List the contrast warnings on your page

You need [Node](https://nodejs.org/). Run pa11y on the page with warnings included, and keep the contrast lines
(`1_4_3`):

```bash
npx --yes pa11y --standard WCAG2AA --include-warnings http://127.0.0.1:8000/index.html | grep -B1 -A3 "1_4_3"
```

Each warning names the element:

```text
 • Warning: This element's text or background contains transparency. Ensure the contrast ratio between the text and background are at least 4.5:1.
   ├── WCAG2AA.Principle1.Guideline1_4.1_4_3.G18.Alpha
   ├── #connectomes-nornir-and-viking > p:nth-child(4) > a:nth-child(2)
   └── <a class="landing-secondary-button" href="tutorials/first-viking-session.html">Start the tutorial</a>
```

Measure each one you wrote or styled (step 5). Errors (`G18.Fail`, `G145.Fail`) in the same output are the ones
`check_a11y.py` reports; fix them as in its page.

## 3. Run it in both colour schemes

Make two pa11y settings files, in a folder outside the repository:

```bash
echo '{"chromeLaunchConfig":{"args":["--blink-settings=preferredColorScheme=1"]}}' > light.json
echo '{"chromeLaunchConfig":{"args":["--blink-settings=preferredColorScheme=0"]}}' > dark.json
```

(`1` is light, `0` is dark.) Then run the page in each:

```bash
npx --yes pa11y --standard WCAG2AA --config light.json http://127.0.0.1:8000/index.html
npx --yes pa11y --standard WCAG2AA --config dark.json http://127.0.0.1:8000/index.html
```

Both must end `No issues found!`. An error in one scheme only is usually a fixed colour in `site.css` (`#000`, `#fff`)
where a theme variable belongs: `var(--color-foreground-primary)` on `var(--color-background-primary)` follows the
scheme.

## 4. Check the theme colours

The link and accent colours (`color-brand-primary`, `color-brand-content`) are furo's own defaults: neither
`source/conf.py` nor `source/_static/site.css` sets them. `site.css` uses them through `var(...)` (buttons, card
links, focus outlines) and sets fixed colours only on the landing page's hero (step 5). The script's `theme` mode
reads them from the built `furo.css` and measures them on furo's backgrounds. If `conf.py` or `site.css` ever sets
one of them, measure that value with `pair`. Save this script outside the repository as `contrast.py`; it is used again in step 5. It needs
only Python, and Pillow for `box`.

% check: skip reads a build of this site
```python
"""WCAG 2 contrast ratios for text the accessibility check cannot measure. Run from the site's checkout.

  python contrast.py pair "#ffffff" "#0072b2"         ratio of two colours
  python contrast.py theme                            furo's link colours on its backgrounds, light and dark
  python contrast.py hide _build/html/index.html ".landing-lead"
                                                      write index.notext.html beside it, those elements invisible
  python contrast.py box "#ffffff" shot.png 340,255,830,410
                                                      text colour against every pixel in that box of a screenshot
"""
import re
import sys
from pathlib import Path


def luminance(rgb):
    """WCAG 2 relative luminance of an (r, g, b) tuple of 0-255 values."""
    lin = [c / 255 / 12.92 if c / 255 <= 0.04045 else ((c / 255 + 0.055) / 1.055) ** 2.4 for c in rgb]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def rgb(hex_colour):
    h = hex_colour.lstrip("#")
    h = "".join(c * 2 for c in h) if len(h) == 3 else h
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def ratio(a, b):
    """Contrast ratio of two (r, g, b) colours, 1 to 21."""
    hi, lo = sorted((luminance(a), luminance(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def verdict(r):
    return "ok" if r >= 4.5 else "large text only (3:1)" if r >= 3 else "FAILS"


cmd, args = sys.argv[1], sys.argv[2:]
if cmd == "pair":
    r = ratio(rgb(args[0]), rgb(args[1]))
    print(f"{r:.2f}:1 {verdict(r)}")
elif cmd == "theme":
    furo = Path("_build/html/_static/styles/furo.css").read_text(encoding="utf-8")

    def furo_colour(name, n):
        """furo.css's value of --name: the light value first, then dark."""
        return re.findall(rf"--{name}:(#[0-9a-fA-F]{{3,6}})", furo)[n]

    for n, scheme in enumerate(("light", "dark")):
        for fg in ("color-brand-primary", "color-brand-content"):
            fg_hex = furo_colour(fg, n)
            for bg in ("color-background-primary", "color-background-secondary"):
                bg_hex = furo_colour(bg, n)
                r = ratio(rgb(fg_hex), rgb(bg_hex))
                print(f"{scheme:5} {fg} {fg_hex} on {bg} {bg_hex}: {r:.2f}:1 {verdict(r)}")
elif cmd == "hide":
    page = Path(args[0])
    style = f"<style>{args[1]}{{visibility:hidden!important}}</style></head>"
    out = page.with_name(page.stem + ".notext.html")
    out.write_text(page.read_text(encoding="utf-8").replace("</head>", style, 1), encoding="utf-8")
    print(out)
elif cmd == "box":
    from PIL import Image
    text = rgb(args[0])
    x0, y0, x1, y1 = (int(v) for v in args[2].split(","))
    data = Image.open(args[1]).convert("RGB").crop((x0, y0, x1, y1)).tobytes()
    pixels = zip(data[0::3], data[1::3], data[2::3])
    ratios = sorted(ratio(text, p) for p in pixels)
    worst = ratios[0]
    print(f"worst {worst:.2f}:1 {verdict(worst)}; 1% of the box below {ratios[len(ratios) // 100]:.2f}:1;"
          f" median {ratios[len(ratios) // 2]:.2f}:1")
```

From the checkout, with a build in `_build/html`:

```bash
python <folder>/contrast.py theme
```

With furo 2025.12.19 it prints (all pass; the lowest is the dark accent on the sidebar's grey):

```text
light color-brand-primary #0a4bff on color-background-primary #fff: 6.06:1 ok
light color-brand-primary #0a4bff on color-background-secondary #f8f9fb: 5.76:1 ok
light color-brand-content #2757dd on color-background-primary #fff: 6.01:1 ok
light color-brand-content #2757dd on color-background-secondary #f8f9fb: 5.71:1 ok
dark  color-brand-primary #3d94ff on color-background-primary #131416: 6.04:1 ok
dark  color-brand-primary #3d94ff on color-background-secondary #1a1c1e: 5.60:1 ok
dark  color-brand-content #5ca5ff on color-background-primary #131416: 7.27:1 ok
dark  color-brand-content #5ca5ff on color-background-secondary #1a1c1e: 6.74:1 ok
```

Run it again after any change to the theme. For a single pair, such as a button's text on its fill, use
`python <folder>/contrast.py pair "#ffffff" "#0a4bff"`.

## 5. Measure text over an image or gradient

The ratio that matters is the text colour against the lightest (for light text) or darkest (for dark text) part of
the background behind it. Measure the background with the text hidden, in each colour scheme:

1. Write a copy of the built page with the text you measure hidden. Give a CSS selector for it:

   ```bash
   python <folder>/contrast.py hide _build/html/index.html "section > h1, .landing-lead, .landing-secondary-button"
   ```

   It writes `_build/html/index.notext.html`. The hidden elements lose their own background and text shadow too, so
   the measurement errs on the safe side.

2. Take a screenshot of the copy at 1280 px in each scheme, and one of the real page to find the text's position
   (PowerShell, Edge):

   ```powershell
   $edge = 'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
   $page = 'file:///' + ((Resolve-Path _build\html\index.notext.html).Path -replace '\\', '/')
   & $edge --headless --disable-gpu --hide-scrollbars --window-size=1280,1000 --blink-settings=preferredColorScheme=1 --screenshot=$PWD\notext-light.png $page
   & $edge --headless --disable-gpu --hide-scrollbars --window-size=1280,1000 --blink-settings=preferredColorScheme=0 --screenshot=$PWD\notext-dark.png $page
   ```

   Move the PNGs out of the checkout afterwards, and delete `index.notext.html` (the next build doesn't remove it).

3. Open the real page's screenshot, read the pixel box around the text (left, top, right, bottom), and measure the
   text colour against that box of each hidden-text screenshot:

   ```bash
   python <folder>/contrast.py box "#ffffff" notext-light.png 340,255,880,415
   ```

   ```text
   worst 8.78:1 ok; 1% of the box below 10.98:1; median 19.04:1
   ```

   That is the landing page's title and lead on 2026-12-07: white text, and the lightest pixel behind it still gives
   8.78:1. Run the same box on the real screenshot and the glyphs themselves give `worst 1.00:1`; that is why the text
   is hidden first.

The text passes when `worst` passes. If only a few pixels fail (`worst` low, the 1 % figure well above 4.5), look at
where they are: a bright speck behind a letter is a real problem for a reader with low vision; a pixel at the edge
of the box may not be.

For text drawn into a figure or a movie frame, measure the colours in the script that drew it with `pair`. The
movies' burned-in captions are black on a white band (21:1), which is the pattern to follow: text on its own solid
background, never straight on tissue.

## 6. Check by eye

Some cases no script settles. Look at the page in both schemes (the theme button at the top right cycles through
them) at 1280 px and 768 px:

- Text over an image where the image changes with the window width (`object-fit: cover` crops it differently).
- Hover and keyboard-focus states: press Tab through the links and buttons; each focused item needs a visible
  outline against the colour behind it.
- Text inside figures at the size it is shown, not at the size of the file.

## 7. Fix it

| What failed | Fix |
|---|---|
| A theme colour | Set it in `light_css_variables` or `dark_css_variables` of `html_theme_options` in `source/conf.py`, then measure it with `contrast.py pair` (step 4). |
| A colour in `site.css` that fails in one scheme | Use furo's variables (`--color-foreground-primary`, `--color-background-primary`, `--color-brand-content`) instead of a fixed colour. |
| Text over an image | Darken (or lighten) the gradient behind the text, or move the text off the image. Give the element a `background-color` with `background-clip: text` equal to the real backdrop (as `site.css` does for the hero), so later automatic runs measure it too. |
| Text in a figure or movie | Change the script that draws it, and replace the file ([Add or replace a scripted figure on this site](add-or-replace-a-scripted-figure-on-this-site.md)). |

## Troubleshooting

| Message | Cause | Fix |
|---|---|---|
| `Error: net::ERR_CONNECTION_REFUSED at http://127.0.0.1:8000/...` | The server from step 1 is not running. | Start it in another shell. |
| `FileNotFoundError: [Errno 2] No such file or directory: '_build/html/_static/styles/furo.css'` | `contrast.py theme` was not run from the checkout, or the site isn't built. | Run it from the repository's top folder after a build. |
| `ModuleNotFoundError: No module named 'PIL'` | `box` needs Pillow. | `pip install pillow`. |
| The screenshot is blank or the PNG doesn't appear | Edge has not finished, or the path has a typo. | Wait a few seconds and look again; check the `file:///` path opens in a browser. |
| `worst 1.00:1 FAILS` on a screenshot | The text itself is inside the box. | Use the hidden-text copy (step 5.1). |
