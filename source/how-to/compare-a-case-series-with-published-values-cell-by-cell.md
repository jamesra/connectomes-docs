---
page-kind: how-to
sources:
  - "connectomes-docs:media/scripts/case_series_published.py (PUBLISHED, where, compare; Range and Count columns)"
  - "connectomes-docs:media/scripts/case_series.py (series: Partners, Fewest, Most, OffEdge; MIN_LINKED; memo)"
  - "connectomes-docs:media/scripts/convergence.py (MIN_SECTIONS)"
  - "connectomes-docs:media/scripts/odata_snapshot.py (Snapshot)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (StructureTypes, all Structures ID/ParentID/TypeID/Label, all StructureLinks, StructureSpatialCaches and Locations of the RodBC and GAC Aii cells; 2026-12-07)"
  - "PubMed:1460111 (Strettoi et al. 1992, abstract; doi:10.1002/cne.903250203)"
  - "PubMed:25237297 (Marc et al. 2014, PMC4154443 full text, Large scale partnership mapping; doi:10.3389/fncir.2014.00104)"
  - "PubMed:1955580 (Vaney et al. 1991, abstract; doi:10.1002/cne.903100203)"
  - "PubMed:21311605 (Anderson et al. 2011, PMC3036568 full text: AII cells about 1 mm ventral to the visual streak)"
---

# Compare a case series with published values cell by cell

Put each cell of a case series, with the fewest-to-most range its tracing allows, beside published values for the
same class, and say whether they agree without running a test. The example is rod bipolar (`RodBC`)
{term}`convergence` onto the {term}`AII amacrine cell`s (`GAC Aii`) of RC1. The script reads RC1's public OData
service; no account and no Viking.

[Report a case series of a few well-linked cells](report-a-case-series-of-a-few-well-linked-cells.md) builds the
series and shows why four cells can't carry a test. This page adds the published values.

## 1. Choose the published values

Use a value only when you can quote the sentence it comes from and cite the paper with its PubMed ID or DOI. A
number remembered from a review, or read off a figure, is not a published value.

For each value, write down four things before you look at your cells:

| Record | Why |
|---|---|
| The sentence, word for word | "About nine" is a rounded point; "between 9 and 17" is a range of cells. The wording sets how exact the value is. |
| What was counted | Cells "contacting" an AII cell, cells making a synapse onto it, or linked partners as here. A count of contacts can be larger than a count of synapses. |
| The tissue | Species, retinal location, age. In rabbit the rod bipolar to AII convergence changes with retinal location, so a value from another region is not the same quantity ([Vaney et al. 1991](https://doi.org/10.1002/cne.903100203)). |
| Whether the tissue is your volume | A paper on RC1 itself measured the same cells, often with less tracing. Agreeing with it checks consistency, not biology. |

The script holds two published values for this pathway, both from rabbit:

| Label | Quote | Tissue | Independent of RC1? |
|---|---|---|---|
| Strettoi 1992 | "In ventral, midperipheral retina, about nine rod bipolar cells converge onto a single AII amacrine" ([Strettoi et al. 1992](https://doi.org/10.1002/cne.903250203), PMID 1460111) | Ventral midperipheral retina, serial thin sections | Yes |
| Marc 2014 | "the five AII cells contact between 9 and 17 rod bipolar cells (11.8 ± 3.3 SD, 0.28 coefficient of variation, CV)" ([Marc et al. 2014](https://doi.org/10.3389/fncir.2014.00104), PMID 25237297) | RC1 | No: the same volume |

RC1's AII cells lie about 1 mm ventral to the visual streak ([Anderson et al. 2011](https://pmc.ncbi.nlm.nih.gov/articles/PMC3036568/)),
not in midperipheral retina, so the Strettoi value is from another region of the same species.

To add a value, add a `Published(...)` line to `PUBLISHED` in the script, with its quote, DOI and PubMed ID.

## 2. Install and download

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas matplotlib
   ```

2. Download {download}`case_series_published.py <../../media/scripts/case_series_published.py>`,
   {download}`case_series.py <../../media/scripts/case_series.py>`,
   {download}`odata_snapshot.py <../../media/scripts/odata_snapshot.py>`,
   {download}`convergence.py <../../media/scripts/convergence.py>`,
   {download}`motifs.py <../../media/scripts/motifs.py>`,
   {download}`connectivity_matrix.py <../../media/scripts/connectivity_matrix.py>`,
   {download}`partner_classes.py <../../media/scripts/partner_classes.py>` and
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` into the folder.

## 3. Put each cell beside each value

% check: run
```console
python case_series_published.py --pre RodBC --post "GAC Aii" --out . --figure
```

It takes under a minute. It picks the cells as the case series does (100 sections or more, 90 % or more of the
postsynaptic sites linked; `--min-sections`, `--min-linked`), and `--snapshot <folder>` reads a saved snapshot
instead of the service
([Deposit a snapshot with the methods table](deposit-a-snapshot-with-the-methods-table-for-a-fully-offline-rebuild.md)).

It writes `rc1_published_RodBC_GACAii.csv`, one row per cell and published value. `Partners`, `Fewest`, `Most` and
`OffEdge` are the case series' columns. The new ones:

| Column | Holds |
|---|---|
| `Source`, `Published` | The published value: a point (`9`) or a range (`9-17`). |
| `Range` | Where the cell's `Fewest` to `Most` range lies against it: `includes` (they overlap), `above` or `below` (no overlap). |
| `Count` | The same for `Partners` alone. |
| `Same volume` | `True` when the paper measured RC1 itself. |

It also prints one line per published value, for example
`Strettoi 1992 (rabbit, independent tissue): 0 of 4 cells' ranges include it, 4 above, 0 below`.

On 2026-12-07:

| Cell | Partners | Fewest to most | Strettoi 1992 (9) | Marc 2014 (9 to 17, RC1) |
|---|---|---|---|---|
| 514 | 17 | 17 to 19 | above | includes |
| 3679 | 14 | 12 to 15 | above | includes |
| 410 | 12 | 11 to 24 | above | includes |
| 2610 | 10 | 10 to 10 | above | includes |

```{figure} ../_static/figures/case-series-published/rc1_published_RodBC_GACAii_cells.png
:alt: Dot plot of rod bipolar cells converging on each AII cell, x axis 0 to 25. Top, two published values in black: a bar and a diamond. Below, one row per RC1 AII cell: a blue dot for linked partners, a grey line from the fewest to the most the count could be. A dashed line from the diamond lies left of every cell's line; a hatched band from the bar covers every cell's dot.
:width: 90%

Rod bipolar convergence onto the four best-linked RC1 AII cells (dot: linked partners; line: the fewest to the most
the count could be), 2026-12-07, below two published values: a point from another region of rabbit retina (diamond,
dashed line) and a range from five RC1 AII cells (bar, hatched band). From
`case_series_published.py --pre RodBC --post "GAC Aii" --figure`.
```

Text version: the published values are Marc 2014, rabbit RC1, a bar from 9 to 17, and Strettoi 1992, rabbit, a diamond at 9. Cell 514: dot at 17, line 17 to 19. Cell 3679: dot at 14, line 12 to 15. Cell 410 (2 off the edge): dot at 12, line 11 to 24. Cell 2610: dot at 10.

## 4. Judge agreement without a test

With four cells no test can reach p < 0.05
([Report a case series](report-a-case-series-of-a-few-well-linked-cells.md)). Read each cell instead:

1. **A cell agrees with a value when its range includes it.** The range is what tracing alone could still make of
   the count, so a value inside it is not contradicted by that cell.
2. **A cell disagrees when its whole range lies on one side.** No finishing of the tracing can bring that cell to
   the value; a difference in tissue, method or definition must explain it.
3. **Count the cells, and name them.** "All four cells lie above" is a finding each cell supports alone. "Three of
   four include it" says which cell does not; look at that cell in Viking before you write anything.
4. **Weigh independence.** Agreement with a paper on the same volume says the current tracing is consistent with the
   earlier one. Only an independent tissue can support a biological agreement.
5. **Compare like with like.** For a published range of cells, compare ranges; don't turn a mean and SD from five
   cells into an interval and test against it. For a rounded point ("about nine"), treat the rounding as the value's
   precision: 10 is not clearly different from "about nine".

For the RC1 example:

- **Strettoi 1992:** every cell's range lies above it. Cells 2610 (10) and 410 (fewest 11) sit within two of
  "about nine"; cells 3679 (fewest 12) and 514 (fewest 17) lie clearly above. The tissues differ in region, and the
  quantity differs (cells converging in reconstructions from serial thin sections, against linked partners here), so report it as a
  difference with those reasons, not as a disagreement of biology.
- **Marc 2014:** every cell's range overlaps 9 to 17. It is the same volume, so this shows the current tracing still
  fits the earlier count; it is not a second measurement.

A results sentence:

> In RC1, four AII amacrine cells with 97 % or more of their postsynaptic sites linked each received linked ribbon
> synapses from 10 to 17 rod bipolar cells; allowing for fragments, unlabelled partners and unlinked sites, each
> count lies between 10 and 24 (Table S2). Every cell's range lies above the nine rod bipolar cells per AII
> cell reported for ventral midperipheral rabbit retina (Strettoi et al. 1992); RC1 lies about 1 mm ventral to the
> visual streak (Anderson et al. 2011), and convergence in rabbit varies with retinal location (Vaney et al. 1991).
> No statistical test was applied.

## Read it with care

- **The cells are the best-linked ones**, not a sample of the class
  ([Statistics across cells and tracing bias](../explanation/statistics-across-cells-and-tracing-bias.md)).
- **`Most` is loose by design**: it counts every unlabelled partner and unlinked site as a possible rod bipolar cell.
  A published value inside a wide range (cell 410) is weak agreement; the `Count` column says whether the count
  itself matches.
- **Linking rule:** the case series picks cells by the share of all their inputs that are linked. A rule that counts
  only the possible rod bipolar inputs is stricter and drops cell 410
  ([Use the rod bipolar share of AII inputs as the linking rule](use-the-rod-bipolar-share-of-aii-inputs-as-the-linking-rule-for-convergence.md)).
- **Mouse values are not the same quantity.** Mouse AII cells and rod bipolar terminals are much smaller, so the
  counts differ for reasons of size alone (Marc et al. 2014 discuss this).
- **Counts don't use volume positions**, so RC1's stale positions
  ({ref}`RC1 volume positions <rc1-volume-positions-stale>`) don't affect this example.

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `case_series_published.py: error: no published value for RodBC -> GAC AII in PUBLISHED; add one with its citation` | No published value for that pathway, or a label typed differently | Add a `Published(...)` line with its quote, DOI and PubMed ID; labels are case- and space-sensitive |
| `case_series_published.py: error: no GAC Aii cell spans 100 sections with 90 % linked` | No cell passes the rule | Lower `--min-linked` and say so, or report that no cell is linked well enough yet |
| `ModuleNotFoundError: No module named 'case_series'` (or another script) | A script is missing from the folder | Download every script in step 2 |
| `KeyError: 'query not in snapshot ...'` | `--snapshot` points at a snapshot recorded for other classes | Record a snapshot for these classes ([Deposit a snapshot with the methods table](deposit-a-snapshot-with-the-methods-table-for-a-fully-offline-rebuild.md)) |
| The cells or numbers differ from this page | Annotators have traced and linked more since 2026-12-07 | Nothing: the script reads the current data |
