---
page-kind: how-to
sources:
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml (G Annotate Gap Junction, Shift+Q Toggle Questionable Tag)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/StructureLink.cs (StructureLinkRefusal: children of one parent may always link; a pair already linked is refused; a link between two halves of the same type is two-way)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/LinkAnnotationsCommand.cs (red line 'Cannot link: ' plus the reason; commit f8c0bd9f0, Viking 1.2.157)"
  - "Viking-Net4.8:Clients/Viking/NGVV/UI/Command/Command.cs (Plus and Minus step one section, Shift+Plus ten)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/TemporarilyHiddenAnnotations.cs and UI/AnnotationOverlay.cs (Del hides the annotation under the mouse for a while, Insert brings it back; nothing is deleted; GoToLocation: F12 and Ctrl+G clear the last edited location; Backspace keeps it)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Location_ViewModelBase.cs (Delete on the right double-click menu removes the location and its links; neighbours are not relinked)"
  - "Viking:AnnotationVizLibODataClient/ODataNeuronFactory.cs (an edge from each link's source parent to its target parent, also when both are one cell)"
  - "connectomes-docs:source/reference/network-export-fields.md (IsLoop)"
  - "connectomes-docs:media/scripts/connectivity_matrix.py (links with PreCell equal to PostCell are dropped), partner_classes.py (Same-cell links column), gap_junction_halves.py (same cell check)"
  - "connectomes-docs:source/how-to/recognise-a-keyhole-and-trace-the-process-through-it.md, trace-a-gap-junction-partner-from-start-to-finish.md, check-that-both-halves-of-a-gap-junction-agree.md, tell-a-crossing-or-touching-process-from-a-branch.md, tell-an-oblique-gap-junction-from-an-adherens-junction.md, split-or-merge-a-cell.md (linked, not repeated)"
  - "connectomes-docs:source/reference/example-volumes.md (rc1-volume-positions-stale)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Structures(593) Label CBb5; Gap Junction 63044 linked two-way to Gap Junction 63043, both on cell 593, sections 233 to 235, Locations(816542) on 234; StructureLinks filtered on Source/ParentID eq Target/ParentID; checked 2026-12-07)"
  - "Papers:32332119.pdf (Sigulinsky et al. 2020, J Neurosci 40:4483-4511: self gap junctions between processes of one neuron, 'sister' branches, e.g. CBb5 593; worth telling apart because they may add little to lateral spread of signals between cells; frequent in CBb4 and CBb4w, rare in other ON cone bipolar classes; counted separately in Fig. 11)"
---

# Link a gap junction between sister branches of one cell

How to record a gap junction whose two sides both belong to one cell, between two of its own branches, and how
analyses leave it out of counts of coupling between cells.

Why it matters: Sigulinsky et al. (2020) call these {term}`self gap junction`s, between {term}`sister branches` of one
neuron, and count them apart from gap junctions between cells, because they may add little to the spread of signals
from cell to cell ([Sigulinsky et al. 2020](https://pubmed.ncbi.nlm.nih.gov/32332119/)). Put one half on a
neighbouring cell by mistake and the cell gains a coupling partner it doesn't have. The reverse also happens: a
"self" gap junction on a cell that was traced into its neighbour hides a real junction between two cells. So first
make sure both branches are the cell's.

This page is the general case. A self gap junction that closes a loop round a thin process of another cell is a
{term}`keyhole`: [Recognise a keyhole and trace the process through it](recognise-a-keyhole-and-trace-the-process-through-it.md).
Gap junctions between two cells: [Trace a gap-junction partner from start to finish](trace-a-gap-junction-partner-from-start-to-finish.md).
The steps are general; RC1 appears only as an example.

## 1. Make sure it is a gap junction

Judge the contact as any gap junction: on a slant it can look like an adherens junction
([Tell an oblique gap junction from an adherens junction](tell-an-oblique-gap-junction-from-an-adherens-junction.md)).
Look for a profile of another cell inside a loop the branches make; if there is one, it is a keyhole (link above).

## 2. Make sure both sides are the same cell

1. Step one section at a time (**+**, **-**) from the contact along each branch, and follow it to where it joins the
   cell: a {term}`branch point` or the soma. Never **Shift+Plus** here.
2. **Both branches reach the cell through membrane you can follow:** sister branches. Go on to step 3.
3. **One branch reaches another soma or another traced cell:** two cells. Trace it as a gap junction between cells
   ([Trace a gap-junction partner from start to finish](trace-a-gap-junction-partner-from-start-to-finish.md)).
4. **One branch joins the cell only through a link where the trace jumps to another profile:** the cell was traced
   into a neighbour. Split it there first ([Split or merge a cell](split-or-merge-a-cell.md);
   [Find where a trace left its cell](find-where-a-trace-left-its-cell.md);
   [Tell a crossing or touching process from a branch](tell-a-crossing-or-touching-process-from-a-branch.md)).
5. **You can't follow a branch back** (it leaves the volume or a section is damaged): place the halves as in step 3,
   press **Shift+Q** over one of them (the Questionable tag), and write in a note which branch you could not follow
   ([Unknown, Questionable or a note](use-unknown-structure-the-questionable-tag-or-a-note.md)).

## 3. Place both halves on the cell

1. On the first section of the contact, place a gap junction half (**G** in many volumes) along one branch's
   membrane, and click the cell as parent.
2. Place the second half along the other branch's membrane at the same contact, and click **the same cell** as
   parent. Each half is on its own branch's side, as for two cells.
3. Continue both halves on every section where the contact shows
   ([Trace a gap-junction partner from start to finish](trace-a-gap-junction-partner-from-start-to-finish.md), steps
   3 and 4).

## 4. Link the halves once

1. With Pen Mode off, drag from one half to the other. Viking lets two children of one cell link, and makes a link
   between two halves of the same type two-way
   ([Links](../explanation/annotation-conventions.md#links)).
2. Right double-click the link: **Bidirectional** is checked.
3. Link once. One structure link covers every section.

The shared parent is the record: any analysis can find the link by comparing the two halves' parents (step 6). If
your volume has a tag or a type for self-contacts, use it as well; read its notes first
([Read a volume's structure types before you start](read-a-volumes-structure-types-before-you-start.md)). A short note
on the cell, with the location number, tells a reviewer who finds the pair in a `same cell` check that you looked
([Label, tag and add notes](label-tag-and-note-a-structure.md)).

Other contacts between sister branches, an adherens junction for example, are placed and linked the same way, with
their own type.

## 5. RC1 example

Cell 593 (`CBb5`), the example of a self gap junction in Sigulinsky et al. (2020), has Gap Junction 63044 linked two-way
to Gap Junction 63043, both on cell 593, sections 233 to 235. Press **F12**, enter `816542` (section 234), and step
from 232 to 236. The label is RC1's ([Which labels to trust](../explanation/which-labels-to-trust.md)).

% check: odata Locations(816542)?$select=ID,ParentID,Z
```json
{"ID": 816542, "ParentID": 63044, "Z": 234}
```

The same-cell links of one cell, from RC1's OData service:
[`StructureLinks?$filter=Source/ParentID eq 593 and Target/ParentID eq 593`](https://websvc.codepharm.net/RC1/OData/StructureLinks?$filter=Source/ParentID%20eq%20593%20and%20Target/ParentID%20eq%20593&$select=SourceID,TargetID,Bidirectional).

Compare positions in Viking, not from exported volume positions, unless they are current; on RC1 they are stale at
the moment ({ref}`RC1 volume positions <rc1-volume-positions-stale>`).

(sister-branch-links-in-analyses)=
## 6. Leave them out of counts between cells

An analysis must decide what to do with same-cell links, and say so: leave them out of coupling between cells, and,
if it counts junction sites per cell, count each once
([Check that both halves of a gap junction agree](check-that-both-halves-of-a-gap-junction-agree.md), "Use it in an
analysis"). Where each tool shows them:

| Where | What a same-cell link looks like | How to leave it out |
| --- | --- | --- |
| Network export | An edge from the cell to itself, `IsLoop` true ([Network export fields](../reference/network-export-fields.md)) | Drop edges with `IsLoop` true |
| OData | A structure link whose source and target have the same `ParentID` | Filter as below |
| This site's [connectivity matrix](../tutorials/build-a-connectivity-matrix.md) script | Already dropped (`connectivity_matrix.py`) | Nothing to do |
| [Find the partner classes of a cell class](find-the-partner-classes-of-a-cell-class.md) | Counted in the `Same-cell links` column | Subtract them, or report them apart |
| [Check that both halves of a gap junction agree](check-that-both-halves-of-a-gap-junction-agree.md) | Listed as `same cell` | Look at each in Viking |

Every same-cell link of one type in a volume (this changes nothing):

```text
<volume>/OData/StructureLinks?$filter=Source/TypeID eq <gap junction type ID> and Source/ParentID eq Target/ParentID&$select=SourceID,TargetID&$expand=Source($select=ParentID)&$count=true
```

For RC1, where Gap Junction is type 28:
[all same-cell gap junction links](https://websvc.codepharm.net/RC1/OData/StructureLinks?$filter=Source/TypeID%20eq%2028%20and%20Source/ParentID%20eq%20Target/ParentID&$select=SourceID,TargetID&$expand=Source($select=ParentID)&$count=true).

## 7. Fix one traced wrong

1. **The second half is on a neighbouring cell, but both branches are this cell's:** move the half to this cell
   ([Fix a synapse half on the wrong cell or of the wrong type](fix-a-synapse-half-on-the-wrong-cell-or-type.md)).
   With **Change Parent...** (Viking 1.2.157) the link stays; if you delete and place the half again, link it again.
2. **Both halves are on this cell, but one branch belongs to a neighbour:** split the cell (step 2, item 4); the half
   goes with the piece it sits on, and the link becomes one between two cells.
3. **A location that must go:** right double-click it and choose **Delete**. Delete removes the location's links and
   does not link its neighbours to each other; link the locations on either side by hand.
4. **A half hidden under the cell's outline:** point at the outline and press **Del**. It hides for a while; nothing
   is deleted. **Insert** over the spot brings it back early.

After a jump with **F12** or **Ctrl+G**, **Enter** places nothing until you place or drag a location: the jump clears
the location Viking continues from. **Backspace** returns to the location you edited last in this session and keeps
it. **Enter** after **Shift+Plus** makes one link across all ten sections; step one section at a time here.

## Troubleshooting

| What you see | Cause | What to do |
| --- | --- | --- |
| `Cannot link: these structures are already linked` (Viking 1.2.157, [not yet released](install-viking.md#viking-versions); before, the line stays white) | The two halves are linked already | Nothing: one link covers every section. |
| A coupling map shows a cell coupled to its own class more than expected | Same-cell links counted as links between cells | Leave them out (step 6). |
| A cell has a gap junction to itself with nothing noted | Sister branches, a keyhole, or a cell traced into its neighbour | Check both branches (step 2) and look inside the loop (step 1). |
| The link's menu shows **Flip Direction** | The link is one-way | Click **Bidirectional**. |
| **Enter** after **F12** adds nothing | The jump cleared the location Viking continues from | Place or drag a location first, or press **Backspace**. |
| The cell is in pieces after you deleted a location | Delete does not relink the neighbours | Link the locations on either side by hand (step 7). |
