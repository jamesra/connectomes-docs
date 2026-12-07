---
page-kind: how-to
sources:
  - "connectomes-docs:media/scripts/gap_junction_children_figures.py (the two strips: volume-oriented views fitted from OData circles, Viking's Auto contrast)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml (no CreateStructureCommandAction or Hotkey for types 253 and 263; G Annotate Gap Junction)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/ParentStructureRule.cs (a child type may go under its parent type or any type above it: Gap Junction or Cell)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/LinkStructureToParentCommand.cs ('Cannot be the parent: ' + refusal)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (StructureTypes 253 Annular Gap Junction and 263 GJ Endo: parent type 28, Notes, Created; every Structure of types 253 and 263 with Notes, parent, Locations (shape, radius, volume position) and StructureLinks; distance from each location to the nearest Gap Junction location on the same cell, same or adjacent section; Structures 123707, 123699, 164651, 164652, 29520, 29542; 2026-12-06)"
  - "Papers:22498714.pdf (Marc et al. 2012: connectomics at 2 nm shows synaptic and gap junction turnover by endocytosis)"
  - "Papers:32332119.pdf (Sigulinsky et al. 2020, J Neurosci: gap junctions confirmed by re-imaging at 0.27 nm/pixel with goniometric tilt)"
  - "PubMed:27230503 (Falk et al. 2016, BMC Cell Biol: internalized gap junction plaques form double-membrane annular gap junction vesicles, degraded by autophagosomal and endo-lysosomal pathways)"
  - "PubMed:23885125 (Fong et al. 2013, Mol Biol Cell: gap junctions are internalized whole by clathrin into one of the two cells as annular gap junctions, also called connexosomes)"
  - "Review site:q000977 (when Annular Gap Junction and when GJ Endo; asked 2026-12-06, open)"
---

# Annotate annular gap junctions and GJ Endo

How to recognise a gap junction that a cell is taking in, and mark it with Viking's two gap-junction child types,
Annular Gap Junction and GJ Endo.

Why it matters: cells remove a {term}`gap junction` by pulling the whole junction, both membranes, into one of the
two cells, where it becomes a closed double-membrane vesicle, the *annular gap junction*, and is broken down
([Falk et al. 2016](https://doi.org/10.1186/s12860-016-0087-7);
[Fong et al. 2013](https://doi.org/10.1091/mbc.E13-02-0111)). RC1's images are fine enough to show this turnover
([Marc et al. 2012](https://pubmed.ncbi.nlm.nih.gov/22498714/)). A junction being taken in no longer couples the two
cells. Marked as a Gap Junction pair, it would add a coupling to every network built from the cells; left unmarked,
the turnover is lost to anyone studying how coupling changes.

How a working gap junction looks is in [Recognise structures in the tissue](../explanation/recognise-structures.md),
"Gap junction"; marking and linking its two halves is in
[Trace a gap-junction partner from start to finish](trace-a-gap-junction-partner-from-start-to-finish.md).

## The two types

Both types sit under **Gap Junction** in the **Structure Types** tab, and neither has a key.

| Type | Code | What RC1 uses it for |
| --- | --- | --- |
| Annular Gap Junction | `AnGJ` | A closed ring in a cell's cytoplasm with a thick, dark, often doubled wall: a gap junction already taken in. Added in 2016; its notes record re-imaging with goniometric tilt ("Annular gap junction id confirmed"). |
| GJ Endo | `GJe` | The type's notes in RC1: "use for scar and bud stages". A bud is junction membrane bulging into one cell as a pocket that is still joined to the cell surface. Added in 2019. |

In RC1 both are marked as a small circle on each section where the profile shows, placed under the **cell** that
holds the profile, and never linked to anything. Most lie within half a micrometre of a gap junction on the same
cell, nearly all on AII amacrine and ON cone bipolar cells, the cells of RC1's gap-junction studies
([Sigulinsky et al. 2020](https://pubmed.ncbi.nlm.nih.gov/32332119/)).

```{admonition} Not settled for RC1
:class: warning

The type notes name a bud and a scar for GJ Endo, but no RC1 record or lab paper says what a scar looks like, or
where a bud ends and an annular gap junction begins. The rule below follows the cell-biology papers and RC1's
confirmed examples. It was asked on the review site on 2026-12-06 and is not yet answered. Until it is, follow your
project's rule, or ask your lab lead.
```

## What they look like

```{image} ../_static/figures/gap-junction-children/annular-gap-junction.jpg
:alt: Three electron micrographs from RC1, yellow ticks pointing at the centre of each. Left, section 181: a small round profile inside a process, about a tenth of a micrometre across, with a thick dark wall and a pale centre. Middle and right, sections 248 and 249 at another place: a similar dark-walled ring, its wall doubled, sitting inside a larger pale vacuole among synaptic vesicles.
:target: ../_static/figures/gap-junction-children/annular-gap-junction.jpg
```

Annular Gap Junction 123707 on AII cell 5464, section 181, confirmed by re-imaging; and 123699 on `CBb5` cell 5623,
sections 248 and 249, noted as "consistent with Annular Gap junction that is enclosed in endosome". The ring's wall is
two membranes pressed together, as in a gap junction, so it is darker and thicker than the wall of a synaptic vesicle
or an endosome. Press **F12** (**Goto Location**) and enter `1260736` to see 123707.

% check: odata Locations(1260736)
```json
{"ID": 1260736, "ParentID": 123707, "Z": 181}
```

```{image} ../_static/figures/gap-junction-children/gj-endo-bud.jpg
:alt: Three electron micrographs of the same place on RC1 sections 295 to 297, yellow ticks pointing at the centre. On 295 a membrane between two processes runs across the view. On 296, labelled GJe, that dark membrane bulges up into the upper process as a round pocket whose neck is still joined to the cell surface. On 297, also labelled GJe, the membrane is flat again at the centre, with a dark-walled ring above and to the right.
:target: ../_static/figures/gap-junction-children/gj-endo-bud.jpg
```

GJ Endo 164651 on AII cell 6153, sections 296 and 297, beside gap junction 29520, which is linked to 29542 on AII
cell 284. On 296 the junction membrane forms a pocket still open to the surface: a bud. Enter `1413126` to see it.

% check: odata Locations(1413126)
```json
{"ID": 1413126, "ParentID": 164651, "Z": 296}
```

## Mark one

1. Step through the sections of the profile with **Plus** and **Minus**, and one beyond each end, at high zoom
   ([Judge a small structure](judge-a-small-structure-zoom-contrast-and-adjacent-sections.md)).
2. Decide which it is:
   - The ring is closed and free in the cytoplasm on every section: **Annular Gap Junction**.
   - The dark membrane bulges into one cell but stays joined to the surface on some section: **GJ Endo** (a bud).
   - A flat dark stretch between two cells, with no pocket: a gap junction. Mark it with **G**, as a pair.
   - You can't tell, or it may be a vesicle or an endosome: **U** (Unknown) with a note
     ([Unknown, Questionable or a note](use-unknown-structure-the-questionable-tag-or-a-note.md)).
3. In the **Structure Types** tab, open **Cell**, then **Gap Junction**, and click the type
   ([Place a structure type that has no key](place-a-structure-type-that-has-no-key.md), "Way 1"). If you mark many,
   add the type to your favourites with **F6**.
4. Click a point on the profile and double-click a second point. When "Select Parent Structure" follows the mouse,
   click the cell whose cytoplasm holds the ring, or, for a bud, the cell it bulges into.
5. With the mouse on the new line, press **1** and size the circle to the ring
   ([Change the shape](place-a-structure-type-that-has-no-key.md#change-the-shape)).
6. Continue it on the next section where it shows (**Enter** with the mouse on it), as one structure.
7. Don't link it to the partner cell. Keep the gap junction beside it marked as its own linked pair: the two child
   types never stand in for it.

From Viking 1.2.157 a child type may go under a Gap Junction or a Cell; RC1 always uses the cell, so that the
structure shows in the cell's **Child Structures** tab and in per-cell counts.

## List them on a cell

This script lists the Annular Gap Junction and GJ Endo structures of one cell, the sections they are on, and the
nearest gap junction of the same cell. It changes nothing and needs no account. Change `cell`.

% check: run
```console
python -m pip install requests
```

% check: run
```python
import math
import requests

odata = "https://websvc.codepharm.net/RC1/OData"
cell = 6153
names = {28: "Gap Junction", 253: "Annular Gap Junction", 263: "GJ Endo"}

def get(path):
    rows, url = [], f"{odata}/{path}"
    while url:
        page = requests.get(url, timeout=120).json()
        rows += page["value"]
        url = page.get("@odata.nextLink")
    return rows

kids = get(f"Structures?$filter=ParentID eq {cell} and TypeID in (28,253,263)&$select=ID,TypeID")
kind = {k["ID"]: k["TypeID"] for k in kids}
locs = []
ids = list(kind)
for i in range(0, len(ids), 40):
    chunk = ",".join(map(str, ids[i:i + 40]))
    locs += get(f"Locations?$filter=ParentID in ({chunk})&$select=ID,ParentID,Z,VolumeX,VolumeY")
junctions = [l for l in locs if kind[l["ParentID"]] == 28]
for l in sorted(locs, key=lambda l: (l["ParentID"], l["Z"])):
    if kind[l["ParentID"]] == 28:
        continue
    near = [(math.dist((g["VolumeX"], g["VolumeY"]), (l["VolumeX"], l["VolumeY"])) * 2.18 / 1000, g["ParentID"])
            for g in junctions if abs(g["Z"] - l["Z"]) <= 1]
    where = f"{min(near)[0]:.2f} um from gap junction {min(near)[1]}" if near else "no gap junction within a section"
    print(f"{names[kind[l['ParentID']]]} {l['ParentID']}, section {l['Z']}, location {l['ID']}: {where}")
```

For AII cell 6153 it prints GJ Endo 164651 on sections 296 and 297, within half a micrometre of gap junction 29520.

## When you analyse gap junctions

- Coupling networks read linked Gap Junction pairs
  ([Map a gap-junction coupling network](map-a-gap-junction-coupling-network.md)). The two child types are unlinked,
  so they are left out, as they should be.
- A query by `TypeID eq 28` misses them; ask for `TypeID in (253,263)` to study turnover
  ([Query annotations with OData](query-annotations-with-odata.md)).
- Few annotators have marked them, on few cells. Their absence elsewhere doesn't mean a cell has no turnover.
- Hiding **Gap Junction** in the **Structure Types** tab also hides both child types
  ([Hide and show structure types](hide-and-show-structure-types.md)).

## Troubleshooting

| What you see | Cause | What to do |
| --- | --- | --- |
| No key places either type | Neither has a key in any settings file | Use the **Structure Types** tab or **F6** favourites |
| A red line with `Cannot be the parent: a GJ Endo goes under a Gap Junction or Cell, not a ...` (1.2.157 and later) | The pointer is over a synapse half or another child | Click the cell |
| The new circle doesn't show | **Gap Junction** or the child type is hidden in the **Structure Types** tab | Click its eye to show it |
| The ring was marked as a Gap Junction and linked | An annular gap junction mistaken for a junction between two cells | Replace it with an Annular Gap Junction on the cell that holds it, and delete the link ([Fix a synapse half on the wrong cell or of the wrong type](fix-a-synapse-half-on-the-wrong-cell-or-type.md)) |

## How these images were made

[`media/scripts/gap_junction_children_figures.py`](https://github.com/jamesra/connectomes-docs/blob/main/media/scripts/gap_junction_children_figures.py)
cuts each view from RC1's public tiles in the registered volume's orientation, as Viking shows it, with Viking's
**Auto** contrast. It stops if a structure's notes no longer say what this page relies on. Section 297 of the GJ Endo
strip has a less exact fit (tens of pixels), so its centre may sit slightly off the annotation.
