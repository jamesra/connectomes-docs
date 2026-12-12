---
page-kind: how-to
sources:
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs (OnKeyUp: releasing Space reloads the annotations hidden while it was held; Del hides the annotation under the mouse for a while, Insert restores; GoToLocation: F12 and Ctrl+G clear the last edited location; Backspace returns to it and keeps it)"
  - "Viking-Net4.8:Clients/Viking/NGVV/UI/Command/Command.cs (Plus and Minus step one section, Shift+Plus and Shift+Minus ten)"
  - "Viking-Net4.8:Clients/Viking/NGVV/UI/Controls/SectionViewerControl.cs (contrast steps, as in judge-a-small-structure-zoom-contrast-and-adjacent-sections.md)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml (Shift+Q Toggle Questionable Tag, Shift+U Toggle Untraceable Tag)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Location_ViewModelBase.cs (Delete on the right double-click menu removes the location and its links; neighbours are not relinked)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/View/LocationLink_ContextMenuView.cs (Delete Link)"
  - "connectomes-docs:source/how-to/trace-across-a-branch-point-and-a-tangential-process.md, judge-a-small-structure-zoom-contrast-and-adjacent-sections.md, trace-a-process-through-a-bundle-of-same-size-neighbours.md, find-two-cells-traced-through-one-profile.md, find-where-a-trace-left-its-cell.md, split-or-merge-a-cell.md, tell-glial-from-neuronal-profiles-by-their-contents.md (linked, not repeated)"
  - "connectomes-docs:source/reference/glossary.md (oblique cut, branch point)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (StructureTypes(229) 'Touch', code Y, child of Cell, empty Notes; most of its structures have a structure link; checked 2026-12-07)"
  - "viking-net48:Clients/Viking/WebAnnotation/ViewModel/LocationLinksMenu.cs at 6f2b4887a"
---

# Tell a crossing or touching process from a branch

How to decide, where a second profile meets the process you are tracing, whether it is a branch of your cell or
another cell's process that crosses or touches it, using the membrane, the contents and the sections on either side.

Why it matters: a branch is linked into the cell; a crossing is not. Link a crossing process and your cell takes
the other cell's whole arbor, with its synapses and partners, from that point on. Miss a real branch and the cell
loses that arbor, and every count and length built on it is short. On one section the two can look the same; across
a few sections they rarely do.

This page is about the decision. How to link a branch once you have decided is in
[Trace across a branch point and a tangential process](trace-across-a-branch-point-and-a-tangential-process.md); how
to keep your place among many same-size processes is in
[Trace a process through a bundle of same-size neighbours](trace-a-process-through-a-bundle-of-same-size-neighbours.md).

(crossing-or-branch-cues)=
## The cues

| Cue | Branch | Crossing or touching process |
| --- | --- | --- |
| Membrane between the two profiles | None where they meet: one membrane round both, and the cytoplasm runs on without a break | Two membranes with a thin gap between them, on at least one section where the contact is cut straight across |
| Sequence of profiles over the sections | One profile, then two that stay two | Two profiles, one wide profile (or two pressed together) for a few sections, then two again |
| Course | The new arm leaves at an angle; the parent keeps its course | Each process keeps the course and width it had before the contact |
| Width where they meet | About one process wide, widening a little into the fork | About as wide as both processes together |
| Contents | Same: cytoplasm density, microtubules, vesicles, mitochondria run into both arms | Often different: one darker or lighter, one with vesicles or {term}`glycogen` and the other without |
| Between them | Nothing | Sometimes a thin glial process, or a junction on the shared membrane: adherens, gap junction or synapse |
| Where it leads | Both arms stay in your cell when followed out | The other process leads to another soma or to another cell's trace (its colour) |

No single cue decides. A membrane seen cleanly on one section outweighs the others: cytoplasm does not cross a
membrane. Where the membrane is cut at a slant it shows as a grey smudge instead of a line (an {term}`oblique cut`),
and a smudge between two profiles is a membrane, not a fork.

A junction on the shared membrane is itself evidence of two membranes: an adherens junction, a gap junction or a synapse
sits between two processes, not inside one. The two are almost always of different cells; a cell that touches
itself is rare, and you see it only after following both processes back.

<!-- media wanted: two strips of five adjacent sections each from a volume listed in reference/example-volumes.md, one through a branch point (one profile, then two) and one through two processes crossing (two, pressed together, two), with the membrane between them visible on the middle section of the second; captioned still at 1280 px, made like media/scripts/small_structure_figures.py. -->

## 1. Stop before you place on the meeting section

When the arrow circle of your last location sits over two profiles, or over one profile wider than your process,
place nothing yet. One wrong link carries the rest of another cell into yours.

1. Zoom in (**PgUp**, one step per press) to full resolution.
2. Hold **Space** to hide the annotations and see the membranes under them. Let go to bring them back.
3. Brighten or darken the image (**Ctrl+Shift+=**, **Ctrl+Shift+Minus**; **Ctrl+Shift+0** resets) until the
   membranes stand out
   ([Judge a small structure](judge-a-small-structure-zoom-contrast-and-adjacent-sections.md)).
4. Look for the membrane between the two profiles on this section.

## 2. Read the sections on either side

1. Step back one section at a time (**-**), three to five sections, without placing anything. Count the profiles and
   note their width, course and contents.
2. Step forward one section at a time (**=**) the same distance past the meeting section. Never **Shift+=** here:
   it jumps over the sections that decide the question.
3. Find the section where the contact is cut most nearly straight across, so the membrane between the profiles is a
   sharp line. One such section is enough to see a membrane.
4. Compare with the table: one profile turning into two that stay apart is a fork; two that press together and part
   again, each on its own course, are two processes.

## 3. Follow both arms when the sections don't decide

1. Follow each arm a few more sections, one at a time, still placing nothing.
2. If one arm reaches another cell's trace, another soma, or a process whose contents differ, it is not yours.
3. If both arms carry on and you still can't tell, follow each to where it is clear and work back towards the meeting
   point. Where both traces stay inside one membrane all the way back, it is a branch.
4. If you still can't decide, stop at the last location you are sure of: press **Shift+Q** over it (the Questionable
   tag) and write in the cell's notes which location, on which section, and what you saw
   ([Unknown, Questionable or a note](use-unknown-structure-the-questionable-tag-or-a-note.md)).

## 4. Record what you found

- **A branch:** the last one-profile location is the {term}`branch point`. Link both arms to it, the second with a
  drag from its arrow circle
  ([Trace across a branch point and a tangential process](trace-across-a-branch-point-and-a-tangential-process.md)).
- **A crossing or touching process:** trace your process through the contact, one location per section, each circle
  inside your own membrane. Leave the other process out; if it belongs to a traced cell, its circles and yours sit
  side by side, not over each other.
- **A junction where they touch:** mark it with the type your volume uses for that contact, with a half on each cell
  and a structure link between the halves, never a location link
  ([Mark contacts that carry no signal](mark-contacts-that-carry-no-signal.md),
  [Trace a gap-junction partner from start to finish](trace-a-gap-junction-partner-from-start-to-finish.md)).
  Some volumes have a type for a plain contact with no junction; RC1, for example, has one named **Touch**, with no
  notes on what it is for. Read your volume's type notes before you use such a type
  ([Read a volume's structure types before you start](read-a-volumes-structure-types-before-you-start.md)).
- **A glial process between them:** it settles the question; see
  [Tell glial from neuronal profiles by their contents](tell-glial-from-neuronal-profiles-by-their-contents.md).

## 5. Check and fix

1. Run [Find two cells traced through one profile](find-two-cells-traced-through-one-profile.md) and
   [Find where a trace left its cell](find-where-a-trace-left-its-cell.md). A crossing linked as a branch shows in
   one or both.
2. **A crossing linked into your cell:** if only a few locations went wrong, right double-click a location the wrong link joins, point at
   **Links**, choose the wrong partner's row and then **Delete Link**, then delete the wrong locations (right double-click, **Delete**). Delete removes a
   location's links and does not link its neighbours, so link the right locations by hand. If the trace went on in
   the other process for many sections, split the cell at the wrong link
   ([Split or merge a cell](split-or-merge-a-cell.md)).
3. **A branch missed:** go to the section after the branch point and drag from the branch point's arrow circle to
   the missed arm.
4. **A large outline hides the profile you need:** point at it and press **Del**. It hides for a while; nothing is
   deleted. **Insert** over the spot brings it back sooner.

After a jump (**F12**, **Ctrl+G**), [Where Enter and F3 continue from](../reference/viking/client/shortcuts.md#where-enter-and-f3-continue-from) says what **Enter**, **F3**, a click on empty tissue and **Backspace** do.

## Troubleshooting

| What you see | Cause | What to do |
| --- | --- | --- |
| After a "branch", one arm is darker or holds glycogen, and the other doesn't | Two processes, not a fork | Look for the membrane on the sections round the meeting point (step 2); delete the wrong link (step 5). |
| A "branch" goes on to a soma that is not your cell's | A crossing linked as a branch | Split at the link to the other process (step 5). |
| Two profiles merge for one section only, then part | A contact cut at a slant, or a damaged section | Read the sections on either side (step 2); [Recognise damaged and missing sections](recognise-damaged-and-missing-sections-while-tracing.md). |
| A grey band lies between the two profiles, with no sharp line | A membrane cut at a slant | Treat it as a membrane; find a section where it is cut straight across. |
| A "branch" loops back and joins your cell again a few sections later | Usually two processes of different cells side by side; rarely a loop of one cell | Check for a membrane along the loop; if there is one, they are two cells. |
| Your cell gains partners of a class it should not have, after a contact | A crossing linked in | Find the contact with the scripts in step 5 and fix it. |
| **Enter** after **F12** adds nothing | The jump cleared the location Viking continues from | Place or drag a location first, or press **Backspace**. |
