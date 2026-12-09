---
page-kind: how-to
sources:
  - "viking-net48:Clients/Viking/WebAnnotation/UI/StructureTypesTree.cs at 42aea291e"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/HiddenStructureTypes.cs (HiddenStructureTypeSet: Toggle, SetSubtreeHidden, StateOf Visible/Hidden/Mixed; kept in memory for the session only; ExcludeLocations, ExcludeHits, ExcludeLocationLinks, ExcludeStructureLinks)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/StructureTypesTree.cs (EyeColumnWidth, DrawEye: open, struck through and grey, half-filled pupil; TryToggleEye: left click in the eye column only)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs (hidden types filtered from the locations drawn on this and adjacent sections, location links, structure links and every hit test)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/TemporarilyHiddenAnnotations.cs (Del, Insert and the open eye at the top left act on single annotations, not on types)"
  - "Viking-Net4.8:VikingChangelog.md (1.2.118: Hide structure types with the eye)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/StructureTypes (ParentID tree; 2026-12-06)"
---

# Hide and show structure types

How to hide every annotation of one {term}`structure type` from the section view, and bring it back, with the eye in
Viking's **Structure Types** tab. Use it to see the tissue under dense annotation, for example to hide organelle
circles or gap junctions while you follow a cell's outline.

Hiding changes only what your Viking draws, for this session. Nothing is saved to the server, other annotators see
no change, and every type shows again when Viking restarts.

## Hide a type

1. In the panel on the left of the Viking window, open the **Structure Types** tab. Types are nested under their
   parent type; in RC1 most sit under **Cell**.
2. Find the type. Expand its parent if you need to.
3. Click the eye at the right edge of its row. The eye turns grey and is struck through, and the type's annotations
   leave the view at once. Hold the pointer on the eye for its tooltip: **Hide this type and the types under it**
   when the type is shown, **Show this type and the types under it** when it is hidden.

What leaves the view:

- every location of a {term}`structure` of that type, on the section you view and on the adjacent sections, with its
  label;
- every {term}`location link` with an end on such a location, and every {term}`structure link` with such a structure
  at either end;
- the type's **child types** (the types nested under it in the tab), all of them, at any depth.

Viking also stops picking hidden annotations with the mouse or pen: a click goes to what lies under them, and you
cannot select, move or delete a hidden annotation by mistake.

In RC1, for example, the eye on **Ribbon Synapse** also hides **Ribbon cluster** and **Loop**, and the eye on
**Gap Junction** also hides **Annular Gap Junction** and **GJ Endo**.

```{warning}
The eye on **Cell** hides Cell and every type nested under it, which in RC1 is nearly every type: synapses, gap
junctions, organelles. To hide only the cell outlines, hide **Cell**, then show again each child type you want to
keep ([Hide a parent type but keep one child type](#keep-one-child-type)).
```

## Show a type again

Click the grey, struck-through eye. It opens, and the type and all its child types come back.

A parent whose child types are only partly hidden shows a **half-filled** eye. Clicking it shows the parent and all
its child types.

(keep-one-child-type)=
## Hide a parent type but keep one child type

To hide a parent type but keep one child type visible:

1. Click the parent's eye: the parent and all its child types are hidden.
2. Click the eye of the child type you want back. It and its own child types show again; the parent's eye becomes
   half-filled.

The same works the other way: with all types shown, click the eye of each child type you want out of the way.

## The eye in the tab, and the eyes in the view

Viking has two other eyes, in the view itself. They act on single annotations hidden for a short time, not on types;
**Del** and **Insert** do the same from the keyboard:

| Where | What it hides | How it comes back |
| --- | --- | --- |
| Eye at the right of a row in **Structure Types** | Every annotation of the type and its child types | Click the eye again, or restart Viking. |
| Small eye icon on an annotation, or **Del** over it | That annotation, for the **Hide annotation time** in Annotation Preferences | By itself after that time, **Insert** over it, or the open eye at the top left of the view. |
| Open eye at the top left of the view | Nothing: it shows while single annotations are hidden | Click it to bring back all single annotations; hidden types stay hidden. |

Settings for the single-annotation eyes are in [Viewer and Annotation Preferences](../reference/viewer-and-annotation-preferences.md).
To turn the eye icons on annotations off, choose **Edit → Annotation Preferences → Visuals** and clear **Show hide
(closed eye) buttons on annotations**.

## See what a type's eye will hide

A type's eye also hides every type nested under it. This script reads RC1's public OData service and prints a type
and every type below it, which is the set the eye hides. It needs no account and changes nothing. Change `name` to
the type you want; for another volume, change `RC1` in `odata`.

% check: run
```python
import json
import urllib.request

odata = "https://websvc.codepharm.net/RC1/OData"
name = "Ribbon Synapse"

url = f"{odata}/StructureTypes?$select=ID,Name,ParentID"
with urllib.request.urlopen(url, timeout=120) as response:
    types = json.loads(response.read().decode("utf-8-sig"))["value"]

children = {}
for t in types:
    children.setdefault(t["ParentID"], []).append(t)

def show(t, depth):
    print("  " * depth + f"{t['Name'].strip()} ({t['ID']})")
    for child in sorted(children.get(t["ID"], []), key=lambda c: c["Name"].strip()):
        show(child, depth + 1)

for t in types:
    if t["Name"].strip().lower() == name.lower():
        show(t, 0)
```

For **Ribbon Synapse** it prints the type and the two nested under it; for **Cell** it prints most of the list.

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| Annotations of one type are missing from the view | Its eye, or a parent type's eye, in **Structure Types** is closed. | Click the struck-through or half-filled eye. |
| Almost every annotation is gone | The eye on **Cell** is closed: it hides nearly every type. | Click the **Cell** eye. |
| A structure you just placed does not show | Its type is hidden. | Click the type's eye ([Place a structure type that has no key](place-a-structure-type-that-has-no-key.md)). |
| The open eye at the top left did not bring a type back | That eye restores annotations hidden with **Del** or their own eye icon, not hidden types. | Click the type's eye in **Structure Types**. |
| Clicking a type in the tab hides it instead of selecting it | The click landed in the eye column at the right edge of the row. | Click the type's name. |
| Hidden types are back after Viking restarted | The hidden set is kept only for the session. | Hide them again. |
