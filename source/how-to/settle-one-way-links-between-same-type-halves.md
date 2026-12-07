---
page-kind: how-to
sources:
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/LinkAnnotationsCommand.cs (a dragged structure link is two-way when both structures have the same type, one-way otherwise)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Actions/Pen/PenInteractionLogExtensions.cs (a pen scribble of an odd number of passes, three or more, proposes a one-way link, an even number a two-way link, whatever the types)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/StructureLink.cs (StructureLinkRefusal: no link to itself, to a pair already linked either way, or to an ancestor; children of one parent may always link; AnimatedBidirectional and AnimatedLinear line styles)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/View/StructureLink_ContextMenuView.cs (Flip Direction only on one-way links; Bidirectional checked when two-way; both delete the link and create it again; Delete removes only the link)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs (F12 and Ctrl+G clear the last edited location, Backspace returns to it)"
  - "Viking:AnnotationVizLibODataClient/ODataNeuronFactory.cs (the network export keeps each link's direction)"
  - "connectomes-docs:source/how-to/find-synapse-halves-whose-link-points-the-wrong-way.md (links of your cells against the volume's usage per type pair; linked, not repeated)"
  - "connectomes-docs:source/how-to/settle-a-volumes-unknown-structures.md (retyping Unknown contacts; linked)"
  - "connectomes-docs:source/how-to/fix-a-synapse-half-on-the-wrong-cell-or-type.md (replace a half of the wrong type; delete a half; linked)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (StructureTypes; StructureLinks grouped by Source/TypeID, Target/TypeID and Bidirectional; StructureLinks with Source/TypeID eq Target/TypeID, Source and Target expanded to their Locations; Structures(20426); script run 2026-12-07)"
---

# Settle one-way links between same-type halves

A read-only script that lists, across a whole volume, the {term}`structure link`s between two halves of the same
type that are one-way, and those between two halves of a type that should never be linked to itself, and how to fix
each in Viking.

The two halves of a gap junction, an adherens junction or a contact nobody could type (an **Unknown** pair) have the
same type, and the contact has no direction: current or adhesion works both ways. Their link should be two-way
(`Bidirectional` true). A one-way link between them says that one cell drives the other. A network export keeps the
direction ([Map a gap-junction coupling network](map-a-gap-junction-coupling-network.md)), so an analysis that
follows the links from cell to cell reaches the partner from one side and not from the other
([Annotation conventions](../explanation/annotation-conventions.md#links)).

[Find synapse halves whose link points the wrong way](find-synapse-halves-whose-link-points-the-wrong-way.md) checks
every link of *your* cells against how the volume links each pair of types. This page is for whoever settles one
kind of mistake on a *whole volume*: a reviewer, a lead, or an annotator cleaning up.

## The rule Viking follows

- **Dragging a link** between two structures of the same type makes it two-way; between two different types it makes
  it one-way, from the structure you dragged from.
- **Scribbling a link with the pen** makes it one-way for an odd number of passes (three, five) and two-way for an
  even number (four), whatever the types. Three passes between two gap junction halves gives a one-way link.
- Viking refuses a second link between a pair that is linked either way, so a one-way link stays until someone
  changes it.

So a same-type pair linked one way is almost always a pen scribble with one pass too few, or a link changed by hand.

A type that is one side of a directed contact (a presynaptic or postsynaptic half) is a different case: two halves
of that type should not be linked at all, one way or two. One of the two halves has the wrong type. The script lists
those links too.

Which types your volume has, and which of them are halves of a contact, is the volume's own convention
([Read a volume's structure types before you start](read-a-volumes-structure-types-before-you-start.md)). The script
does not need to know: it reads how the volume links each type. RC1's types below are examples.

## 1. List the links

The script reads the volume's public {term}`OData` service and changes nothing. It needs no account and no Viking.

1. Install the one package it needs:

   % check: run
   ```console
   python -m pip install requests
   ```

2. Start `python` in the folder where you want the list, and paste the script. For another volume, change `RC1` in
   `odata`. To take only some cells, set `cells`.

   % check: run
   ```python
   import csv
   from collections import Counter, defaultdict
   import requests

   odata = "https://websvc.codepharm.net/RC1/OData"
   cells = []     # only links with a half on these cells; [] for the whole volume
   show = 5       # lines to print for each type; every line goes to the file

   def get_all(path, **params):
       rows, url = [], f"{odata}/{path}"
       while url:
           page = requests.get(url, params=params, timeout=300).json()
           rows += page["value"]
           url, params = page.get("@odata.nextLink"), None
       return rows

   name = {t["ID"]: t["Name"].strip() for t in get_all("StructureTypes", **{"$select": "ID,Name"})}

   # 1. How the volume links each type: to its own type (two-way, one-way) and to other types (one-way, two-way)
   usage = defaultdict(Counter)
   for g in get_all("StructureLinks", **{
           "$apply": "groupby((Source/TypeID,Target/TypeID,Bidirectional),aggregate($count as N))"}):
       s, t, n = g["Source"]["TypeID"], g["Target"]["TypeID"], g["N"]
       way = "two-way" if g["Bidirectional"] else "one-way"
       if s == t:
           usage[s][f"same {way}"] += n
       else:
           usage[s][f"other {way}"] += n
           usage[t][f"other {way}"] += n

   def directed(t):
       """True when the type is one side of a directed contact: it links mostly one-way to other types."""
       u = usage[t]
       other = u["other one-way"] + u["other two-way"]
       return other > u["same one-way"] + u["same two-way"] and u["other one-way"] > u["other two-way"]

   # 2. Every link between two halves of one type that is one-way, or of a directed type
   kinds = [t for t in usage if usage[t]["same one-way"] or (directed(t) and usage[t]["same two-way"])]
   if not kinds:
       print("no one-way links between halves of one type")
   same = " or ".join(f"Source/TypeID eq {t}" for t in kinds if directed(t))
   HALF = "($select=ID,TypeID,ParentID;$expand=Locations($select=ID,Z))"
   links = get_all("StructureLinks", **{
       "$filter": "Source/TypeID eq Target/TypeID and (Bidirectional eq false" + (f" or {same})" if same else ")"),
       "$select": "SourceID,TargetID,Bidirectional",
       "$expand": f"Source{HALF},Target{HALF}"}) if kinds else []
   if cells:
       links = [k for k in links if k["Source"]["ParentID"] in cells or k["Target"]["ParentID"] in cells]
   pairs = {(k["SourceID"], k["TargetID"]) for k in links}

   def span(zs):
       zs = sorted(zs)
       return "none" if not zs else f"{zs[0]:g}" if zs[0] == zs[-1] else f"{zs[0]:g}-{zs[-1]:g}"

   rows = []
   for k in links:
       s, t = k["Source"], k["Target"]
       zs, zt = {l["Z"] for l in s["Locations"]}, {l["Z"] for l in t["Locations"]}
       both = zs & zt
       go = min((l for l in s["Locations"] if l["Z"] in both), key=lambda l: l["Z"], default=None) \
           or min(s["Locations"], key=lambda l: l["Z"], default={"ID": ""})
       if directed(s["TypeID"]):
           problem = "two halves of one side"
       elif s["ParentID"] == t["ParentID"]:
           problem = "one-way, both on one cell"
       elif (k["TargetID"], k["SourceID"]) in pairs:
           problem = "one-way, linked again the other way"
       else:
           problem = "one-way"
       rows.append({"type": name.get(s["TypeID"], s["TypeID"]), "problem": problem,
                    "source": k["SourceID"], "source_cell": s["ParentID"],
                    "target": k["TargetID"], "target_cell": t["ParentID"],
                    "link": "two-way" if k["Bidirectional"] else "one-way",
                    "sections_in_common": span(both), "sections": span(zs | zt), "location": go["ID"], "outcome": ""})

   # 3. Print each type with how the volume links it, then its links
   print(f"links listed: {len(rows)}")
   for t in sorted(kinds, key=lambda t: name.get(t, "")):
       u, mine = usage[t], [r for r in rows if r["type"] == name.get(t, t)]
       if not mine:
           continue
       side = "one side of a directed contact" if directed(t) else "no direction"
       print(f"\n{name.get(t, t)} ({side}): to its own type {u['same two-way']} two-way, {u['same one-way']} one-way;"
             f" to other types {u['other one-way']} one-way, {u['other two-way']} two-way")
       for r in mine[:show]:
           print(f"  {r['problem']}: {r['source']} (cell {r['source_cell']}) -> {r['target']} (cell {r['target_cell']});"
                 f" sections {r['sections']}" + ("" if r["sections_in_common"] == r["sections"]
                                                 else f", in common {r['sections_in_common']}")
                 + f"; location {r['location']}")
       if len(mine) > show:
           print(f"  ... {len(mine) - show} more in same-type-links.csv")
   with open("same-type-links.csv", "w", newline="", encoding="utf-8") as out:
       w = csv.DictWriter(out, fieldnames=list(rows[0]) if rows else ["type"])
       w.writeheader()
       w.writerows(rows)
   print("\nwork list: same-type-links.csv")
   ```

It takes a few seconds on RC1.

For each type it decides, from the volume's own links, whether the type has a direction:

- **no direction**: the type is linked mostly to its own type (gap junction, adherens, Unknown on RC1). Its
  one-way links to its own type are listed.
- **one side of a directed contact**: the type is linked mostly one-way to other types (a presynaptic or
  postsynaptic half). Every link to its own type is listed, one-way or two-way.

Example on RC1, checked 2026-12-07:

```text
links listed: 111

Adherens (no direction): to its own type 3308 two-way, 37 one-way; to other types 2 one-way, 0 two-way
  one-way: 20426 (cell 181) -> 20427 (cell 173); sections 180-181; location 348740
  one-way: 20439 (cell 181) -> 20440 (cell 173); sections 161; location 348977
  one-way: 25396 (cell 514) -> 25395 (cell 25392); sections 192; location 411472
  one-way: 27204 (cell 485) -> 23087 (cell 5575); sections 224; location 429776
  one-way: 41683 (cell 32359) -> 21085 (cell 6128); sections 207-208; location 619306
  ... 32 more in same-type-links.csv

BC Conventional Synapse (one side of a directed contact): to its own type 2 two-way, 0 one-way; to other types 1013 one-way, 10 two-way
  two halves of one side: 83120 (cell 79908) -> 83122 (cell 83121); sections 235; location 959196
  two halves of one side: 100482 (cell 100477) -> 100481 (cell 1724); sections 200-201; location 1097385

Conventional (one side of a directed contact): to its own type 1 two-way, 0 one-way; to other types 12499 one-way, 8 two-way
  two halves of one side: 127915 (cell 46498) -> 136888 (cell 136884); sections 144; location 1278755

Postsynapse (one side of a directed contact): to its own type 3 two-way, 2 one-way; to other types 22744 one-way, 17 two-way
  two halves of one side: 65879 (cell 65864) -> 67363 (cell 67322); sections 224-228, in common none; location 843659
  two halves of one side: 112452 (cell 112447) -> 112448 (cell 112447); sections 270-272, in common none; location 1171245
  two halves of one side: 39170 (cell 39168) -> 16224 (cell 6169); sections 235-239, in common 238-239; location 587709
  two halves of one side: 103484 (cell 103483) -> 92316 (cell 483); sections 224-229, in common none; location 1118500
  two halves of one side: 167762 (cell 121511) -> 98294 (cell 5297); sections 202-208, in common none; location 1424949

Touch (no direction): to its own type 133 two-way, 3 one-way; to other types 1 one-way, 0 two-way
  one-way: 25117 (cell 2610) -> 25116 (cell 7594); sections 198; location 407957
  one-way: 25441 (cell 25440) -> 25452 (cell 11031); sections 281; location 412582
  one-way: 25454 (cell 25440) -> 25453 (cell 10943); sections 266; location 412661

Unknown (no direction): to its own type 2103 two-way, 63 one-way; to other types 11 one-way, 0 two-way
  one-way: 55410 (cell 55403) -> 53274 (cell 606); sections 232; location 748313
  one-way: 55927 (cell 176) -> 55926 (cell 7576); sections 252-258; location 1028556
  one-way: 63850 (cell 5562) -> 79205 (cell 79204); sections 239-240; location 823167
  one-way: 65253 (cell 593) -> 65255 (cell 61862); sections 201-203, in common 203; location 837413
  one-way: 65256 (cell 593) -> 65257 (cell 61897); sections 202-205; location 837450
  ... 58 more in same-type-links.csv

work list: same-type-links.csv
```

RC1 has no one-way gap junction links on that day, so no gap junction line is printed. Your volume prints its own
types and counts.

% check: odata Structures(20426)
```json
{"ID": 20426, "TypeID": 85, "ParentID": 181}
```

### Read the output

| Part of the output | What it tells you |
| --- | --- |
| The type line | How the volume links this type: to its own type two-way and one-way, and to other types. It shows why the type was judged to have a direction or not. |
| `one-way` | A one-way link between two halves of a type with no direction. |
| `one-way, both on one cell` | The same, with both halves on one cell: a self contact. |
| `one-way, linked again the other way` | The pair is linked twice, once each way. |
| `two halves of one side` | Two halves of a directed type linked to each other. One of them has the wrong type. |
| `20426 (cell 181) -> 20427 (cell 173)` | The link's source half and its cell, then the target half and its cell. |
| `sections 180-181` | The sections of both halves together. `in common` follows when the halves don't share them all; `in common none` means no section has both. |
| `location` | A location of the source half, on the first section both halves share, for **F12**. |

Every line, with these columns and an empty `outcome` column, is in `same-type-links.csv`.

## 2. Fix each link in Viking

1. Press **F12**, type the location number and press **Enter**. Viking centres on the source half.
2. Find the link line between the two halves on this section. A one-way line is animated in one direction, a two-way
   line in both. Viking draws a link line only between locations on the section shown: if the halves share no
   section there is no line to click; see [Check that linked halves sit on sections near each other](check-that-linked-halves-sit-on-sections-near-each-other.md).
3. Look at the tissue on this section and the ones above and below before you change anything: is it the contact the
   type says ([Recognise structures in the tissue](../explanation/recognise-structures.md))?
4. Right double-click the link line (a middle double-click does the same) and fix it:

   | What the line says, and what you see | Fix |
   | --- | --- |
   | `one-way`, and the tissue shows the contact the type says | Click **Bidirectional**. The menu then shows **Bidirectional** checked and no **Flip Direction**. |
   | `one-way` on an Unknown pair you can now type | Retype it instead: [Settle a volume's Unknown structures](settle-a-volumes-unknown-structures.md). The new link replaces this one. |
   | `one-way`, and there is no contact here | Delete both halves ([Fix a synapse half on the wrong cell or of the wrong type](fix-a-synapse-half-on-the-wrong-cell-or-type.md), "Delete the old half"). |
   | `one-way, both on one cell` | Decide first whether the cell really touches itself: [Audit a cell's self gap junctions: keyhole or annotation error](audit-a-cells-self-gap-junctions-keyhole-or-annotation-error.md). Then **Bidirectional**, or move the half to the right cell. |
   | `one-way, linked again the other way` | Choose **Delete** on one of the two lines. That removes only the link. Then click **Bidirectional** on the other. |
   | `two halves of one side` | Decide which side releases (vesicles, a ribbon, a presynaptic density). Replace the half of the wrong type and link the new half from the presynaptic side: [Fix a synapse half on the wrong cell or of the wrong type](fix-a-synapse-half-on-the-wrong-cell-or-type.md), "Replace a half of the wrong type". |
   | You can't tell | Leave the link. Write the link's two numbers and your doubt in a note on one half ([Unknown, Questionable or a note](use-unknown-structure-the-questionable-tag-or-a-note.md)). |

5. Write the outcome in the `outcome` column if you share the list with others.

**Flip Direction** and **Bidirectional** delete the link and create it again, so you become the link's last editor.
If Viking shows **Link deleted, not re-created**, draw the link again: drag from one half to the other with Pen Mode
off, and Viking makes it two-way by itself
([Trace a cell and its connections](trace-a-cell-and-its-connections.md), "Annotate a gap junction").

After the jump with **F12** or **Ctrl+G**, **Enter** places nothing until you click a location: the jump clears the
location Viking continues from. **Backspace** returns to the location you edited last. To see the tissue under a line,
point at it and press **Del**: that hides the annotation for a while and deletes nothing; **Insert** over the spot
brings it back.

Changing a link needs Annotate rights. A link another annotator drew is theirs to change unless you are sure
([Move or delete an annotation another annotator made](move-or-delete-an-annotation-another-annotator-made.md)).

## 3. Check the volume

Run the script again. A link made two-way is gone from the list; a replaced half is gone with its old link.

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| `no one-way links between halves of one type` | Nothing to settle on this volume. | Nothing. |
| The link's menu has no **Flip Direction** | The link is two-way already. | Nothing to do for a type with no direction. Run the script again; the list may be older than the fix. |
| A dialog titled **Link deleted, not re-created** after **Bidirectional** | The delete worked; creating the link again failed. | Draw the link again (step 2). |
| `Cannot link: these structures are already linked` when you drag | The pair is linked already, one way or the other. | Right double-click the existing line and click **Bidirectional**. |
| A type you know has no direction is judged `one side of a directed contact` | On this volume, the type is linked more often to other types than to itself. | Read its type line; ask whoever leads the annotation of the volume how the type is meant to be linked. |
| The script stops with `KeyError: 'value'` | The OData service answered with an error, for example a wrong volume name in `odata`. | Open the `odata` URL with `/StructureTypes?$top=1` in a browser and read the error. |
| A link you fixed is still listed | The change did not save, or the script read the volume first. | Run it again; if it stays, see [Find which of your edits did not save](find-which-of-your-edits-did-not-save.md). |
