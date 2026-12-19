---
page-kind: how-to
sources:
  - "Viking-Net4.8:Clients/Viking/NGVV/Util/Util.cs (CoordinatesToCopyPaste: the Ctrl+C position text, X Y Z DS with a decimal point)"
  - "Viking-Net4.8:Clients/Viking/NGVV/UI/Forms/GoToLocationForm.cs (Ctrl+V in Go to location fills X, Y, Z, downsample from pasted text)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Location_ViewModelBase.cs (Copy Location ID: {ID})"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml (Toggle Questionable Tag: Tag Questionable, Value @Username, Shift+Q)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs (OnToggleLocationTag: acts on the location under the mouse, else nothing)"
  - "Viking-Net4.8:Servers/AnnotationService/AnnotationService/Service/Types/LocationExtensions.cs (Sync sets Username: a tag saved on a location makes you its Last Editor)"
  - "connectomes-docs:source/how-to/review-the-links-you-made-to-other-annotators-cells-this-week.md, move-or-delete-an-annotation-another-annotator-made.md, share-a-location.md, use-unknown-structure-the-questionable-tag-or-a-note.md, label-tag-and-note-a-structure.md, settle-a-volumes-questionable-locations.md, trace-a-cell-and-its-connections.md (linked, not repeated)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (StructureLinks of 96012; Structures 96012 and 14153 with Type and parent Label; their Locations by section; 2026-12-07)"
  - viking-net48:Clients/Viking/NGVV/UI/Forms/GoToLocationForm.Designer.cs at 1a5191e21
---

# Ask another annotator to check a link on their cell

How to ask the annotator who traces a cell to check a {term}`structure link` you made to it: what to mark on your
side, what to send, and how to close the question when they answer.

Why it matters: a link between your cell and theirs is a connection in both cells. If the half on their cell is on
the wrong process, of the wrong type, or faces your half on no section, their cell gains a partner the tissue doesn't
have. They know their cell best, so they can settle it fastest, but only if the question reaches them with enough to
find the spot in one step.

To list the links you made to others' cells, run
[Review the links you made to other annotators' cells this week](review-the-links-you-made-to-other-annotators-cells-this-week.md).
To fix someone else's annotation yourself, see
[Move or delete an annotation another annotator made](move-or-delete-an-annotation-another-annotator-made.md).

## When to ask

Ask when the link touches a cell someone else traces and any of these holds:

- you are not sure the half on their cell belongs to that cell, or is the right type;
- you placed the half on their cell yourself;
- their cell carries their `In Progress` tag: they may be changing that part now.

Who traces the cell: [Move or delete an annotation another annotator made](move-or-delete-an-annotation-another-annotator-made.md),
"Find out who made it and whether they are still on it".

## 1. Mark the doubt on your half

Put the doubt where reviewers can list it, on your own side of the link.

1. Go to your half on the section where you doubt most. Put the mouse on that location and press **Shift+Q**.
   Viking adds `Questionable: <your user name>` to the location and saves at once.
2. Right double-click a location of your half, **Properties**, **Notes** tab. Add a line at the end:
   - the date;
   - the link: your half's number, the direction, and their half's number;
   - what you doubt, in a few words;
   - the position: put the mouse on the contact, press **Ctrl+C**, and paste it here with **Ctrl+V**.
3. Click **OK**.

A note line has this form (the parts in `< >` are yours):

```text
<date>: link <your half> -> <their half>. <what you doubt>; asked the cell's tracer. <position from Ctrl+C>
```

The tag carries your user name, so the note doesn't need it. Don't tag or edit the location on their cell: saving a
tag makes you its **Last Editor**, and then nobody can see who drew it.

More on the tag and the note: [Unknown, Questionable or a note](use-unknown-structure-the-questionable-tag-or-a-note.md),
"Tag a doubtful location Questionable".

## 2. Collect what to send

Send numbers, not descriptions. Each one opens the spot in one step.

| What | Where you get it |
| --- | --- |
| The volume's name | Location numbers and positions belong to one volume. |
| The link: both half numbers, in its direction | The cells' **Child Structures** tab, **Name** column; or the script below. |
| A location of each half, on one section where they face each other | Right double-click the location, **Copy Location ID**. They open it with **F12**. |
| The position of the contact | Mouse on it, **Ctrl+C**. They open it with **Ctrl+G**, **Ctrl+V**, **Go** ([Share a location](share-a-location.md)). |
| The sections each half is on | The half's **Locations** tab, **Section** column. |
| What you doubt, in one line | Your note. |
| What you tagged | "Questionable on location ... of my half". |

Refer to cells, halves and locations by number. A number stays right when a label changes.

### Or let a script collect it

This read-only script reads the volume's public {term}`OData` service and prints the message. It needs no Viking and
changes nothing. Set `source` and `target` to the link's two halves, source first.

% check: run
```console
python -m pip install requests
```

% check: run
```python
import requests

odata = "https://websvc.codepharm.net/RC1/OData"
volume = "RC1"
source, target = 96012, 14153  # the link's two halves, source first


def get(path, params=None):
    """One read from the OData service. An error names the kind of query, never its address."""
    try:
        r = requests.get(f"{odata}/{path}", params=params, timeout=120)
        r.raise_for_status()
    except requests.RequestException as e:
        raise RuntimeError(f"the OData service did not answer a {path.split('(')[0]} query"
                           f" ({type(e).__name__}); check the volume name and the numbers") from None
    return r.json()


def half(sid):
    """A half's type, its cell and the cell's label, and one location per section."""
    s = get(f"Structures({sid})", {"$select": "ID,ParentID", "$expand": "Type($select=Name)"})
    cell = get(f"Structures({s['ParentID']})", {"$select": "ID,Label"})
    locs = get("Locations", {"$filter": f"ParentID eq {sid}", "$select": "ID,Z,VolumeX,VolumeY"})["value"]
    by_z = {}
    for loc in sorted(locs, key=lambda q: q["ID"]):
        by_z.setdefault(loc["Z"], loc)
    return s["Type"]["Name"].strip(), cell["ID"], (cell["Label"] or "").strip(), by_z


s_type, s_cell, s_label, s_locs = half(source)
t_type, t_cell, t_label, t_locs = half(target)
both = sorted(set(s_locs) & set(t_locs))
print(f"Volume {volume}. Please check this link on your cell.")
print(f"Link: {s_type} {source} on cell {s_cell} {s_label} -> {t_type} {target} on cell {t_cell} {t_label}")
print(f"{s_type} {source}: sections {min(s_locs)}-{max(s_locs)}; "
      f"{t_type} {target}: sections {min(t_locs)}-{max(t_locs)}")
if both:
    z = both[len(both) // 2]
    a, b = s_locs[z], t_locs[z]
    print(f"On section {z}: location {a['ID']} ({source}) faces location {b['ID']} ({target}).")
    x, y = (a["VolumeX"] + b["VolumeX"]) / 2, (a["VolumeY"] + b["VolumeY"]) / 2
    print(f"Position: X: {x:.1f}\tY: {y:.1f}\tZ: {z}\tDS: 1.00")
else:
    print("The two halves share no section: say which sections each is on.")
```

It prints, for the RC1 link from conventional synapse 96012 to postsynaptic half 14153 (checked 2026-12-07):

```text
Volume RC1. Please check this link on your cell.
Link: Conventional 96012 on cell 96011 AC -> Postsynapse 14153 on cell 180 CBb6
Conventional 96012: sections 228-239; Postsynapse 14153: sections 228-239
On section 234: location 1318031 (96012) faces location 274702 (14153).
Position: X: 54229.6	Y: 49975.7	Z: 234	DS: 1.00
```

% check: odata Structures(14153)?$select=ID,ParentID
```json
{"ID": 14153, "ParentID": 180}
```

The type names and labels are RC1's. The position is halfway between the two locations, from their stored
{term}`volume space` positions; if it lands beside the contact, use the location numbers. For another volume,
change `RC1` in `odata` and `volume`. The script prints no user names or tags, so you can paste its output anywhere.

## 3. Send it

1. Paste the numbers into a message the way your team talks (chat or email). Add your one-line doubt, and that your
   half is tagged Questionable.
2. If they can't be reached, or the cell has no active tracer, leave the request on their cell instead:
   [Move or delete an annotation another annotator made](move-or-delete-an-annotation-another-annotator-made.md),
   "Ask, or leave a note".

## 4. Close it when they answer

| They answer | What you do |
| --- | --- |
| The link and both halves are right | Put the mouse on your tagged location and press **Shift+Q** again to remove the tag. Add a line to your note, such as `checked by the cell's tracer` with the date. |
| Their half is on the wrong process | They move it or use **Change Parent...** on their cell. Then check that your half still links to the right half, and remove your tag. |
| The link is wrong | Delete it (right double-click the link, **Delete**; [Trace a cell and its connections](trace-a-cell-and-its-connections.md), "Fix mistakes"), link the right half if there is one, remove the tag, and note what changed. |
| They can't tell either | Leave the tag and add their reason to your note. A reviewer settles it with the others ([Settle a volume's Questionable locations](settle-a-volumes-questionable-locations.md)). |

## Troubleshooting

| What you see | Cause | What to do |
| --- | --- | --- |
| **Shift+Q** shows no tag | The mouse was not on a location of your half when you pressed it | Point at the location's shape and press it again. |
| Their **F12** box: `Location ID {number} was not found in volume {volume}.` | They opened another volume, or the location was deleted since | Send the volume name; look the location up again. |
| `RuntimeError: the OData service did not answer a Structures query (HTTPError); ...` | A wrong volume name in `odata`, or a half number that doesn't exist | Check both; the numbers are per volume. |
| `The two halves share no section` | The halves don't face each other on any section | Say so in your message: it may be the error to check ([Check that linked halves sit on sections near each other](check-that-linked-halves-sit-on-sections-near-each-other.md)). |
| The pasted position lands a little beside the contact | Volume positions are a stored cache, and the midpoint of two shapes is not on either | Send the location numbers too; they always open the right shape. |
