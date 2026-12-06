---
page-kind: how-to
sources:
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/StructureTypesTree.cs (ExtensionTab, TryToggleEye)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/HiddenStructureTypes.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/StructureType.cs (ContextMenu)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/StructureTypeStructuresPage.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/StructureChildStructuresPage.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Controls/ListStructures.cs (OnObjectDoubleClick)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/StructureLocations/StructureRow.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/StructureLocations/ODataListLoad.cs
  - Viking-Net4.8:Clients/Viking/NGVV/UI/Controls/ObjectListView.cs (OnColumnClick)
---

# List the structures of a type, or a cell's children

How to see every cell (or every synapse, gap junction, ...) of one {term}`structure type` in a volume, or every
child structure of one cell, as a table you can sort and jump from.

Use it to find work: cells of a class with no label, cells tagged `Needs Work`, a cell's synapses with no partner
link. To go to one structure whose number you know, use [Find a cell](find-a-cell.md) instead.

## List every structure of a type

1. In the panel on the left of the Viking window, open the **Structure Types** tab. It shows the volume's types as a
   tree: child types (synapses, gap junctions, ...) sit under the type they belong to.
2. Right-click a type and click **Properties**.
3. Open the **Structures** tab. Rows arrive a page at a time; the line above the table reads `Loading structures...`
   with the count so far, then the total.
4. Click a column header to sort by it; click it again to reverse the order.
5. Double-click a row to go to that structure: Viking goes to its location nearest the middle of the structure.

The columns are **Label**, **ParentID**, **Last Editor**, **Num Links**, **Verified**, **Confidence**,
**Attributes** (the tags, as `Name: Value`, separated by commas), **Notes** and **Type**. What each holds:
[Annotation records](../reference/annotation-records.md); how to set them:
[Label, tag and add notes](label-tag-and-note-a-structure.md).

For example, to find the cells still marked `Needs Work`, list the **Cell** type and sort by **Attributes**.

## List a cell's child structures

1. Right double-click any location of the cell and click **Properties**. A middle double-click opens the same menu
   (on a pen, a side button set to **Middle Click**: [Set up a pen tablet](set-up-a-pen-tablet.md)).
2. Open the **Child Structures** tab. It lists the cell's synapses, gap junctions and other children with the same
   columns.
3. Sort by **Type** to group them, or by **Num Links** to find children with no structure link (`0`): a synapse half
   with no link to its partner is missing from every network export.
4. Double-click a row to go to that child.

To list a cell's {term}`location`s instead, and find its unfinished branches, use the **Locations** tab
({ref}`find-unfinished-branches`).

Why it matters: these tables read the same records the exports do, so a gap you find here (an unlabelled cell, an
unlinked synapse) is a gap in the circuit someone will analyse.

## Hide a type in the view

Each type in the **Structure Types** tab has an eye at the right edge. Click it to hide every annotation of that type
from the section view; Viking also stops picking them with the mouse. Clicking a parent type's eye hides or shows all
its child types too; a half-filled eye means some children are hidden. Click again to show them.

This only changes your view, for this session: nothing is saved to the server, and the types return when Viking
restarts.

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| `This annotation server has no OData service to list structures from.` | The volume's annotation server has no OData endpoint, so Viking cannot list rows. | Use [Find a cell](find-a-cell.md) for single structures; tell the volume's administrator. |
| `Could not load the structures: {reason}.` or `Loaded {n} structures, then the rest failed: {reason}.` with **Retry** | The connection to the server failed or timed out; rows that arrived stay listed. | Click **Retry**. |
| Annotations of a type are missing from the view | Its eye in **Structure Types** is closed. | Click the eye to show the type again. |
| **Go to Structure**: `Structure {id} has no locations to go to.` | The structure has no locations, for example its last one was deleted after the list loaded. | Close and reopen the tab to reload the list. |
| **Go to Structure**: `Could not load location {location} of structure {id}.` | The location was deleted or the server did not answer. | Try again; reopen the tab to reload the list. |
