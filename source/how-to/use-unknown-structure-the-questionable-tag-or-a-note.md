---
page-kind: how-to
sources:
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml (Annotate Unknown Structure: TypeID 244, OpenCurve, key U; Toggle Questionable Tag: location tag, Value @Username, Shift+Q)"
  - "RC1 fallback settings:http://rogue1.codepharm.net/RABBIT/WebAnnotationUserSettings.xml (U and Shift+Q bound as in the repository file; fetched 2026-12-06, Last-Modified 2026-09-24)"
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs (OnToggleLocationTag)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/StructureLink.cs (same-type links are two-way)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/StructureLocations/StructureListODataQuery.cs (Num Links)
  - "Viking:AnnotationVizLibODataClient/ODataNeuronFactory.cs (one network edge per source cell, target cell and source child type, Unknown included; no code reads the Questionable tag)"
  - "connectomes-docs:media/scripts/connectivity_matrix.py (counts Ribbon Synapse, Conventional and BC Conventional Synapse; leaves Unknown out)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (StructureTypes(244); Structures of type 244 with Notes and links; Locations with Tags ne null; Structure 5487 Notes; Structures 55926 and 55927; 2026-12-06)"
  - viking-net48:Clients/Viking/WebAnnotation/UI/AnnotationMenu.cs at 1a5191e21
---

# When to use Unknown Structure, the Questionable tag or a note, and how reviewers find them

How to record a doubt so that the next person can find it and settle it: an **Unknown** structure for a contact you
can't type, the **Questionable** tag for a location you placed but aren't sure of, and a note that says what you saw.

Why it matters: a guess entered as a fact goes into every export and analysis of the cell, and nobody downstream can
tell it from a checked one. A doubt recorded in a form reviewers can list is fixed once; a doubt kept in your head is
lost.

## Choose one

| You are unsure | Use | It goes on |
|---|---|---|
| What kind of contact it is (synapse, gap junction, adherens, something else), but sure the two cells touch there | **Unknown** structure (**U**), a half on each cell, linked, with a note | A child structure of each cell |
| Whether a structure you can type is really there, or whether a location belongs to this cell (a doubtful link, a possible merge with a neighbour) | Your best guess, tagged **Questionable** (**Shift+Q**), with a note | The one location you doubt |
| Anything else a reviewer must know (why a branch stops, what you checked, which sections were hard) | A note | The structure: the cell, or the synapse half |

Always add the note. A tag or an Unknown type says that you doubted; only the note says what you saw and what the
choices were. Before you record a doubt, step through the sections above and below
([Judge a small structure](judge-a-small-structure-zoom-contrast-and-adjacent-sections.md),
[Tell a conventional synapse from an oblique membrane cut or a fold](tell-a-conventional-synapse-from-an-oblique-membrane-cut-or-a-fold.md)).

For a process you can't follow, use **Untraceable** (**Shift+U**) on its last location instead
([Choose Off Edge or Untraceable](choose-off-edge-or-untraceable.md)).

## Mark an Unknown contact

**U** (**Annotate Unknown Structure**) is bound the same way in the repository settings and on RC1. It makes a
structure of type Unknown (244 on RC1) whose parent is a cell, drawn as an open curve like a synapse half.

1. Put the mouse on the membrane of the first cell and press **U**. Draw along the contact and click the cell as
   parent, as for a synapse half ([Trace a cell and its connections](trace-a-cell-and-its-connections.md),
   "Annotate a synapse").
2. Do the same on the other cell.
3. With Pen Mode off, drag from one Unknown line to the other. Two halves of the same type get a link both ways.
4. Continue both halves on each section where the contact shows
   ([Trace a synapse that spans several sections](trace-a-synapse-that-spans-several-sections.md)).
5. Right double-click one half, **Properties**, **Notes** tab: write what you saw and what you think it may be, for
   example "dark density, no vesicle cluster on 228 or 229; ribbon on 227? Could be a triad partner". Do the same on
   the other half, or write "see the note on the partner half".

What the Unknown type does downstream: the network export keeps the link as an edge of type `Unknown`, so the contact
stays visible, but the connectivity analyses on this site count only ribbon, conventional and BC conventional
synapses and gap junctions, and leave Unknown out
([Build a connectivity matrix](../tutorials/build-a-connectivity-matrix.md)). An Unknown contact is not a synapse in
any count until someone retypes it.

Example: Unknown 73352 on ganglion cell 68539 (sections 228 and 229), with the note "Unknown triad density."

% check: odata Structures(73352)
```json
{"ID": 73352, "TypeID": 244, "ParentID": 68539}
```

## Tag a doubtful location Questionable

1. Mark your best guess as usual: the synapse half, the circle that continues the cell, the link.
2. Put the mouse on the location you doubt and press **Shift+Q**. Viking adds the location tag
   `Questionable: <your user name>` and saves at once; the tag is drawn as text under the structure's label.
   Pressing **Shift+Q** again removes it.
3. Write in the structure's notes why, and where: put the mouse on the spot, press **Ctrl+C**, and paste the
   position into the note ([Label, tag and add notes](label-tag-and-note-a-structure.md)).

Location tags are set only with keys. The tag changes no export or count: the location and its links stay as they
are, so remove the guess yourself if it turns out wrong.

Example: cell 5487 on RC1 has `Questionable` on locations on several sections, and its notes read "Possible merge
with 131177 here:" followed by a pasted position. Press **F12** and enter `1395623` to see one.

% check: odata Locations(1395623)
```json
{"ID": 1395623, "ParentID": 5487, "Z": 232}
```

## How reviewers find them

### Unknown structures

1. In the **Structure Types** tab, right-click **Unknown** (under **Cell**) and click **Properties**, then the
   **Structures** tab ([List the structures of a type](list-structures-by-type.md)).
2. Sort by **ParentID** to take them cell by cell, by **Notes** to bring the explained ones together, or by
   **Num Links**: `0` is a half whose partner nobody marked.
3. Double-click a row to go there. For one cell, use its **Child Structures** tab sorted by **Type** instead.

The same lists from the volume's OData service (read-only; the address works in a browser):

- Every Unknown half, with its cell's label:
  [`Structures?$filter=TypeID eq 244&$select=ID,ParentID,Notes&$expand=Parent($select=Label)&$count=true&$top=100`](https://websvc.codepharm.net/RC1/OData/Structures?$filter=TypeID%20eq%20244&$select=ID,ParentID,Notes&$expand=Parent($select=Label)&$count=true&$top=100).
  `@odata.count` is the total.
- Unknown halves with a note:
  [`Structures?$filter=TypeID eq 244 and Notes ne null and Notes ne ''&$select=ID,ParentID,Notes&$count=true`](https://websvc.codepharm.net/RC1/OData/Structures?$filter=TypeID%20eq%20244%20and%20Notes%20ne%20null%20and%20Notes%20ne%20%27%27&$select=ID,ParentID,Notes&$count=true).
- Unknown halves with no link:
  [`Structures?$filter=TypeID eq 244 and not SourceOfLinks/any() and not TargetOfLinks/any()&$select=ID,ParentID&$count=true&$top=100`](https://websvc.codepharm.net/RC1/OData/Structures?$filter=TypeID%20eq%20244%20and%20not%20SourceOfLinks/any()%20and%20not%20TargetOfLinks/any()&$select=ID,ParentID&$count=true&$top=100).

On RC1 most Unknown halves carry no note, so a reviewer has only the image to go on; that is why step 5 above asks
for one.

### Questionable locations

Viking's **Locations** tab has no tags column, so a reviewer finds tagged locations in one of two ways:

- **On one cell:** the review script in [Review a finished cell](review-a-finished-cell.md) prints the cell's
  Questionable locations (step 8 of its checklist).
- **In the whole volume:** the OData service can't search inside tags (a `contains(Tags,...)` filter fails with
  `Argument data type xml is invalid for argument 1 of like function.`), but few locations carry tags at all, so ask
  for every tagged location and pick out the Questionable ones:

% check: run
```console
python -m pip install requests
```

% check: run
```python
import requests
from xml.etree import ElementTree

odata = "https://websvc.codepharm.net/RC1/OData"
query = "Locations?$filter=Tags ne null&$select=ID,ParentID,Z,Tags"
rows = requests.get(f"{odata}/{query}", timeout=120).json()["value"]

def tag_names(xml):
    try:
        return {a.get("Name") for a in ElementTree.fromstring(xml).iter("Attrib")}
    except ElementTree.ParseError:  # an empty or broken tag field
        return set()

for row in sorted(rows, key=lambda r: (r["ParentID"], r["Z"])):
    if "Questionable" in tag_names(row["Tags"]):
        print(f"cell {row['ParentID']}  section {row['Z']}  location {row['ID']}")
```

Each line is a location to open with **F12** (**Go to Location ID**). Read the cell's notes before you decide. For
another volume, change `RC1` in `odata`.

### Notes

The **Notes** column of the **Structures** and **Child Structures** tabs shows each structure's notes; sort by it,
or widen it to read them. To search every note in the volume for a word or a question mark:
[`Structures?$filter=contains(Notes,'?')&$select=ID,TypeID,ParentID,Notes&$count=true&$top=100`](https://websvc.codepharm.net/RC1/OData/Structures?$filter=contains(Notes,%27?%27)&$select=ID,TypeID,ParentID,Notes&$count=true&$top=100).

## Settle a doubt

1. Look at the spot as the note describes, on the sections above and below.
2. If you can decide, fix it: retype an Unknown half
   ([Fix a synapse half on the wrong cell or of the wrong type](fix-a-synapse-half-on-the-wrong-cell-or-type.md),
   "Replace a half of the wrong type"), remove a wrong guess, or split a merge
   ([Split or merge a cell](split-or-merge-a-cell.md)). Then press **Shift+Q** on the location to remove the tag.
3. Add to the note what you decided and why. Leave the old text, so the next reader sees the history.
4. If you can't decide either, leave the record as it is and add what you checked to the note.

On RC1, for example, Unknown pair 55926 and 55927 carries the note that a tilt-series recapture confirmed a BC
conventional synapse, but both halves are still typed Unknown, so the synapse is missing from every synapse count.
A decided doubt that is not fixed in the record is still a doubt to every analysis.

## Troubleshooting

| Message or symptom | Cause | What to do |
|---|---|---|
| **U** draws nothing, or another type | Your keys were changed, or the volume's hotkey file differs | Check [Keyboard shortcuts](../reference/viking/client/shortcuts.md); without a key, place the type as in [Place a structure type that has no key](place-a-structure-type-that-has-no-key.md) |
| **Shift+Q** does nothing | The mouse was not over a location, or another command was running | Press **Esc**, put the mouse on the location, press **Shift+Q** again |
| The tag text doesn't show under the label | Labels are hidden at this zoom, or you are holding **Space** | Zoom in; release **Space** |
| `Argument data type xml is invalid for argument 1 of like function.` in an OData reply | A `contains()` filter on `Tags`, which the server stores as XML | Filter `Tags ne null` and search the tags on your computer, as in the script above |
| A Questionable tag shows no user name | The tag was saved without a value; on RC1 every Questionable tag checked on 2026-12-06 had none | Read the cell's notes; **Last Editor** on the location may show who set it ([Work alongside other annotators](work-alongside-other-annotators.md)) |
