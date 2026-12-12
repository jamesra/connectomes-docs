---
page-kind: how-to
sources:
  - connectomes-docs:source/conf.py (sphinxcontrib.mermaid; mermaid_init_config with deterministicIds)
  - connectomes-docs:source/_static/site.css (diagram height follows its width; diagrams in the prose measure, 43em; edge-label colours)
  - connectomes-docs:source/_static/mermaid-natural-size.js (each diagram drawn at most its natural width)
  - connectomes-docs:CLAUDE.md (diagrams top to bottom, short labels; screenshots at 768, 1024 and 1280 before publishing)
  - connectomes-docs:.cursor/skills/docs-improve-loop/gates.md (Readable gate: text in a figure at least body size at 768 px)
  - "sphinxcontrib-mermaid 2.1.1 (mermaid_version 11.12.1 from cdn.jsdelivr.net; light or dark Mermaid theme from the page's colour scheme; full-screen button)"
  - "Checked 2026-12-07 on a scratch build of main: every diagram on the site measured at 768 px with the snippet in step 4; a diagram with a syntax error built without a warning; a plain mermaid fence failed -W with the Pygments warning"
---

# Add or change a diagram and check it at every width

Draw a Mermaid diagram on this site that reads at desktop and iPad width, has a name for screen readers, and has no
errors on a phone.

Diagrams on this site are [Mermaid](https://mermaid.js.org/) flowcharts. Sphinx copies the diagram's text into the
page unchanged, and Mermaid draws it in the reader's browser. Two things follow:

- **The build doesn't check a diagram.** `sphinx -W` passes a diagram with a syntax error; you only see the error
  in a browser (step 3).
- **A diagram is drawn at its natural size.** Mermaid draws box text at the body text size, and the site shows each
  diagram no wider than Mermaid drew it, centred in the text column (688 px wide at 768 and 1024 px, narrower on a
  phone). A diagram wider than the column is shrunk to fit, and so is its text. Keep it narrow and tall: that is
  why diagrams here go top to bottom.

Pictures of tissue are not diagrams: they are scripted figures from an example volume
([Add or replace a scripted figure on this site](add-or-replace-a-scripted-figure-on-this-site.md)).

## 1. Write the block

Use the `{mermaid}` directive (with the braces), then `flowchart TB`, then `accTitle` and `accDescr`:

% check: skip a Mermaid block shown as source; the build draws it, there is nothing to run
````markdown
```{mermaid}
flowchart TB
    accTitle: Build a volume
    accDescr: Microscopes send tiles to the lab NAS. nornir-build reads them and writes the volume back. The IIS tile server reads the finished tiles.
    mic["Microscopes"] -->|"tiles"| nas[("Lab NAS<br/>volumes")]
    nas <-->|"SMB"| nb["nornir-build"]
    nas -->|"tiles"| iis["IIS tile<br/>server"]
```
````

It draws this:

```{mermaid}
flowchart TB
    accTitle: Build a volume
    accDescr: Microscopes send tiles to the lab NAS. nornir-build reads them and writes the volume back. The IIS tile server reads the finished tiles.
    mic["Microscopes"] -->|"tiles"| nas[("Lab NAS<br/>volumes")]
    nas <-->|"SMB"| nb["nornir-build"]
    nas -->|"tiles"| iis["IIS tile<br/>server"]
```

| Rule | Why |
|---|---|
| ` ```{mermaid} `, not ` ```mermaid ` | Without the braces it is a code listing, and the build fails: `WARNING: Pygments lexer name 'mermaid' is not known`. |
| `flowchart TB` | Each step goes below the last, so the diagram stays narrow. `LR` puts every box in one row and the text shrinks. |
| Labels of one to three words; `<br/>` to break a longer one | The box is as wide as its longest line. |
| At most three boxes side by side | Three short boxes fit a phone screen, and the text column at full text size (step 4). |
| Labels in quotes: `nas[("Lab NAS<br/>volumes")]`, `-->\|"tiles"\|` | Punctuation such as `.`, `(` and `/` in an unquoted label is a syntax error. |
| Short node ids (`mic`, `nas`) | Only Mermaid reads them. They needn't differ between diagrams on one page: `conf.py` turns on `deterministicIds`, so each diagram gets its own id (`mermaid-0`, `mermaid-1`, ...). |
| No `classDef`, `style` or `%%{init}%%` | Mermaid draws in its light or dark theme to match the page; a fixed colour or theme reads in only one of them. `site.css` already sets the edge-label colours. |
| `accTitle` (a few words) and `accDescr` (the flow in one or two sentences) | They become the SVG's name and description for screen readers ([Check a page with the keyboard and a screen reader](check-a-page-with-the-keyboard-and-a-screen-reader.md)). With more than about six boxes, also write the flow as a numbered list under the diagram. |

## 2. Build the page

```bash
python -m sphinx -E -W --keep-going -b html source _build/html
```

For a quicker loop while you draw, use `sphinx-autobuild`
([Preview the site locally while you edit](preview-the-site-locally-while-you-edit.md)). Mermaid is loaded from
`cdn.jsdelivr.net`, so the browser needs the internet to draw the diagram, even from a local build.

## 3. Look for a syntax error

Open the built page in a browser. A diagram with a syntax error is replaced by a box that says **Syntax error in
text** and the Mermaid version. Press F12: the Console shows Mermaid's parse error with the line it could not read. Fix it
and rebuild.

## 4. Measure the text size at 768 px

Open the built page in Edge, press F12, then Ctrl+Shift+M (device toolbar), and set the width to 768. Paste this into
the Console and press Enter:

% check: skip runs in a browser's developer console, not in Python or a shell
```javascript
(() => [...document.querySelectorAll('pre.mermaid > svg')].map(svg => {
  const shown = svg.getBoundingClientRect().width, natural = svg.viewBox.baseVal.width;
  const label = svg.querySelector('.nodeLabel') || svg.querySelector('text');
  const font = label ? parseFloat(getComputedStyle(label).fontSize) : 16;
  return {id: svg.id, title: svg.querySelector('title')?.textContent || '(no accTitle)',
          naturalWidth: Math.round(natural), shownWidth: Math.round(shown),
          labelPx: +(font * shown / natural).toFixed(1)};
}))()
```

One line per diagram:

| Field | Meaning | Must be |
|---|---|---|
| `title` | The `accTitle` | Not `(no accTitle)` |
| `naturalWidth` | How wide Mermaid drew the diagram, in px | 688 or less (the text column at 768 px) |
| `shownWidth` | How wide it is on the page, in px | The same as `naturalWidth` at 768 px and wider |
| `labelPx` | The size the box text is shown at, in px | 16 (the body text size) |

`labelPx` is 16 × `shownWidth` / `naturalWidth`. It is 16 when the diagram fits the column. Under 16, the diagram
was wider than the column and was shrunk: make it narrower (Fixes, below).

## 5. Screenshot it at every width

Run step 2 of [Check a page at phone and iPad width](check-a-page-at-phone-and-ipad-width.md) for your page, with
its `foreach` line changed to the widths of the diagram rule: `foreach ($w in 420, 768, 1024, 1280) {`. That
page's loop puts each width in an `<iframe>` (headless Edge clips a narrow window's right edge itself) and waits
for the file. Its `--virtual-time-budget=8000` gives Mermaid time to draw; a screenshot that shows the diagram's source text
instead of boxes was taken before Mermaid ran, or without the internet. Then look:

| Width | Check |
|---|---|
| 1280 and 1024 | The diagram is centred in the text column, every label is whole, and the arrows don't cross labels. |
| 768 | The same diagram at the same size: the text reads like the body text. |
| 420 | The diagram fits the screen with no sideways scroll; its text may be small. Run that page's step 4 for overflow. |

To check the dark theme, add `--blink-settings=preferredColorScheme=0` to the `msedge` line and run the loop again:
boxes, labels and arrows must all be visible on the dark background.

## Fixes

| What you see | Cause | Fix |
|---|---|---|
| `WARNING: Pygments lexer name 'mermaid' is not known` | ` ```mermaid ` without braces | Write ` ```{mermaid} `. |
| **Syntax error in text** | A label with punctuation and no quotes, a missing arrow end, or `end` used as a node id | Quote the label; the Console names the line. Rename a node called `end`. |
| `labelPx` under 16 at 768 px | More than three boxes side by side, or long labels | Shorten the labels; put side-by-side boxes one below another; split it into two diagrams with a sentence between them. |
| A wide subgraph | Boxes in a `subgraph` are laid out left to right by default | Add `direction TB` as the subgraph's first line. |
| Boxes all in one row | `flowchart LR` or `graph LR` | Use `flowchart TB`. |
| The diagram is a blank space | The browser could not load Mermaid from `cdn.jsdelivr.net`, or the screenshot was taken too early | Check the internet connection; raise `--virtual-time-budget`. |
| A box or arrow can't be seen in dark mode | A `style` or `classDef` colour | Remove it. |
| A short diagram fills the text column and its text looks very large | The browser did not load `_static/mermaid-natural-size.js` | Rebuild, then reload the page; the Console names the file if it failed. Tell the site's owner (Docs) if it still fails; don't patch it in a page change. |

## Before you push

- `accTitle` and `accDescr` are set, and match what the diagram now shows.
- At 768 px every diagram on the page has `labelPx` of 16 or more.
- The screenshots at 1280, 1024, 768 and 420 px show the diagram drawn, whole, and in the column.
