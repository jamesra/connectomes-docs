---
page-kind: how-to
sources:
  - Viking-Net4.8:Clients/Viking/WebAnnotation/View/StructureLink_ContextMenuView.cs (Flip Direction only on one-way links; Bidirectional checked when two-way)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/View/LocationLink_ContextMenuView.cs (Delete Link, Split structure)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/View/LocationCircleView.cs (resize on the edge, link between the edge and the centre)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Location_ViewModelBase.cs (Change Parent..., Copy Location ID)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/StructureLink.cs (AnimatedLinear, AnimatedBidirectional)
  - Viking-Net4.8:VikingChangelog.md (1.2.157, not yet released: Change Parent..., Select Parent Structure type check)
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (StructureTypes; StructureLinks filtered by Source/Target TypeID and ParentID; Structures(516, 9260, 173, 181); 2026-12-06)"
  - "connectomes-docs:source/explanation/annotation-conventions.md (direction rules from the 2014 guide)"
---

# Find and fix common tracing mistakes

The mistakes that most often change what a traced cell says about the circuit, how to spot each one in Viking, and
where its fix is.

The analyses read your annotations as data: a cell's length and branching from its {term}`location link`s, its
partners from its {term}`structure link`s ([Annotation conventions](../explanation/annotation-conventions.md)). Each
mistake below changes one of those, and nothing in an exported file shows that it happened. The fixes themselves are
on the pages linked in the last column.

## Mistakes at a glance

Check the first group on every section as you trace; the second group when you finish a cell, with the script below
and the [review checklist](review-a-finished-cell.md).

| Mistake | How it shows | Fix |
| --- | --- | --- |
| A link between sections was missed | An orange number on a location in the middle of a process: Viking sees a loose end there. The review script reports a second piece. | Link the two locations ([Trace a cell and its connections](trace-a-cell-and-its-connections.md), "Link locations"). |
| Sections skipped where the cell is visible | Stepping with **+** and **-**, the cell has no circle or outline on a section where you can see it. The review script lists long jumps. | [Review a finished cell](review-a-finished-cell.md), "Pieces and jumps between sections". |
| The trace left the cell for a neighbour | Between two sections the circle jumps sideways much farther than the process moves elsewhere, or the trace crosses a membrane. Outlines of two cells overlap as a checkerboard. The cell gains partners its class should not have. | Delete the wrong locations, or split the cell: [Fix a cell traced into its neighbour, or join two pieces](split-or-merge-a-cell.md). |
| One cell traced under two numbers | Two numbers on one profile, or one piece ends where a piece with another number starts. | Merge them: [Fix a cell traced into its neighbour, or join two pieces](split-or-merge-a-cell.md). |
| A circle crosses the membrane | Part of the circle lies outside the cell. The circle is the cell's calibre on that section, so the cell measures too thick. | With Pen Mode off, drag the circle's edge inwards until it fits inside the membrane. |
| An end is not marked | The location's number is orange. | [Mark the ends of a cell](mark-the-ends-of-a-cell.md). |
| A synapse or gap junction half has no partner | `0` under **Num Links** on the cell's **Child Structures** tab. | Place the partner half and link it, or say in the notes that the partner is not traced ([Review a finished cell](review-a-finished-cell.md), step 5). |
| A synapse is linked backwards | The script below prints `backwards`. | Right double-click the link, **Flip Direction**. |
| A chemical synapse is linked both ways | The script prints `synapse two-way`; the link's menu has **Bidirectional** checked and no **Flip Direction**. | Click **Bidirectional** to make it one-way, then check its direction. |
| A gap junction or adherens junction is linked one way | The script prints `should be two-way`; the link's menu shows **Flip Direction**. | Click **Bidirectional**. |
| Both halves of a link are on one cell | The script prints `both on one cell`. | Look first; if a half sits on another cell, right double-click it, **Change Parent...**, click that cell. |
| A structure has the wrong type | A ribbon annotated as a conventional synapse, or the reverse ([Recognise structures](../explanation/recognise-structures.md)). | [Trace a cell and its connections](trace-a-cell-and-its-connections.md), "Change a structure's type". |

A right double-click opens the menu of the annotation under the pointer; a middle double-click does the same
([Set up a pen tablet](set-up-a-pen-tablet.md)). **Change Parent...** is new in Viking 1.2.157 ([not yet released](install-viking.md#viking-versions)).
Before it, delete the half on the wrong cell and place it again on the right one.

## Check a cell's links with a script

Most link mistakes don't show in the viewer: the line between two halves looks the same either way round. This
script reads one cell's structure links from the volume's public OData service and prints each link that breaks the
direction rules of the [annotation conventions](../explanation/annotation-conventions.md). It needs no account and
changes nothing. It is a companion to the [review script](review-a-finished-cell.md), which finds pieces, long
jumps and unlinked halves.

1. Install the one package it needs:

   % check: run
   ```console
   python -m pip install requests
   ```

2. Start `python` and paste the script. Change `cell` to your cell; for another volume, change `RC1` in `odata`.
   The type names are RC1's ([Structure types and links](../reference/structure-types-and-links.md)).

   % check: run
   ```python
   import requests

   odata = "https://websvc.codepharm.net/RC1/OData"
   cell = 516

   def get(path, **params):
       return requests.get(f"{odata}/{path}", params=params, timeout=120).json()["value"]

   types = {t["ID"]: t["Name"].strip() for t in get("StructureTypes", **{"$select": "ID,Name"})}
   # RC1's type names; list your volume's own
   presynaptic = {"Ribbon Synapse", "Conventional", "BC Conventional Synapse", "Cistern Pre", "Plaque-like Pre"}
   postsynaptic = {"Postsynapse", "Cistern Post", "Plaque-like Post"}
   two_way = {"Gap Junction", "Adherens"}

   links = get("StructureLinks", **{
       "$filter": f"Source/ParentID eq {cell} or Target/ParentID eq {cell}",
       "$expand": "Source($select=TypeID,ParentID),Target($select=TypeID,ParentID)"})

   for link in links:
       s, t = link["Source"], link["Target"]
       st, tt = types[s["TypeID"]], types[t["TypeID"]]
       what = f"{st} {link['SourceID']} (cell {s['ParentID']}) -> {tt} {link['TargetID']} (cell {t['ParentID']})"
       if st in postsynaptic and tt in presynaptic:
           print("backwards:          ", what)
       if st in presynaptic and link["Bidirectional"]:
           print("synapse two-way:    ", what)
       if st in two_way and tt in two_way and not link["Bidirectional"]:
           print("should be two-way:  ", what)
       if s["ParentID"] == t["ParentID"]:
           print("both on one cell:   ", what)
   print("links checked:", len(links))
   ```

Each line names the two structures and their cells. Press **F11** and type a structure number to go there
([Find a cell](find-a-cell.md)).

## Examples in RC1

These were in RC1 on 2026-12-06; someone may have fixed them since.

**A synapse linked backwards.** For cell 516 (label "RodBC", a rod bipolar cell) the script prints:

```text
backwards:           Postsynapse 39297 (cell 516) -> Conventional 39296 (cell 9260)
```

Conventional synapse 39296 is on amacrine cell 9260 ("yAC Ai"); postsynaptic density 39297 is on cell 516. A
structure link runs from the presynaptic half to the postsynaptic one, so this link says the rod bipolar cell's
postsynaptic density drives the amacrine cell's release site. Every network export reads it as signal flowing from
cell 516 to cell 9260, the opposite of the synapse in the tissue. The fix: press **F11**, type `39296`, right
double-click the link line between the two halves, and choose **Flip Direction**.

A common cause is a pen scribble: it always links from the structure where the stroke starts to the other one, so
a scribble started on the postsynaptic half links backwards. From Viking 1.2.157 the pen's choice button shows the
direction ("Link #S to #T", or "and" for a two-way link); before 1.2.157 start the scribble on the presynaptic
half.

**Both halves on one cell.** For cell 173 ("CBa", an OFF cone bipolar cell) the script prints:

```text
both on one cell:    Ribbon Synapse 11906 (cell 173) -> Postsynapse 11905 (cell 173)
```

The link says cell 173 drives itself. The usual cause is a half given the wrong parent: at "Select Parent
Structure" the cell being traced was clicked, not the partner. Go to 11905 and 11906, see whose membrane each lies
on, and use **Change Parent...** to move the wrong one to that cell. Most links in RC1 with both halves on one cell
join two gap junction or two adherens halves, and some of those may be real contacts between two branches of one
cell, so look before you change anything.

**A two-way junction linked one way.** For cell 173 the script also prints:

```text
should be two-way:   Adherens 20426 (cell 181) -> Adherens 20427 (cell 173)
```

Adherens junctions and gap junctions have no direction
([Annotation conventions](../explanation/annotation-conventions.md)). Right double-click the link and click
**Bidirectional**. Viking makes a two-way link by itself when you drag between two halves of the same type
([Structure types and links](../reference/structure-types-and-links.md)); one-way links like this one are mostly
from older tracing.

<!-- media wanted: a still of RC1 section 268-275 at structures 39296/39297 before and after Flip Direction, with the link line visible; needs runner op menu (record mode saves nothing). -->

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| The link's menu has no **Flip Direction** | The link is two-way; only a one-way link can be flipped. | Click **Bidirectional** to make it one-way, then flip it if it still points the wrong way. |
| A dialog titled **Link deleted, not re-created** after **Flip Direction** or **Bidirectional** | Viking changes a link by deleting it and making a new one; the second step failed. | Draw the link again ([Trace a cell and its connections](trace-a-cell-and-its-connections.md)). |
| `Cannot be the parent: {reason}` on the red line after **Change Parent...** | The structure under the mouse cannot be this type's parent, for example another synapse. | Click the cell itself. |
| The script stops with `KeyError: 'value'` | The OData service answered with an error, for example a wrong volume name. | Open the `odata` URL with `/Structures(<cell>)` in a browser and read the error. |
| The script prints only `links checked:` | No link of this cell breaks a rule the script knows. | Nothing to fix here; run the [review script](review-a-finished-cell.md) for pieces and unlinked halves. |

More messages: [Viking error messages](../reference/viking-error-messages.md).
