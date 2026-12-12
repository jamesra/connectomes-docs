---
page-kind: how-to
sources:
  - connectomes-docs:scripts/check_a11y.py (pa11y-ci, WCAG2AA, legacy pages under reference/viking/, errors only, exit code)
  - connectomes-docs:.github/workflows/site.yml (the check after the build, Node 22)
  - connectomes-docs:.cursor/skills/docs-improve-loop/gates.md (gate 8 Accessible)
  - connectomes-docs:source/_ext/pagekind.py (an image without alt text stops the build)
  - connectomes-docs:source/_static/site.css (the landing hero's backdrop colour for the contrast checker)
  - "pa11y-ci and HTML_CodeSniffer WCAG2AA messages, from runs on 2026-12-07: the full built site, and a scratch copy of one page with faults added on purpose"
---

# Run the site's accessibility check and read its output

Run the WCAG 2 AA check on a built copy of this site, read what each line of its output means, and find the fix.

`scripts/check_a11y.py` serves the built HTML on a local port and runs
[pa11y-ci](https://github.com/pa11y/pa11y-ci) on every page, with the WCAG 2 AA rules of HTML_CodeSniffer. The site's
build on GitHub runs the same check after Sphinx (`.github/workflows/site.yml`); any error on a page of this site
fails the build and nothing is published. It catches problems a sighted mouse user never sees: a figure a screen
reader can't describe, text too faint to read, a link with nothing to announce. Colours inside figures are a
separate check: [Check a figure for colour-blind readers](check-a-figure-for-colour-blind-readers.md).

## 1. Build the site

Follow step 1 of [Add or change a page on this site](contribute-to-this-site.md), so that `_build/html` holds a
fresh build with the figures fetched.

## 2. Run the check

You need [Node](https://nodejs.org/) (the build on GitHub uses Node 22). The first run downloads pa11y-ci and a
headless Chrome through `npx`.

```bash
python scripts/check_a11y.py _build/html
```

It takes several minutes for the whole site (about 9 minutes for some 400 pages on 2026-12-07); it prints nothing
until each group is done. To use a Chrome or Edge you already have instead of the download, set `PA11Y_CHROME` to
its executable first.

## 3. Read the summary

The last two lines count the errors in each group:

```text
[umbrella] 356 pages, 0 errors
[legacy] 57 pages, 0 errors (reported, not failing)
```

- **umbrella**: the pages written on this site. Any error here makes the script exit 1, and the build on GitHub
  fails.
- **legacy**: the Viking pages under `reference/viking/`, copied from the Viking repository at each build. Their
  errors are listed and counted but don't fail the run; fix them in the Viking repository, not here.

The page counts are whatever the build holds that day. Only pa11y's errors are printed: its warnings and notices are
left out.

## 4. Read each error

Each error is three lines: the page, the rule's code; the message; and a CSS selector for the element.

```text
how-to/check-a-figure-for-colour-blind-readers.html: WCAG2AA.Principle1.Guideline1_4.1_4_3.G145.Fail
    This element has insufficient contrast at this conformance level. Expected a contrast ratio of at least 3:1, but text in this element has a contrast ratio of 2.85:1. Recommendation:  change text colour to #949494.
    #make-the-sheet > h2 > span
```

The code names the WCAG success criterion (here 1.4.3, contrast) and the technique that failed (G145). The selector
starts at the nearest element with an `id`: `#make-the-sheet` is the section with that heading anchor, so open the
page at `#make-the-sheet` to find it.

## 5. Find the fix

All the examples below are real output. The site itself had no errors on 2026-12-07, so they come from a scratch
copy of one built page with the faults added by hand.

| Code (ending) | Message starts | What a reader loses | Fix |
|---|---|---|---|
| `1_1_1.H37` | `Img element missing an alt attribute.` | A screen reader says nothing, or the file name, for the image. | Give the figure alt text that says what it shows (see the media rules in [Add or replace a scripted figure on this site](add-or-replace-a-scripted-figure-on-this-site.md)). |
| `1_1_1.H30.2` | `Img element is the only content of the link, but is missing alt text.` | A linked image (a figure that opens full size) is announced as a bare link. | The same: alt text on the figure. |
| `1_4_3.G18.Fail` or `1_4_3.G145.Fail` | `This element has insufficient contrast at this conformance level.` | Low-vision readers can't read the text. G18 is normal text (4.5:1), G145 large text (3:1). | Use the colour the message recommends, or a theme colour; change it in `source/_static/site.css`. |
| `4_1_2.H91.A.NoContent` | `Anchor element found with a valid href attribute, but no link content has been supplied.` | A link with nothing to announce. | Put text in the link, or an `aria-label` on it in raw HTML. |
| `4_1_2.H91.InputText.Name` and `1_3_1.F68` | `This textinput element does not have a name available to an accessibility API.` / `This form field should be labelled in some way.` | An input box with no label. Both lines come from one field. | Add a `<label>`, or an `aria-label`, in the raw HTML or template that makes it. |

Faults in Markdown pages are rare: MyST writes the links and headings, and the Sphinx build already stops on an
image without alt text. Most errors come from raw HTML in a page, from `site.css`, or from the theme templates.

## What it doesn't check

- **Contrast it can't measure.** When text sits on a photo, a gradient, or a background set further out,
  HTML_CodeSniffer can't compute the ratio and reports a warning, which the script leaves out. In a test on
  2026-12-07, light grey text (`#bbbbbb`) with no background of its own gave no error; grey text (`#999999`) with
  an explicit white background on the same element did (the G145 example above). Check such text by eye. The landing page's hero text has a backdrop
  colour in `site.css` for this reason.
- **Missing figures.** An image whose file wasn't fetched is not an error: the script's local server logs no
  requests, so its 404 shows nowhere. The Sphinx build warns about it (`image file not readable`).
- **Colours in figures and screenshots.** Use [Check a figure for colour-blind
  readers](check-a-figure-for-colour-blind-readers.md) and [Check a Viking or Pyre screenshot for colour-blind
  readers](check-a-viking-or-pyre-screenshot-for-colour-blind-readers.md).
- **Movies.** Captions and a still image (gate 8 of the docs loop's
  [gates.md](https://github.com/jamesra/connectomes-docs/blob/main/.cursor/skills/docs-improve-loop/gates.md)) are
  checked in review, not by this script.

## Troubleshooting

| Message | Cause | Fix |
|---|---|---|
| `'npx' is not recognized as an internal or external command` (Windows) or `npx: command not found` | Node is not installed or not on `PATH`. | Install Node, open a new shell, run again. |
| `pa11y-ci produced no JSON result`, after the last lines of pa11y's own output | pa11y-ci failed before checking: often Chrome could not start or could not be downloaded. | Read the lines above it; set `PA11Y_CHROME` to an installed Chrome or Edge. |
| `[umbrella] 0 pages, 0 errors` | The folder holds no built pages: the build went somewhere else. | Pass the folder Sphinx wrote, e.g. `_build/html`. |
