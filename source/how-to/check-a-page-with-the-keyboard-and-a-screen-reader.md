---
page-kind: how-to
sources:
  - connectomes-docs:source/conf.py (furo theme; sphinxcontrib.mermaid with mermaid_init_config)
  - connectomes-docs:scripts/check_a11y.py (pa11y-ci, WCAG2AA, errors only)
  - connectomes-docs:source/explanation/nornir-tem-pipeline.md (raw-HTML video blocks, figures, one Mermaid diagram)
  - connectomes-docs:source/explanation/architecture/containers.md (three Mermaid diagrams, two tables)
  - connectomes-docs:source/reference/ports-and-remote-access.md (six tables)
  - "Mermaid 11.12.1 (the version this build loads): accTitle and accDescr become the SVG's title and desc, checked in a scratch build"
  - "Checked 2026-12-07 on a full build, Edge 1280 px, keyboard driven by Puppeteer and the accessibility tree read with page.accessibility.snapshot on the three pages above; NVDA was not installed, so no speech was recorded"
  - "Narrator keys: Microsoft support, Appendix B: Narrator keyboard commands and touch gestures"
---

# Check a page with the keyboard and a screen reader

Walk one built page with the keyboard alone, then with NVDA or Narrator, and fix what a reader who can't use a mouse
or can't see the page would miss.

[The site's accessibility check](run-the-sites-accessibility-check-and-read-its-output.md) tests the HTML against
WCAG rules. It doesn't press keys or listen. Do this check when you add a page with a diagram, a movie, a wide table or
raw HTML, and when you change `site.css` or the theme. It takes about ten minutes a page.

## 1. Serve the build

Build the site and serve it as in steps 1 and 2 of [Check contrast the accessibility check cannot
measure](check-contrast-the-accessibility-check-cannot-measure.md), then open your page at
`http://127.0.0.1:8000/<folder>/<page>.html` in Edge or Chrome. Click in the address bar, so that the first Tab
press starts at the top of the page.

## 2. Walk the page with Tab

Press Tab and Shift+Tab only. For each press, check:

| Check | What you should see |
|---|---|
| First press | A **Skip to content** box at the top left (it slides in, about half a second). Enter on it, then Tab, lands on the first link inside the page text. |
| Order | Left menu (logo, search, sections), then the page text top to bottom, then the footer, then the "On this page" list on the right. |
| Focus mark | Every focused link and button has a visible outline. The search box shows only its text cursor (see the table in step 6). |
| Nothing hidden | No Tab press lands on something you can't see. |
| Your raw HTML | A `<video>` takes one stop per control (play, sound, full screen, menu, time bar); other raw HTML must not trap the focus. |

Without the skip link, a keyboard reader presses Tab 40 to 50 times through the left menu before reaching the page
text (measured on the three pages in step 6).

## 3. Turn on a screen reader

On Windows, use one of:

- **Narrator** (built in): Windows logo key + Ctrl + Enter starts and stops it. Its key, written *Narrator* below, is
  Caps Lock or Insert. In Edge it starts in scan mode (Caps Lock + Space switches it).
- **NVDA** (free, from [the NV Access site](https://www.nvaccess.org/)): Ctrl + Alt + N starts it. Its key, written *NVDA* below, is
  Insert. It reads a web page in browse mode (NVDA + Space switches it).

| To | Narrator | NVDA |
|---|---|---|
| Read from here | Narrator + R | NVDA + Down arrow |
| Stop reading | Ctrl | Ctrl |
| Next heading | H (scan mode) | H |
| List headings or links | Narrator + F6, Narrator + F7 | NVDA + F7 |
| Next table | T (scan mode) | T |
| Move by table cell | Ctrl + Alt + arrow keys | Ctrl + Alt + arrow keys |
| Next graphic | (none) | G |

## 4. Listen to the page

1. **Headings.** List them. The page has one top heading, and each level steps down by one: a screen reader user moves
   through a page by its headings.
2. **Figures.** Move to each image. You hear its alt text. It must say what the image shows, the volume and section for
   tissue, and what is marked (see [Write alt text and a text version for a tissue
   figure](write-alt-text-and-a-text-version-for-a-tissue-figure.md)).
3. **Mermaid diagrams.** Move onto the diagram. Without `accTitle`, the diagram has no name, so the reader announces
   at most a graphic, then reads the node and edge labels in the order Mermaid wrote them into the SVG, not in the
   order of the arrows. On the containers page the edge labels "tiles", ".stos", "SMB" come before the names of the
   boxes they join.
4. **Movies.** Move onto each `<video>`. Without an `aria-label` the video has no name: the reader announces a video
   and a "play" button, not which movie it is. Check that a text version follows the movie and says everything it
   shows.
5. **Tables.** Enter each table and move along a row with Ctrl + Alt + Right arrow. Each cell should be announced with
   its column heading (the first row of a Markdown table becomes the heading row).

## 5. Fix what you found

**A Mermaid diagram with no name.** Add `accTitle` and `accDescr` lines after the diagram type. Mermaid writes them
into the SVG's `<title>` and `<desc>`, and the screen reader reads them before the labels:

````markdown
```{mermaid}
flowchart TB
  accTitle: From microscope to Viking
  accDescr: Microscopes send tiles to Nornir, which builds a volume that Viking reads.
  M[Microscope] -->|tiles| N[Nornir]
  N --> V[Viking]
```
````

Keep `accDescr` to the flow in one or two sentences. If a diagram has more than about six boxes, also write its flow
as a short numbered list or a sentence under the diagram, so that the reader can move through it step by step.

**A movie with no name.** Add `aria-label` to the `<video>` tag, naming the movie and pointing to its text version:

```html
<video controls muted playsinline preload="none" width="800" style="width:100%;height:auto"
       aria-label="Movie: how Nornir builds a volume, eight stages. Text version below."
       poster="../_static/figures/nornir-pipeline/nornir-pipeline-still.png">
```

The rest of the movie block, captions and text version are in [Add captions and a still image to a movie on this
site](add-captions-and-a-still-image-to-a-movie-on-this-site.md).

**A table with an empty first header cell, or a header in the first column only.** Give every column a heading in the
first row. A Markdown table can't mark row headings; if the first column names each row, say so in the column's
heading ("Host", "Port").

**A figure whose alt text is too long to listen to.** Shorten it and put the numbers in a text version: see [Write alt
text and a text version for a tissue figure](write-alt-text-and-a-text-version-for-a-tissue-figure.md).

**Anything in the theme or `site.css`** (the skip link, the focus outline, the menu): report it to the docs owner;
don't fix it in your page.

## 6. What three pages gave (2026-12-07)

Measured on a build at 1280 px. "Tab stops before the page text" counts from the top of the page without using the skip
link.

| Page | Tab stops before the page text | Skip link | Mermaid diagrams | Movies | Tables |
|---|---|---|---|---|---|
| [How Nornir builds a volume](../explanation/nornir-tem-pipeline.md) | 51 | Works | 1, with `accTitle` and `accDescr` | 2, each with an `aria-label`; one caption track not marked `default` (its captions are burned into the picture) | none |
| [Architecture: containers](../explanation/architecture/containers.md) | 53 | Works | 3, each with `accTitle` and `accDescr`; without them, edge labels are read before box names | none | 2, headings announced |
| [Ports and remote access](../reference/ports-and-remote-access.md) | 43 | Works | none | none | 6, headings announced |

On all three pages, the search box in the left menu has no focus outline in either colour scheme: only its text cursor
shows that it has focus. At 420 px, the widest table on two of the pages scrolls sideways, and its scroll area can't
take keyboard focus, so a keyboard reader can't scroll it.

## Troubleshooting

| What you see or hear | Cause | Fix |
|---|---|---|
| The first Tab press seems to do nothing | The skip link slides in over the logo; or the focus was inside the page already | Wait half a second; click the address bar and press Tab again. |
| Narrator reads the whole page as one block | Scan mode is off | Caps Lock + Space. |
| NVDA types letters into the page instead of jumping to headings | NVDA is in focus mode (after a click into the search box or a video) | NVDA + Space, or Esc. |
| A diagram is announced with no name and nothing else | The Mermaid SVG had not been drawn when you reached it, or it has no `accTitle` | Reload and wait for the diagram; add `accTitle` and `accDescr` (step 5). |
| The diagram's labels are read in a strange order | Mermaid writes edge labels and nodes in its own order | `accDescr` plus a text version under the diagram (step 5). |
| A `video` is announced but the play button has no name | No `aria-label` on the tag | Step 5. |

Tissue images on this page: RC2 ([Marc et al. 2013](https://pubmed.ncbi.nlm.nih.gov/24016532/)).
