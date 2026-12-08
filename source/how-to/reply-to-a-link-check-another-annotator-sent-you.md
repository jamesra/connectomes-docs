---
page-kind: how-to
sources:
  - "Viking-Net4.8:Clients/Viking/NGVV/Util/Util.cs (CoordinatesToCopyPaste: the Ctrl+C position text)"
  - "Viking-Net4.8:Clients/Viking/NGVV/UI/Forms/GoToLocationForm.cs (Ctrl+V in Go to location fills X, Y, Z, downsample from pasted text)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml (Toggle Questionable Tag: Tag Questionable, Value @Username, Shift+Q)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs (OnToggleLocationTag: acts on the location under the mouse; @Username stores the signed-in user name)"
  - "Viking-Net4.8:Servers/AnnotationService/AnnotationService/Service/Types/LocationExtensions.cs (Sync sets Username: saving a tag makes you the location's Last Editor)"
  - "connectomes-docs:source/how-to/ask-another-annotator-to-check-a-link-on-their-cell.md (the request this page answers; its message and note line)"
  - "connectomes-docs:source/how-to/move-or-delete-an-annotation-another-annotator-made.md, fix-a-synapse-half-on-the-wrong-cell-or-type.md, use-unknown-structure-the-questionable-tag-or-a-note.md, settle-a-volumes-questionable-locations.md, trace-a-cell-and-its-connections.md, share-a-location.md, label-tag-and-note-a-structure.md (linked, not repeated)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Locations 1318031 and 274702; Structures 96012, 14153 and their cells; StructureLinks of both; Location Tags; 2026-12-07)"
  - viking-net48:Clients/Viking/NGVV/UI/Forms/GoToLocationForm.Designer.cs at 1a5191e21
---

# Reply to a link check another annotator sent you

How to answer when another annotator asks you to check a {term}`structure link` they made to a cell you trace: find
the spot from the numbers they sent, decide from the tissue, fix your own side or answer, and leave their side to them.

Why it matters: the link counts as a connection in your cell too. You know your cell's processes best, so you can
tell fastest whether the half on your cell sits on the right process and faces their half. A quick, clear answer
settles one {term}`Questionable` location; a silent fix leaves them unable to close it.

The other side of this exchange is
[Ask another annotator to check a link on their cell](ask-another-annotator-to-check-a-link-on-their-cell.md).

## 1. Open the spot

The message should give the volume, the link's two half numbers, a location number on each half, and a position.

1. Open the volume they named. Location numbers belong to one volume.
2. Press **F12**, type a location number from the message and press **Enter**. Viking centres on it. Do the same for
   the other location. Or press **Ctrl+G**, **Ctrl+V** to paste the position, and **Go**
   ([Share a location](share-a-location.md)).
3. Right double-click the location on your cell's side, **Properties**. Check that its structure belongs to your cell:
   the half's parent is the cell number you trace.

If the message has only labels or a description, ask for numbers before you look: a label can belong to several cells.

### Or let a script read the numbers

This read-only script reads the volume's public {term}`OData` service and prints, for the locations they sent, the
half and cell each is on, the link between the halves, the sections each half spans, and every Questionable tag on
the halves, marked as yours or someone else's. It prints no user names, so you can paste its output into your reply.

% check: run
```console
python -m pip install requests
```

Set `me` to the user name you sign in to Viking with, and `sent` to the location numbers in the message. For another
volume, change `RC1` in `odata`.

% check: run
```python
import requests
from xml.etree import ElementTree

odata = "https://websvc.codepharm.net/RC1/OData"
me = "<user name>"            # the user name you sign in to Viking with
sent = [1318031, 274702]      # the location numbers in the message


def get(path, params=None):
    """One read from the OData service. An error names the kind of query, never its address."""
    try:
        r = requests.get(f"{odata}/{path}", params=params, timeout=120)
        r.raise_for_status()
    except requests.RequestException as e:
        raise RuntimeError(f"the OData service did not answer a {path.split('(')[0]} query"
                           f" ({type(e).__name__}); check the volume name and the numbers") from None
    return r.json()


def questionable(tags):
    """The Questionable tag's stored user name, '' if it stored none, None if there is no tag."""
    try:
        for a in ElementTree.fromstring(tags).iter("Attrib"):
            if a.get("Name") == "Questionable":
                return a.get("Value") or ""
    except (ElementTree.ParseError, TypeError):  # no tags, or a broken tag field
        pass
    return None


def describe(sid):
    """A structure's type, and the number and label of the cell it is on (itself, for a cell)."""
    s = get(f"Structures({sid})", {"$select": "ID,ParentID,Label", "$expand": "Type($select=Name)"})
    cell = get(f"Structures({s['ParentID']})", {"$select": "ID,Label"}) if s["ParentID"] else s
    return s["Type"]["Name"].strip(), cell["ID"], (cell["Label"] or "").strip(), s["ParentID"] is not None


halves = set()
for loc_id in sent:
    loc = get(f"Locations({loc_id})", {"$select": "ID,ParentID,Z"})
    kind, cell, label, is_half = describe(loc["ParentID"])
    if is_half:
        print(f"location {loc_id}: section {loc['Z']:g}, on {kind} {loc['ParentID']} of cell {cell} {label}")
        halves.add(loc["ParentID"])
    else:
        print(f"location {loc_id}: section {loc['Z']:g}, on cell {cell} {label} itself, not on a half")

if halves:
    flt = " or ".join(f"SourceID eq {h} or TargetID eq {h}" for h in sorted(halves))
    for k in get("StructureLinks", {"$filter": flt, "$select": "SourceID,TargetID,Bidirectional"})["value"]:
        a, b = describe(k["SourceID"]), describe(k["TargetID"])
        arrow = "<->" if k["Bidirectional"] else "->"
        print(f"link: {a[0]} {k['SourceID']} on cell {a[1]} {arrow} {b[0]} {k['TargetID']} on cell {b[1]}")

tagged = 0
for h in sorted(halves):
    locs = get("Locations", {"$filter": f"ParentID eq {h}", "$select": "ID,Z,Tags"})["value"]
    zs = sorted(q["Z"] for q in locs)
    print(f"{h}: {len(locs)} locations, sections {zs[0]:g}-{zs[-1]:g}")
    for q in sorted(locs, key=lambda q: q["Z"]):
        value = questionable(q["Tags"])
        if value is not None:
            tagged += 1
            whose = "yours" if value == me else "no name stored" if value == "" else "someone else's"
            print(f"  Questionable on location {q['ID']}, section {q['Z']:g}: {whose}")
print(f"Questionable tags on these halves: {tagged}")
```

It prints, for the RC1 link from conventional synapse 96012 to postsynaptic half 14153 (checked 2026-12-07):

```text
location 1318031: section 234, on Conventional 96012 of cell 96011 AC
location 274702: section 234, on Postsynapse 14153 of cell 180 CBb6
link: Conventional 96012 on cell 96011 -> Postsynapse 14153 on cell 180
14153: 19 locations, sections 228-239
96012: 19 locations, sections 228-239
Questionable tags on these halves: 0
```

% check: odata Locations(274702)?$select=ID,ParentID
```json
{"ID": 274702, "ParentID": 14153}
```

The type names and labels are RC1's. A tag that Viking saved with a user name is marked `yours` or `someone else's`;
a tag saved without one says `no name stored`.

## 2. Decide from the tissue

Look at the contact on every section where the two halves face each other, not only the one in the message.

1. Step through the sections of both halves with **Plus** and **Minus**, one section at a time, and one section
   beyond each end.
2. On each section, check three things:
   - your half lies on your cell's membrane, on the process you traced there;
   - the two halves face each other across the cleft;
   - your half's type fits what you see (for a synapse: vesicles on the presynaptic side, a density on the
     postsynaptic side).
3. Read their note if they put one on their half: right double-click a location of their half, **Properties**,
   **Notes** tab. It says what they doubt.

## 3. Fix your side, or answer

You change only what is on your cell. Their half, and the tag on it, belong to them.

| What you find | What you do on your cell | What you tell them |
| --- | --- | --- |
| The link and both halves are right | Nothing. | "Checked: right", with the sections you looked at. |
| Your half is on the wrong process of your cell, or on a neighbour | Move it, or use **Change Parent...** to put it on the right structure ([Fix a synapse half on the wrong cell or of the wrong type](fix-a-synapse-half-on-the-wrong-cell-or-type.md)). | What you moved, with the half's number. |
| Your half is the wrong type | Replace it with a half of the right type ([Fix a synapse half on the wrong cell or of the wrong type](fix-a-synapse-half-on-the-wrong-cell-or-type.md), "Replace a half of the wrong type"). The old half's links don't carry over: link the new half to their half again. | The old and new type and half number. |
| Their half is on the wrong process, or the halves never face each other | Nothing on their side. | What you see and where: the section and a position (**Ctrl+C**). They move their half or delete the link. |
| There is no contact at all | Nothing; don't delete the link yourself. | That you see no contact, and on which sections you looked. They delete the link. |
| You can't tell either | Nothing. | Why you can't tell. The doubt goes to a reviewer ([Settle a volume's Questionable locations](settle-a-volumes-questionable-locations.md)). |

Don't tag, retype or move a location on their side. Saving any change to a location, a tag included, makes you its
**Last Editor**, and then nobody can see who drew it. If you are sure a change on their side is needed and they
can't be reached, follow
[Move or delete an annotation another annotator made](move-or-delete-an-annotation-another-annotator-made.md).

## 4. Close your side

1. If the script, or the label under a location, shows a **Questionable** tag on your half:
   - marked `yours`: you placed it. Put the mouse on that location and press **Shift+Q** to remove it, if the doubt is
     settled.
   - marked `someone else's` or `no name stored`: leave it. Its owner removes it, or a reviewer settles it.

   Their own tag, on their half, stays for them to remove when they read your answer.
2. If you changed anything on your cell, add a line to your cell's notes: right double-click a location of your cell,
   **Properties**, **Notes** tab, a line at the end:

   ```text
   <date>: link <source half> -> <target half> checked on request. <what you found>; <what you changed>.
   ```

   Use half and location numbers, not names. More on notes:
   [Label, tag and add notes](label-tag-and-note-a-structure.md).
3. Send your answer the way the question came (chat or email): the link's two numbers, what you found, and what you
   changed. Use numbers, so they can open each spot with **F12**.

## Troubleshooting

| What you see | Cause | What to do |
| --- | --- | --- |
| **F12** box: `Location ID {number} was not found in volume {volume}.` | Another volume is open, or the location was deleted since | Open the volume they named; if it is open, ask for the location again. |
| `location ...: ... on cell ... itself, not on a half` | They sent a location of the cell, not of a synapse or gap junction half | Ask for a location of the half, or find the half on the cell's **Child Structures** tab. |
| No `link:` line | The halves aren't linked, or the link was deleted since they asked | Tell them; check the half numbers with them. |
| `RuntimeError: the OData service did not answer a Locations query (HTTPError); ...` | A wrong volume name in `odata`, or a location number that doesn't exist | Check both; numbers are per volume. |
| Every tag shows `someone else's`, though you placed one | `me` is not your user name exactly as you sign in | Set `me` to your sign-in name. |
| **Shift+Q** adds a tag instead of removing it | The mouse was on another location | Press **Shift+Q** again to undo it, then point at the tagged location. |
