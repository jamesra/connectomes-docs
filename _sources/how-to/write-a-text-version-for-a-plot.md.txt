---
page-kind: how-to
sources:
  - connectomes-docs:media/scripts/soma_size.py (writes rc1_<label>_soma.csv with Keep and Reason; draw() makes the dot plot)
  - connectomes-docs:source/how-to/measure-soma-size-per-class.md (the figure, its alt text and the table after it)
  - connectomes-docs:source/how-to/write-alt-text-and-a-text-version-for-a-tissue-figure.md (alt text parts and length)
  - connectomes-docs:source/how-to/add-or-replace-a-scripted-figure-on-this-site.md (figure directive and its alt text)
  - connectomes-docs:.cursor/skills/docs-improve-loop/gates.md (accessible gate)
  - "Checked 2026-12-07: soma_size.py --label \"GAC Aii\" --label \"yAC Ai\" --label GAC run on RC1 OData; the snippet below rebuilt the page's table from its CSV files, same numbers"
---

# Write a text version for a plot

Put the numbers a plot shows into a table next to it, generated from the same data the figure script drew, so that a
reader who can't see the plot, or wants to quote a value, gets every number.

A plot's alt text can say what is plotted against what and the shape that matters, but a screen reader can't move
through numbers in alt text, and a sighted reader can't read an exact median off a dot plot. What alt text holds, and
how long it should be, is on [Write alt text and a text version for a tissue
figure](write-alt-text-and-a-text-version-for-a-tissue-figure.md). This page is about the table.

## When a table beats prose

| The plot shows | Write |
|---|---|
| One trend or shape ("density falls with depth") and no value a reader would quote | A sentence in the alt text; no text version. |
| Values per group: medians, counts, a value per class or per cell | A table, one row per group, one column per value. |
| Many points (one per cell) | A table of the summary the plot marks (median, quartiles, counts); link the script's CSV for the points. |
| A movie or an animation | A paragraph starting "Text version:" ([Add captions and a still image to a movie on this site](add-captions-and-a-still-image-to-a-movie-on-this-site.md)). |

A table wins for numbers because a screen reader reads it cell by cell with its row and column headers, and every
reader can compare two rows without scanning a sentence.

## Steps

1. **List what the plot encodes.** Each group on an axis or in the legend is a row; each value the plot marks (a bar,
   a median line, a count in a label) is a column. Add the counts that tell how much data each value rests on.
2. **Take the numbers from the script's own output,** from the same run that drew the figure, never by reading them
   off the plot. Most scripts in `media/scripts/` write a CSV next to the figure; build the table from it with a few
   lines of Python (example below), and paste the printed Markdown into the page.
3. **Put the table straight after the figure,** after its caption, with a lead-in line that names the volume and the
   date of the data. When the table only restates the figure, start that line "Text version:".
4. **Shorten the alt text.** Keep what is plotted against what, the encoding (filled or hollow, line style) and the
   shape; end it with "Values in the table below." This is the `:alt:` of the figure on the page; the manifest holds no alt text.
5. **Units in the header or in every cell,** written the same way as the axis label (`µm`, `µm²`). Round to the
   precision the data support, the same as any number quoted in the paragraph next to it.
6. **Build and look at the table at 420 px.** A table wider than the column scrolls sideways; it must not push the
   page wider ([Check a page at phone and iPad width](check-a-page-at-phone-and-ipad-width.md)).

## Example: soma diameter per class

[Measure soma size per class](measure-soma-size-per-class.md) shows a dot plot of soma diameter per cell
for three RC1 classes, kept cells filled and cut ones hollow, with a black bar at each class's median. The plot
encodes, per class: how many cells were kept or left out, and the median diameter of the kept ones. The table after
the figure gives exactly those.

1. Run the figure script; it writes one CSV per class next to the figure:

   ```bash
   python soma_size.py --label "GAC Aii" --label "yAC Ai" --label GAC --out . --figure
   ```

2. In the same folder, build the table from the CSV files:

   % check: skip reads the CSV files soma_size.py writes from RC1; run step 1 first (the soma page's steps download the scripts)
   ```python
   from pathlib import Path
   import pandas as pd

   rows = ["| Class | Kept | Cut by an end | Cut by the edge | No soma | Kept diameter, median (quartiles) |",
           "|---|---|---|---|---|---|"]
   for label in ["GAC Aii", "yAC Ai", "GAC"]:
       cells = pd.read_csv(f"rc1_{label.replace(' ', '_')}_soma.csv")
       n = cells["Reason"].fillna("").value_counts()
       d = cells.loc[cells["Keep"], "Diameter_um"]
       rows.append(f"| `{label}` | {n.get('', 0)} | {n.get('soma cut by the first or last section', 0)} "
                   f"| {n.get('soma cut by the lateral edge', 0)} | {n.get('no soma traced', 0)} "
                   f"| {d.median():.2f} µm ({d.quantile(0.25):.2f} to {d.quantile(0.75):.2f}) |")
   Path("soma_table.md").write_text("\n".join(rows) + "\n", encoding="utf-8")
   ```

3. Paste `soma_table.md` under the figure. On 2026-12-07 it gave the same numbers as the page's table:

   | Class | Kept | Cut by an end | Cut by the edge | No soma | Kept diameter, median (quartiles) |
   |---|---|---|---|---|---|
   | `GAC Aii` | 26 | 12 | 1 | 35 | 9.05 µm (8.51 to 9.76) |
   | `yAC Ai` | 7 | 8 | 1 | 134 | 10.26 µm (9.32 to 10.34) |
   | `GAC` | 43 | 72 | 1 | 39 | 8.06 µm (7.54 to 8.89) |

The `Reason` column is empty for a kept cell, so pandas reads it as missing; `fillna("")` turns it back into the
empty string the script wrote. The cut cells in the figure are the two "Cut" columns added together (GAC: 72 + 1 = 73
hollow squares).

## Troubleshooting

| Problem | Cause | Fix |
|---|---|---|
| `µm` prints as `�m` or `Âµm` | The Windows console or the file used another encoding. | Write the table to a file with `encoding="utf-8"`, as above, and paste from the file. |
| The table and the figure disagree | They came from different runs; annotators traced in between. | Run the script once with `--figure` and build the table from that run's CSV; give that date on the page. |
| `KeyError: 'Keep'` | The CSV is from another script. | Read the file the figure script names in its docstring (here `rc1_<label>_soma.csv`). |
| Kept is right but every cut count is 0 | The `_soma_kept.csv` file was read; it holds the kept cells only. | Read `rc1_<label>_soma.csv`. |
| A median is `nan` | No cell of that class was kept. | Write "none kept" in the cell and say why in the paragraph. |
| The table pushes the page wider on a phone | A cell holds a long unbroken string. | Shorten the header; the site lets inline code in tables wrap. |
