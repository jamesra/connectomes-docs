---
page-kind: how-to
sources:
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml (A Annotate Adherens, Ctrl+A Annotate Peri GJ Adherens TypeID 260, D Annotate Neuroglial Adherens; both adherens keys place an OpenCurve)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/StructureLink.cs (StructureLinkRefusal: no rule on the two types of a link)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (StructureTypes(260) Peri GJ Adherens, code PA, created 2018-03-01, no Notes; StructureTypes(85) Adherens; every type-260 structure, its parent cell and the distance from its locations to the nearest gap junction on the same cell; Adherens and Peri GJ Adherens within 0.5 um of a gap junction to the same partner cell, by annotator, since May 2018; cells 514 and 2610: Adherens 165541/165542 beside gap junction 160339/2852, Peri GJ Adherens 160099/166086 beside gap junction 16539/16540; 2026-12-06)"
  - "Papers:32332119.pdf (Sigulinsky et al. 2020, J Neurosci: gap junctions often flanked by adherens junctions, Fig. 2H; no Peri GJ Adherens type named)"
  - "Review site:q000976 (which type an adherens beside a gap junction gets in RC1; asked 2026-12-06, open)"
---

# Choose Peri GJ Adherens or Adherens

Which of Viking's two adherens types to place for an adherens junction between two neurons, and what to do while
RC1's rule for adherens beside a gap junction is still open.

Why it matters: neither type carries a signal, but analyses of coupling ask where adherens junctions sit next to
{term}`gap junction`s. A query that reads only one of the two types misses the rest, and two annotators who choose
differently for the same kind of contact make the two types mean nothing.

How an adherens junction looks, and how to tell it from a gap junction, is in
[Recognise structures in the tissue](../explanation/recognise-structures.md), "Adherens", and
[Tell an oblique gap junction from an adherens junction](tell-an-oblique-gap-junction-from-an-adherens-junction.md).
Placing and linking the two halves is in
[Trace a gap-junction partner from start to finish](trace-a-gap-junction-partner-from-start-to-finish.md), step 6.

## The two types

| Type | Key | Used in RC1 for |
| --- | --- | --- |
| Adherens | **A** (**Annotate Adherens**) | Any adherens junction between two neurons, beside a gap junction or not. RC1's usual type since 2009. |
| Peri GJ Adherens ("PA") | **Ctrl+A** (**Annotate Peri GJ Adherens**) | Added in 2018. Almost every one lies within half a micrometre of a gap junction on the same cell, usually one to the same partner cell. |

Both are open curves along the membrane, both are children of a cell, and each half is linked two-way to the half on
the partner cell. An adherens-like contact between a neuron and a glial cell is neither: it is a Neuroglial adherens
(**D**, [Mark contacts that carry no signal](mark-contacts-that-carry-no-signal.md)).

```{admonition} Not settled for RC1
:class: warning

Since 2018 the same annotators have marked adherens junctions beside a gap junction both ways, sometimes on the same
pair of cells (the example below). The type's record in RC1 has no description, and the lab's papers don't name it.
Which type an adherens beside a gap junction should get was asked on the review site on 2026-12-06 and is not yet
answered. Until it is, follow your project's rule, or ask your lab lead.
```

## Choose

1. Decide that the contact is an adherens junction, not a gap junction or a synapse
   ([Tell an oblique gap junction from an adherens junction](tell-an-oblique-gap-junction-from-an-adherens-junction.md)).
2. If one of the two cells is glia, use **D** (Neuroglial adherens) and stop.
3. Step through the sections of the contact with **Plus** and **Minus**, and one section beyond each end. Look for a
   gap junction between the same two cells on those sections, beside the adherens.
4. No gap junction beside it: press **A** (Adherens).
5. A gap junction beside it: use your project's rule. If it has none, check which type the two cells already use
   (next section) and use the same; if they have none yet, ask your lab lead.
6. Give both halves the same type, and link them. Viking doesn't stop you linking an Adherens to a Peri GJ Adherens,
   but RC1 has no such link, and a query by type would miss it.
7. Mark the gap junction itself with **G** as its own pair. An adherens never stands in for the gap junction beside it.

## Check what two cells already use

This script lists the gap junction, Adherens and Peri GJ Adherens pairs linked between two cells. It changes nothing
and needs no account. Change `cell` and `partner` to your two cells.

% check: run
```console
python -m pip install requests
```

% check: run
```python
import requests

odata = "https://websvc.codepharm.net/RC1/OData"
cell, partner = 514, 2610
types = {28: "Gap Junction", 85: "Adherens", 260: "Peri GJ Adherens"}

def get(path):
    rows, url = [], f"{odata}/{path}"
    while url:
        page = requests.get(url, timeout=120).json()
        rows += page["value"]
        url = page.get("@odata.nextLink")
    return rows

def halves(c):
    return {s["ID"]: s["TypeID"] for s in get(f"Structures?$filter=ParentID eq {c} and TypeID in (28,85,260)&$select=ID,TypeID")}

mine, theirs = halves(cell), halves(partner)
pairs = {name: [] for name in types.values()}
ids = list(mine)
for i in range(0, len(ids), 40):
    chunk = ",".join(map(str, ids[i:i + 40]))
    for link in get(f"StructureLinks?$filter=SourceID in ({chunk}) or TargetID in ({chunk})"):
        a, b = (link["SourceID"], link["TargetID"]) if link["SourceID"] in mine else (link["TargetID"], link["SourceID"])
        if b in theirs:
            pairs[types[mine[a]]].append(f"{a}/{b}" if mine[a] == theirs[b] else f"{a}/{b} (types differ)")
for name, found in pairs.items():
    print(f"{name} pairs ({len(found)}): {', '.join(sorted(found))}")
```

For the two AII amacrine cells 514 and 2610 it prints many gap junction pairs, a few Adherens pairs and one Peri GJ
Adherens pair. A pair marked `(types differ)` has an Adherens half linked to a Peri GJ Adherens half: give both the
same type ([Fix a synapse half on the wrong cell or of the wrong type](fix-a-synapse-half-on-the-wrong-cell-or-type.md),
"Replace a half of the wrong type").

## Both types beside gap junctions on one pair of cells

On cells 514 and 2610 one annotator placed two adherens junctions beside gap junctions, with different types; the
last halves of both were placed within two weeks in late 2021:

- **Adherens** 165542 (cell 514) and 165541 (cell 2610), sections 275 and 277, beside gap junction 160339 / 2852.
  Press **F12** (**Goto Location**) and enter `1416470` to see it on section 275.
- **Peri GJ Adherens** 160099 (cell 514) and 166086 (cell 2610), sections 271 to 275, beside gap junction
  16539 / 16540. Enter `1418476` to see it on section 274.

% check: odata Locations(1416470)
```json
{"ID": 1416470, "ParentID": 165542, "Z": 275}
```

% check: odata Locations(1418476)
```json
{"ID": 1418476, "ParentID": 166086, "Z": 274}
```

Both are annotated as adherens junctions; only the type differs. Don't retype either until the rule
is settled.

## When you analyse adherens junctions

Read both types: `TypeID in (85,260)` in an OData query
([Query annotations with OData](query-annotations-with-odata.md)). Count Peri GJ Adherens as "beside a gap junction",
but don't count an Adherens as "away from gap junctions" without measuring the distance yourself: many Adherens sit
beside one too.

## Troubleshooting

| What you see | Cause | What to do |
| --- | --- | --- |
| **Ctrl+A** places nothing, or a different type | Your volume's settings file binds **Ctrl+A** to something else | Find **Peri GJ Adherens** in the **Structure Types** tab ([Place a structure type that has no key](place-a-structure-type-that-has-no-key.md)) |
| `(types differ)` in the script's output | One half is Adherens, the other Peri GJ Adherens | Replace one half so both have the same type |
| The adherens has only one half | The partner's half was never placed | Place it on the partner cell, with the same type, and link the two |
