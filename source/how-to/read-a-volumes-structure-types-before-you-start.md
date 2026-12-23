---
page-kind: how-to
sources:
  - "James Anderson, review answers 2026-12-07 (structure definitions belong to each lab or project; this site shows them only as examples)"
  - "Viking-Net4.8:Clients/WebAnnotationWPFControls/Forms/StructureTypeManagementForm.xaml (F7 window: type tree, Type ID, General tab with Code, Color, Name, Parent Type, Notes; Link Rules tab with Input, Output, Bidirectional; Apply and Revert)"
  - "Viking-Net4.8:Clients/WebAnnotationWPFControls/Forms/StructureTypeManagerClosePrompt.cs at 1c43f664f (Apply asks first; closing with unapplied changes asks, No discards them; discard failure message; read-only note under the type tree: types need annotate access, link rules need review access)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs (F1 help list, F6 favourites, F7 structure type management)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/StructureTypesTree.cs (Structure Types tab: types nested under their parent type)"
  - "Viking-Net4.8:VikingChangelog.md (1.2.142: Close became Revert and closing asks; 1.2.147: help list shows every hotkey, and keys that cannot work)"
  - "Viking:Servers/AnnotationDatabase/dbo/Tables/StructureType.sql (Name, Code, ParentID, Notes per volume database)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/StructureTypes (ID, Name, Code, ParentID, Notes; 2026-12-06)"
---

# Read a volume's structure types before you start

How to learn, before you trace on a volume, which {term}`structure type`s it has, what each one means there, what it
belongs to, and which key places it.

Each volume keeps its own type list, and the lab or project annotating it decides what each type means and when to
use it ([Structure types belong to the volume](../explanation/annotation-conventions.md#structure-types-belong-to-the-volume)).
The pages on this site use RC1's types as examples; on another volume the same name may mean something else, or the
type may not exist. Ten minutes with the type list saves structures of the wrong type, which Viking cannot retype
later ({ref}`Trace a cell and its connections, "Change a structure's type" <change-a-structures-type>`).

You can do this before your account has annotation rights: reading changes nothing.

## In Viking

1. Open the volume ([Connect to a volume](connect-to-a-volume.md)).
2. Open the **Structure Types** tab in the panel on the left. Each type sits under its parent type: a type under
   **Cell** is a child of a cell, and a type at the top level (no parent type) is saved without a parent, like a
   cell or a [boundary marker](../explanation/boundary-markers.md).
3. Press **F7**: the **Structure Type Manager** window opens. Click a type in the tree on the left. The **General** tab shows:

   | Field | What it tells you |
   | --- | --- |
   | **Type ID** (top right) | The number analyses and scripts use for the type on this volume. |
   | **Code** | The short label Viking draws on the annotation (`C 180`, `R 847`). Not a key. |
   | **Name** | The type's name on this volume. |
   | **Parent Type** | What its structures belong to; Viking asks for a parent structure when you place one ([Child structures](../explanation/annotation-conventions.md#child-structures)). |
   | **Notes** | The volume's own definition: what the type is for and how to place or link it. Many types have none. |

4. Open the **Link Rules** tab for a type you will link: **Input**, **Output** and **Bidirectional** list the types
   this volume records as allowed sources, targets and two-way partners. On the volumes in use these lists are a
   record of intent, not a check, and they may be empty (RC1's are)
   ({ref}`Structure types and links, "Which types may link" <which-types-may-link>`).
5. **Change nothing.** The type list is shared by everyone on the volume. **Apply** asks first ("Save changes to ...?
   The structure type list is shared: this changes it for everyone annotating RC1.") and saves only on **Yes**. If you
   typed in a field by accident, click **Revert**, or close the window and answer **No**: that discards the changes.
   Without annotate access the type fields are read-only, and without review access the link rules are; a grey line
   under the type tree says which.
6. Press **F1** in the viewer. The help list shows the keys this volume's settings file binds, which type each one
   places, and keys that cannot work because another action has them
   ([How a volume's settings file is served](https://github.com/jamesra/Viking/blob/dev/guides/explanation/how-a-volumes-usersettings-xml-is-served-and-updated.md)).
   A type with no key is placed from the **Structure Types** tab
   ([Place a structure type that has no key](place-a-structure-type-that-has-no-key.md)).

## What to settle before you trace

Write the answers down, or ask whoever leads the annotation of the volume:

- **Which type for each thing you will mark**, where two types look alike. Example: RC1 has both **Adherens** and
  **Peri GJ Adherens** for adherens junctions between neurons; a query must then ask for both
  ([Annotation conventions](../explanation/annotation-conventions.md)).
- **Which parent**, where the type list allows a choice. Example: RC1's annotators put Annular Gap Junction under
  the cell, though its parent type is Gap Junction ([Child structures](../explanation/annotation-conventions.md#child-structures)).
- **Which types are not connections**: types whose links record a contact without a signal. Example: RC1's
  **Touch** ([Mark contacts that carry no signal](mark-contacts-that-carry-no-signal.md)).
- **Which types are boundary markers**, and which borders are already marked
  ([Place boundary markers for a layer](place-boundary-markers-for-a-layer.md)).
- **Which labels and tags** the project uses for cell classes and work status
  ([Label, tag and add notes](label-tag-and-note-a-structure.md)).

Where the volume's notes or your project's rules differ from an example on this site, follow the volume and the
project.

## Less common: the list without Viking, from OData

The same list as a table, for any volume with a public OData service. Replace the volume address with yours
([Query annotations with OData](query-annotations-with-odata.md)):

% check: run
```python
import json
import urllib.request

volume = "https://websvc.codepharm.net/RC1"
url = volume + "/OData/StructureTypes?$select=ID,Name,Code,ParentID,Notes"
with urllib.request.urlopen(url, timeout=60) as response:
    types = json.load(response)["value"]

names = {t["ID"]: t["Name"].strip() for t in types}
for t in sorted(types, key=lambda t: t["ID"]):
    parent = names.get(t["ParentID"], "-")
    notes = " ".join((t["Notes"] or "").split())[:70]
    print(f'{t["ID"]:>4}  {t["Name"].strip():<26} {t["Code"].strip():<8} {parent:<18} {notes}')
```

One line per type: ID, name, code, parent type (`-` for none) and the start of its notes. On RC1 the first lines are:

```text
   1  Cell                       C        -
   3  Vessel                     Vessel   -
  28  Gap Junction               G        Cell
```

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| A type named on this site is not in the list | Each volume has its own types. | Ask whoever leads the annotation which type the volume uses instead. |
| **Notes** is empty | Many types have no notes. | Ask whoever leads the annotation of the volume. |
| A key from this site places a different type, or nothing | The volume's settings file binds other keys. | Press **F1** for this volume's keys. |
| "You have unsaved changes to ..." when closing **F7** | A field was changed and not applied. | Click **No** to discard the changes; **Yes** only if you meant them. |
| "... could not be discarded because the server could not be reached." and the window stays open | Viking lost its connection while discarding. | Check the connection, then close the window again and answer **No**. |
| "Structure types are read-only: changing them needs annotate access." (or "Link rules are read-only: ... review access") under the type tree | Your account lacks that access on this volume. | Nothing, if you only read the types. To change them, ask the volume's administrator. |
| The OData address answers 404 or asks for a login | The volume has no public OData service, or it is elsewhere. | Ask the volume's operators for the address, or use **F7**. |
