---
page-kind: how-to
sources:
  - connectomes-docs:CLAUDE.md (Screens: desktop 1280 to 1920 px must look fantastic, iPad 768 and 1024 second, phone 420 only error-free)
  - connectomes-docs:.cursor/skills/docs-improve-loop/gates.md (Readable gate: widths, the headless Edge command, the 420 px iframe wrapper)
  - connectomes-docs:source/_static/site.css (inline code in tables may wrap anywhere)
  - "furo theme (built site): .content has overflow-x auto; tables sit in .table-wrapper; the menus are the __navigation and __toc check boxes"
  - "Checked 2026-12-07: the screenshot loop and the Console check below run on the built pages named in Results, with Edge on Windows 11"
---

# Check a page at phone and iPad width

Screenshot a built page at phone, iPad and desktop widths, and measure the phone width for the errors the site must
not have: content past the right edge, cut-off content and menus that don't open.

## The rule

| Width | Stands for | The page must |
|---|---|---|
| 1280 and 1920 px | Desktop, most readers | Look fantastic: diagrams, figures and tables read at a glance. |
| 768 and 1024 px | iPad, portrait and landscape | Read well: text in diagrams and figures at least body size at 768 px. |
| 420 px | Phone | Have no errors (below). It need not be comfortable to read. |

### What counts as an error at 420 px

| Error | What you see |
|---|---|
| Content past the right edge | Text, a figure or a diagram runs off the screen, and the whole text column scrolls sideways to reach it. |
| Cut-off content | Part of a block is hidden and no scroll bar reaches it (a box with `overflow: hidden`, a fixed-width raw-HTML block). |
| A cut-off table | A table's last columns can't be reached. |
| A broken menu | The ☰ button doesn't open the site menu, or the menu covers links it can't scroll to. |

A wide table that **scrolls inside its own box** is not an error: the site puts every table in a scrolling box. A
code block that scrolls is not an error either.

## Steps

1. **Build the site**, as in [Add or change a page on this site](contribute-to-this-site.md):

   ```bash
   python -m sphinx -W --keep-going -b html source _build/html
   ```

2. **Screenshot the page at every width.** Run this in PowerShell from the repository root; set `$page` to the page's
   path below `_build\html`:

   ```powershell
   $edge = 'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
   $html = (Resolve-Path _build\html).Path
   $page = 'how-to/measure-soma-size-per-class.html'
   $name = [IO.Path]::GetFileNameWithoutExtension($page)
   foreach ($w in 420, 768, 1024, 1280, 1920) {
       $png = "$PWD\$name-$w.png"
       Remove-Item $png -ErrorAction Ignore
       $frame = "<!DOCTYPE html><body style='margin:0;background:#888'><iframe src='$page' width='$w' height='1400' style='border:0'></iframe>"
       Set-Content -Encoding utf8 "$html\_width-$w.html" $frame
       & $edge --headless=new --disable-gpu --hide-scrollbars --virtual-time-budget=8000 "--window-size=$($w + 40),1400" "--screenshot=$png" "file:///$html/_width-$w.html"
       $t = 0; while (-not (Test-Path $png) -and $t -lt 60) { $t++; [Threading.Thread]::Sleep(1000) }
       Remove-Item "$html\_width-$w.html"
   }
   ```

   Each width's page is shown in an `<iframe>` of exactly that width, inside a window 40 px wider: headless Edge
   clips the right edge of a narrow window itself, which would look like an error that isn't there. The `while` loop
   waits because `msedge.exe` returns before the browser has written the file. The screenshots show the top
   1400 px of the page; the grey strip at the right is the wrapper, not the page.

3. **Look at the screenshots.** At 1280 and 1920, check that the page looks finished; at 768 and 1024, that diagram
   and figure text is readable. At 420, a table whose right side ends at the screen edge may be cut off or may
   scroll: the screenshot hides scroll bars, so it can't tell you. Step 4 can.

4. **Measure the page at 420 px.** Open the built page in Edge, press F12, then Ctrl+Shift+M (device toolbar), and
   set the width to 420. Paste this into the Console and press Enter:

   % check: skip runs in a browser's developer console, not in Python or a shell
   ```javascript
   (() => {
     const vw = document.documentElement.clientWidth, found = [];
     const scrolls = el => {
       for (; el && el.tagName !== 'ARTICLE'; el = el.parentElement)
         if (['auto', 'scroll'].includes(getComputedStyle(el).overflowX)) return true;
       return false;
     };
     for (const el of document.querySelectorAll('article *')) {
       const r = el.getBoundingClientRect(), o = getComputedStyle(el).overflowX;
       if (r.width && r.right > vw + 1 && !scrolls(el)) found.push(['past the right edge', el]);
       if (['hidden', 'clip'].includes(o) && el.scrollWidth > el.clientWidth + 1) found.push(['cut off', el]);
     }
     const wide = [...document.querySelectorAll('article .table-wrapper')].filter(t => t.scrollWidth > t.clientWidth + 1);
     return {width: vw, errors: found, tablesThatScroll: wide.length};
   })()
   ```

   `errors` must be empty. Each entry names the error and the element; hover over it in the Console to highlight it
   on the page. `tablesThatScroll` counts tables that scroll in their own box, which is allowed. An element inside a
   scrolling box of the page (a table, a code block) is not reported; anything wider than the column outside such a
   box is, because the theme then scrolls the whole text column sideways.

5. **Open both menus at 420 px.** Still in the device toolbar, click ☰ at the top left: the site menu must slide in,
   scroll to its last entry, and close again with a click outside it. Then click the icon at the top right: the "On
   this page" list must open and its links jump to their headings.

6. **Fix and repeat** (Fixes, below), then rebuild and run steps 2 to 5 again for the widths you changed something
   for.

## Results on three pages

Measured on 2026-12-07 on a build of `main`: the screenshots of step 2, the Console check of step 4, and each menu's
drawer opened as in step 5 and its position measured, at every width:

| Page | Has | 420 px | 768 to 1920 px |
|---|---|---|---|
| [Measure soma size per class](measure-soma-size-per-class.md) | A dot plot, wide tables | No errors; one table scrolls in its box; both menus open | No errors; no table scrolls |
| [Ports and remote access](../reference/ports-and-remote-access.md) | A five-column port table | No errors; the port table scrolls in its box (its right columns end at the screen edge in the screenshot); both menus open | No errors; no table scrolls |
| [Containers](../explanation/architecture/containers.md) | Mermaid diagrams, a host table | No errors; one table scrolls in its box; both menus open | No errors; diagrams drawn top to bottom fill the column with readable labels at 768 |

At 768 px the site menu is behind ☰ as on a phone; from 1024 px the sidebar is always shown.

## Fixes

| What the check finds | Cause | Fix |
|---|---|---|
| `past the right edge` on an `IMG` or `VIDEO` | A raw-HTML element with a fixed `width` and no CSS limit | Add `style="width:100%;height:auto"`, as the site's `<video>` blocks do. |
| `past the right edge` on a `DIV` in a `{raw} html` block | A fixed width in px | Use `max-width: 100%` or a width in %. |
| A diagram too small to read at 768 px | It is drawn left to right, so the theme scales it down to fit | Draw it top to bottom with short labels (`flowchart TB`). |
| A table with one very long cell scrolls far | An unbroken path or URL in plain text | Put it in inline code (the site lets inline code in tables wrap anywhere) or shorten it. |
| `cut off` on a box from the theme or an extension | A theme or extension style, not the page | Report it to the site's owner with the page, the width and the element; don't patch `site.css` in a page change. |
| The screenshot is dark | Edge follows the Windows colour scheme | Add `--blink-settings=preferredColorScheme=1` for light; [Check contrast the accessibility check cannot measure](check-contrast-the-accessibility-check-cannot-measure.md) checks both. |
| No screenshot after 60 s | Edge could not open the page (wrong `$page`), or Edge is not at that path | Open `_build\html\<page>` in a browser to check the path; `Test-Path $edge` must print `True`. |
