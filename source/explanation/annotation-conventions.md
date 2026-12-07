---
page-kind: explanation
sources:
  - "connectomes-docs:source/reference/viking/client/VikingUsage_MarshakLab2014.pdf (pages 7, 9, 11, 13-18; read 2026-12-06)"
  - "connectomes-docs:source/reference/viking/client/useage.rst (who organized the guide)"
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml (default create actions, shapes, tags and keys)
---

# Annotation conventions

The rules annotators have followed when tracing in Viking, as written in the lab's annotation guide, and the defaults
Viking applies today.

Conventions matter because the analyses read the annotations as data. A cell's shape and size are measured from
where its locations sit, its branches from how they are linked, and its synapses from which cells the synapse halves
are attached to. If annotators place and link annotations the same way, cells traced by different people can be
compared.

## Where the rules come from

The rules quoted below are from the Viking usage guide organized by Andrea Bordt (Marshak lab, 2014), based on the
Marc lab's Connectomics Annotation Fest 2012 material:
{download}`VikingUsage_MarshakLab2014.pdf <../reference/viking/client/VikingUsage_MarshakLab2014.pdf>`.
The guide calls a circle annotation a "disc" and a section a "slice".

The guide describes Viking as it was then. The rules still stand; the keys, menus and shapes it names have changed.
How to do each step in current Viking is in [Trace a cell and its connections](../how-to/trace-a-cell-and-its-connections.md)
and [Keyboard shortcuts](../reference/viking/client/shortcuts.md).

## Cells

**Where to place a disc.** "Annotate at the center of mass of a cell without exceeding the bounds of the plasma
membrane – even for oddly-shaped or uneven cells." (p. 18.) Discs are used to build the cell's 3D shape, so "it is
important to place discs with as much accuracy as possible" (p. 16).

**One disc per section.** "In general, a single contour should contain only one linked disc on a slice but there are
exceptions: very large tangential processes, rapidly narrowing tangential processes and branches are the prime
instances." (p. 11.)

**Which sections.** "Viking! prefers that discs for a given cell be placed on alternating slices." (p. 9.) The guide
names two approaches (p. 9):

- **"Hopscotch"**, to illustrate longitudinal cells: a process that runs along the section plane is marked by discs
  that step along it from one section to the next.
- **"Stack of Coins"**, to illustrate varicosities and similar swellings: discs one above the other, one per section.

**Damaged sections.** "Some slices may have defects that prevent finding your cell. Skip to the next good slice,
left click and drag a disc. It will be automatically linked to the previous disc." (p. 11.) For how Viking shows
damaged sections today, see [Handle damaged and missing sections](../how-to/handle-damaged-and-missing-sections.md).

**Branches.** A branch is an exception to the alternating-section preference (p. 16). "The way to decide which disc
to link a new one to (in this case for a branch point) is to follow the shape of the cell within the volume."
(p. 16.) The guide's advice: "survey a contour before annotating so that one formulates a plan for annotation and
avoids surprises" (p. 18).

**Label.** After placing a cell's first disc, open its properties "and give it a Label" (p. 11). The guide refers to
an "Approved Label List later in this document", which is not in the copy on this site. How to set a label:
[Label, tag and add notes](../how-to/label-tag-and-note-a-structure.md).

**Fixing errors.** "If you make an error you can delete one or more discs individually." Links "may be broken and
require remapping". (p. 11.)

## Synapses, gap junctions and other child structures

The guide's summary (p. 15):

> - Cells are parents.
> - Synapses, gap junctions, etc. are children belonging to their associated parent.
> - To annotate a child structure, the associated parent must be annotated.
> - Each child structure must be linked to a parent.
> - Annotate child structures in all slices in which they appear.

"Standalone child structures are not allowed. Synapses are bipartite structures that require two cells for
completion. If there is only one cell, you can only create half of the synapse." (p. 14.) Each half is a child of
its own cell: for a conventional synapse, the presynaptic half on the presynaptic cell and the postsynaptic density
on the postsynaptic cell (p. 14).

**Direction.** "For synapses, adherens, gap junctions, cisterns, etc., you must specify the direction of the
communication." Link from the presynaptic half to the postsynaptic half (p. 15). The guide lists (p. 15):

- Directional: conventional, bipolar conventional, ribbon, cistern.
- Bidirectional: gap junction, adherens. "Some bipartite structures like gap junctions and desmosomes (adherens
  junctions) have no implicit directionality." (p. 14.)

Which types may be linked to which, as stored for RC1: [Structure types and links](../reference/structure-types-and-links.md).
What each looks like in the tissue: [Recognise structures](recognise-structures.md).

## Defaults in Viking today

These are Viking's built-in defaults (a volume can ship its own). They are not rules from the guide.

| Default | What Viking does |
| --- | --- |
| Cell shape | **C** places a cell as a circle; **Shift+C** as a closed curve (an outline). |
| Child structure shape | Synapse, post-synaptic density, gap junction and adherens keys place an open curve (a line along the membrane), not a disc. |
| Tags preset on creation | The ribbon and bipolar post-synaptic density keys add tags to the new structure: `Bipolar`, `Ribbon`, `Glutamate`, or `Bipolar`, `Conventional`, `Glutamate`. The conventional one adds `Conventional`. |
| Work status | `In Progress`, `Check`, `Done` and `Needs Work` tags carry the user's name ([Work alongside other annotators](../how-to/work-alongside-other-annotators.md)). |
| Location doubt | `Questionable` and `Untraceable` tags carry the user's name; older tags may have none ([Label, tag and add notes](../how-to/label-tag-and-note-a-structure.md)). |
| Branch ends | **Terminal**, **Off Edge**, `Untraceable` and `Varicosity Cap` mark real ends ([Mark the ends of a cell](../how-to/mark-the-ends-of-a-cell.md)). |

Some keys the guide names now do other things: **P** no longer places a postsynaptic density (**Ctrl+S** places a
conventional one), and **D** places a neuroglial adherens; **A** places an adherens.
