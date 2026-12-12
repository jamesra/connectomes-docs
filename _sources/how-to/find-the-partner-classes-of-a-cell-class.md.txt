---
page-kind: how-to
sources:
  - connectomes-docs:media/scripts/partner_classes.py
  - connectomes-docs:media/scripts/compare_cell_class.py
  - "Viking:Servers/AnnotationDatabase/dbo/Stored Procedures/SelectNetworkStructureLinks.sql"
  - "Viking:Servers/ConnectomeODataV4/Controllers/NetworkHops.cs"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Structures labelled CBb6, their children, NetworkLinks(IDs=[...],Hops=0), StructureTypes; 2026-12-06)"
---

# Find the partner classes of a cell class

List which labelled cell classes one RC1 class connects to, by contact type and direction: for example, which
classes receive CBb6 ribbon synapses, which classes synapse onto CBb6, and which make gap junctions with it. The
script reads the public OData service; no account and no Viking.

For one cell, [Analyse cell 180's connections in Python](../tutorials/analyze-a-cell-network.md) does the same by
hand. This page does it for every cell of a class at once.

## List the partner classes

1. Install the packages:

   % check: run
   ```console
   python -m pip install requests pandas
   ```

2. Download {download}`partner_classes.py <../../media/scripts/partner_classes.py>` and
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` (it holds the shared query code)
   into one folder, and open a terminal there.
3. Run it with the class label:

   % check: run
   ```console
   python partner_classes.py --label CBb6 --top 5 --out .
   ```

   It takes seconds. It prints two tables and writes `rc1_CBb6_partner_links.csv` (one row per link) and
   `rc1_CBb6_partner_classes.csv` (every partner label, not only the top 5).

Any label works; the labels and how many cells carry each are under "Find cells" in
[Query annotations with OData](query-annotations-with-odata.md).

## Read the first table: how much is linked

One row per child structure type on the class's cells: how many there are, and how many have at least one
{term}`structure link` to another structure. Only the linked ones have a known partner, and everything in the second
table rests on them. A low `Linked %` means the partner table describes a sample, and maybe not a random one: the
partners someone chose to trace.

## Read the second table: partner classes

| Column | Means |
|---|---|
| `Contact` | The child structure type on the class's side: `Ribbon Synapse`, `Conventional` and `BC Conventional Synapse` are its outputs, `Postsynapse` its inputs, `Gap Junction` electrical contacts. |
| `Direction` | `out`: the link starts on the class's side (presynaptic). `in`: it ends there. `both`: the link has no direction (gap junctions, adherens junctions, touches). |
| `PartnerLabel` | The label of the cell on the other side. `(no label)` is a cell nobody classified; `NULL` is a label someone typed. |
| `Links` | Links of that kind. A link between two cells of the class is counted once from each side. |
| `Partner cells` | Different partner cells. Many links to few cells is a different circuit from few links each to many cells. |
| `Class cells` | Cells of the class that have at least one such link: whether the connection is typical of the class or comes from one well-traced cell. |
| `Same-cell links` | Links whose two ends are on the same cell. Check these in Viking before you count them as contacts between cells. |

A link records that someone traced a contact between two structures. It does not show whether a synapse excites or inhibits,
how strong it is, or whether a contact that nobody traced exists; a partner class missing here is untraced, not proven absent.

Read `(no label)` and the broad labels (`AC`, `GC`, `CB`) as "partner traced, class not decided". Narrow labels are
annotator judgements; [Which labels to trust](../explanation/which-labels-to-trust.md) says how to weigh them.

## Use the links in Python

The link table has one row per link with both cells and both child structures, for your own grouping. Start
`python` in the folder and paste:

% check: run
```python
from partner_classes import partner_links, partner_classes

links, children = partner_links("CBb6")
outputs = links[(links["Contact"] == "Ribbon Synapse") & (links["Direction"] == "out")]
per_cell = outputs.groupby(["Cell", "PartnerLabel"]).size().unstack(fill_value=0)
print(per_cell.iloc[:, :8])
```

`per_cell` has one row per CBb6 cell and one column per partner label: how many of the cell's ribbon links reach a
cell of that label. Compare cells only after checking how far each was traced
([Compare the cells of one class](../tutorials/compare-cells-of-one-class.md)).

## How it works

% check: skip shown for reading; the same code runs from the downloaded script
```{literalinclude} ../../media/scripts/partner_classes.py
:language: python
:start-after: "# [links]"
:end-before: "# [/links]"
```

`NetworkLinks(IDs=[...],Hops=0)` returns every link whose source or target is a child of the cells named. The IDs go
in the address path, which the server limits to 260 characters per segment, so the script sends them in short
chunks; partner structures are then looked up by `ID in (...)`, about 100 at a time, under the server's query-string
limit.

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `400` with `Bad Request - Invalid URL` from your own `NetworkLinks` call | More than about 260 characters of IDs in `IDs=[...]` | Send the IDs in chunks (the script's `chunks(ids, max_chars=NETWORK_CHARS)`) |
| `ModuleNotFoundError: No module named 'compare_cell_class'` | The shared script is not in the folder | Download `compare_cell_class.py` next to `partner_classes.py` |
| Empty tables | No cell carries that label exactly (labels are case-sensitive and can contain spaces, e.g. `GAC Aii`) | Check the label list in [Query annotations with OData](query-annotations-with-odata.md) |
| A partner label you expected is missing | Its contacts are not linked, or its cells carry a broader label | Look at the unlinked share in the first table; search the partner class's own partners from the other side |
