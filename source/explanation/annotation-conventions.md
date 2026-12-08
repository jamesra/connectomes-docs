---
page-kind: explanation
sources:
  - "connectomes-docs:source/reference/viking/client/VikingUsage_MarshakLab2014.pdf (pages 7, 9, 11, 13-18; read 2026-12-06)"
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml (default create actions, shapes, tags and keys)
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/ParentStructureRule.cs (a child may go under its type's parent type or a type above it)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/LinkAnnotationsCommand.cs (a link between two structures of one type is two-way; otherwise from the structure dragged from)"
  - "Viking-Net4.8:Clients/WebAnnotationWPFControls/Forms/StructureTypeManagementForm.xaml (F7: each type's Parent Type and Notes)"
  - "Viking:Servers/AnnotationDatabase/dbo/Tables/StructureType.sql (Name, Code, ParentID, Notes per volume database)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (StructureTypes 85, 229, 253, 260, 263: Notes, ParentID; parents of their structures; links between Touch halves; 2026-12-06)"
  - "connectomes-docs:media/scripts/cell_skeleton.py (circle radius from VolumeShape's rim; outline radius sqrt(area / pi), as Viking:Servers/AnnotationDatabase/dbo/Tables/Location.sql)"
  - "connectomes-docs:source/how-to/find-circles-larger-than-their-membrane.md and measure-process-calibre-by-ipl-depth-across-a-class.md (what a circle's radius feeds; circle against outline at a slant)"
  - "James Anderson, review answers 2026-12-07 (placing and linking child structures is the general concept; each project's structure definitions are examples only)"
---

# Annotation conventions

The general concepts behind tracing in Viking (structure types, child structures, links and boundary markers), why
each convention exists, and the defaults Viking applies today.

Conventions matter because the analyses read the annotations as data. A cell's shape and size are measured from
where its locations sit, its branches from how they are linked, and its synapses from which cells the synapse halves
are attached to. If annotators place and link annotations the same way, cells traced by different people can be
compared.

## Written conventions as examples

Each project that annotates a volume writes down its own conventions. This page quotes one such written guide as an
example, because it states the general concepts plainly: a 2014 Viking usage guide, based on material from a 2012
annotation workshop ({download}`Viking usage guide, 2014 (PDF) <../reference/viking/client/VikingUsage_MarshakLab2014.pdf>`).
It calls a circle annotation a "disc" and a section a "slice".

That guide describes Viking as it was then. The concepts still hold; the keys, menus and shapes it names have
changed. How to do each step in current Viking is in [Trace a cell and its connections](../how-to/trace-a-cell-and-its-connections.md)
and [Keyboard shortcuts](../reference/viking/client/shortcuts.md).

## Cells

**Where to place a circle.** A cell's circles are used to build its 3D shape and to estimate the thickness of its
processes, so each circle sits at the centre of the profile and stays inside the plasma membrane. The example guide:
"Annotate at the center of mass of a cell without exceeding the bounds of the plasma membrane – even for
oddly-shaped or uneven cells." (p. 18.) Because the 3D shape is built from them, "it is important to place discs
with as much accuracy as possible" (p. 16).

**A circle's radius is a measurement.** A circle {term}`location` stands for one profile of a process or soma, and
analyses take its radius as the process's:

- Skeleton exports carry it as each node's radius ([Get a cell skeleton](../how-to/get-a-cell-skeleton.md)), and
  3D views draw tubes of that radius ([Render a cell in 3D](../how-to/render-a-cell-in-3d.md)).
- A {term}`compartmental model`'s axial resistance goes with one over the radius squared, and its membrane area with
  the radius ([Choose cells for a compartmental model](../how-to/choose-cells-for-a-compartmental-model.md)). A
  circle twice too large gives a process a quarter of its true resistance.
- Soma size and volume add up circle areas section by section
  ([Measure soma volume and how much circles inflate it](../how-to/measure-soma-volume-and-how-much-circles-inflate-it.md)).
- A circle that covers part of a neighbour puts that neighbour's area, and anything placed there, inside the cell.
  On a section, an outline drawn along a membrane shows where the neighbouring cell is; where a circle reaches into
  such an outline, one of the two shapes is past the membrane between them
  ([Find circles larger than their membrane](../how-to/find-circles-larger-than-their-membrane.md)).

**A circle and an outline measure different things.** A circle stays inside the plasma membrane; an outline goes
round the whole profile. A round process cut at a slant shows an oval profile: its short axis is the true diameter,
its long axis grows with the slant. A circle inside it measures about the short axis. An outline round it measures
the oval's area, and the diameter of a circle of that area is larger than the process: 1.4 times at 60° and twice at
75°. An outline round a fork or a swelling is larger again. So a class's measured calibre moves with the share of
each shape ([Measure process calibre by IPL depth across a class](../how-to/measure-process-calibre-by-ipl-depth-across-a-class.md)).

**One annotation per profile.** Each continuous region of a cell on a section is one node of the cell's skeleton, so
it gets one annotation. Circles cannot follow every profile, and the example guide lists the exceptions: "In general,
a single contour should contain only one linked disc on a slice but there are exceptions: very large tangential
processes, rapidly narrowing tangential processes and branches are the prime instances." (p. 11.) With outlines
these exceptions are no longer needed: each continuous region of a cell on a section gets one outline round the whole
profile, however long, wide or tapering it is, and a branch point is the outline whose profile forks on the next
section ([Trace across a branch point and a tangential process](../how-to/trace-across-a-branch-point-and-a-tangential-process.md),
[Trace a varicosity and a rapidly narrowing process](../how-to/trace-a-varicosity-and-a-rapidly-narrowing-process.md)).
Several circles on one section in older circle-traced cells will disappear as cells are migrated to polygon
annotations.

**Which sections.** A cell need not have an annotation on every section: a location link may skip sections, and the
skeleton still follows the process. Circle tracing often used alternating sections; the example guide says "Viking! prefers that discs for a given cell be placed on alternating slices." (p. 9.) It names two approaches
(p. 9):

- **"Hopscotch"**, to illustrate longitudinal cells: a process that runs along the section plane is marked by
  circles that step along it from one section to the next. These circles alternated between two neighbouring sections
  so that the 3D rendering of the time showed the process, working around one annotation per continuous region. It is
  no longer needed: trace a tangential process with one outline round the whole profile on each section
  ([Trace a tangential process](../how-to/trace-across-a-branch-point-and-a-tangential-process.md)). Hopscotch
  zigzags in older circle-traced cells will disappear as cells are migrated to polygon annotations.
- **"Stack of Coins"**, to illustrate varicosities and similar swellings: circles one above the other, one per
  section.

**Damaged sections.** Where a section is damaged and the cell cannot be found on it, the link skips that section and
joins the last good section to the next. The example guide: "Some slices may have defects that prevent finding your
cell. Skip to the next good slice, left click and drag a disc. It will be automatically linked to the previous disc."
(p. 11.) For how Viking shows damaged sections today, see [Handle damaged and missing sections](../how-to/handle-damaged-and-missing-sections.md).

**Branches.** A branch is an exception to skipping sections (p. 16): the link must join the profile the process
really continues from, so the skeleton branches where the cell does. "The way to decide which disc to link a new one
to (in this case for a branch point) is to follow the shape of the cell within the volume." (p. 16.) The same guide
advises: "survey a contour before annotating so that one formulates a plan for annotation and avoids surprises"
(p. 18).

**Label.** A cell's label is its class, the name analyses group cells by, so it is set as soon as the cell exists:
after placing a cell's first circle, open its properties "and give it a Label" (p. 11). Which labels are allowed is
each project's list; the example guide refers to an "Approved Label List later in this document", which is not in the
copy on this site. How to set a label: [Label, tag and add notes](../how-to/label-tag-and-note-a-structure.md).

**Fixing errors.** Each annotation and each link can be removed on its own: "If you make an error you can delete one
or more discs individually." Links "may be broken and require remapping". (p. 11.)

(structure-types-belong-to-the-volume)=
## Structure types belong to the volume

Every {term}`structure` has a {term}`structure type`: Cell, Ribbon Synapse, Gap Junction, Mitochondria, and so on.
The list of types is not part of Viking. Each volume's annotation database holds its own list, and the lab or project
that annotates the volume decides which types it has, what each one means, and when to use it. Two volumes may give
the same name to different things, or the same thing different names and IDs.

So the definition of a type comes from the volume, not from this site. To read it:

- In Viking, press **F7** (Structure Type Manager) and click the type: its **Parent Type** and **Notes** are the
  volume's own description. Many types have no notes; then ask whoever leads the annotation of that volume.
- From the volume's OData service, without Viking: `<volume>/OData/StructureTypes?$select=ID,Name,Code,ParentID,Notes`
  ([Query annotations with OData](../how-to/query-annotations-with-odata.md)).

The pages on this site use RC1's types as examples. When your volume's notes or your project's rules say otherwise,
follow them.

Example: RC1 has two types for an adherens junction between two neurons, **Adherens** and **Peri GJ Adherens**
(added in 2018, used for adherens beside a gap junction). Annotators have used both for the same kind of contact, so
an analysis of adherens junctions in RC1 reads both types. Whenever a volume has two types for one kind of thing,
query all of them.

(child-structures)=
## Child structures

A child structure is a structure that belongs to another structure, its parent: a synapse half belongs to the cell it
sits on, an organelle to the cell it lies in. The parent is stored on the child (its `ParentID`), and a cell has none.
The parent decides whose the child is: it is listed in that cell's **Child Structures** tab and counted for that cell
in every export.

Which parent:

- **The cell the child is part of.** A synapse half goes on the cell whose membrane carries it, an organelle or a pit
  on the cell whose cytoplasm or membrane holds it. Each side of a contact is a separate child, one on each cell.
- **The type list decides what may be a parent.** A type's parent type (in F7) says what its structures belong to.
  A child may go under a structure of its type's parent type or of any type above it; for example a type whose parent
  type is Ribbon Synapse may go under a ribbon synapse or under the cell.
- **Where the type list allows a choice, the project chooses.** Example: RC1's Annular Gap Junction and GJ Endo have
  Gap Junction as their parent type, but RC1's annotators always put them under the cell, so they show in the
  cell's **Child Structures** tab and in per-cell counts.

A type with no parent type is not a child: Viking saves it as soon as it is placed. Boundary markers are the main
example ([below](#boundary-markers)).

How to choose the parent in Viking, and change it: [Place a structure type that has no key](../how-to/place-a-structure-type-that-has-no-key.md#choose-the-parent).

The example guide sums up the concept (p. 15):

> - Cells are parents.
> - Synapses, gap junctions, etc. are children belonging to their associated parent.
> - To annotate a child structure, the associated parent must be annotated.
> - Each child structure must be linked to a parent.
> - Annotate child structures in all slices in which they appear.

"Standalone child structures are not allowed. Synapses are bipartite structures that require two cells for
completion. If there is only one cell, you can only create half of the synapse." (p. 14.) Each half is a child of
its own cell: for a conventional synapse, the presynaptic half on the presynaptic cell and the postsynaptic density
on the postsynaptic cell (p. 14).

(links)=
## Links

Viking has two kinds of link, and they say different things:

- A **{term}`location link`** joins two locations of the *same* structure on different sections: the process
  continues across the cut. Location links make a cell's skeleton.
- A **{term}`structure link`** joins two *different* structures, normally the two halves of a contact, each a child
  of its own cell. The two halves are *partners*, and their parents are the two cells the contact connects.
  Structure links make the circuit: an analysis follows each half to its parent to get cell-to-cell connections.

A structure link is directed or undirected:

- **Directed** (one way, source to target) where the signal has a direction: from the presynaptic half to the
  postsynaptic half of a chemical synapse. Viking makes a link between two different types one-way, from the
  structure you drag from.
- **Undirected** (both ways) where it has none: a gap junction, an adherens junction. Viking makes a link between two
  structures of the same type two-way by itself.

The example guide (p. 15): "For synapses, adherens, gap junctions, cisterns, etc., you must specify the direction of the
communication." It lists conventional, bipolar conventional, ribbon and cistern contacts as directional, and gap
junctions and adherens as bidirectional: "Some bipartite structures like gap junctions and desmosomes (adherens
junctions) have no implicit directionality." (p. 14.)

Not every child is linked. A child that marks something inside one cell (an organelle, a pit, ribbon material away
from a release site) has no partner and gets no structure link; linked, it would show up as a connection in the
network export.

Not every link is a connection either. A volume may have types whose linked pairs record that two cells meet without
connecting, or that glia lies beside a synapse; analyses leave those types out. Example: RC1's **Touch** pairs
(linked two-way) mark places where two neurons meet with no junction or synapse, and RC1's **Glial Adjacency** marks
glial membrane beside a synapse ([Mark contacts that carry no signal](../how-to/mark-contacts-that-carry-no-signal.md)).
Which types count as connections is the analysis's choice, and it depends on the volume's type list
([Build a connectivity matrix](../tutorials/build-a-connectivity-matrix.md)).

How the records are stored (`Bidirectional`, source and target, `ParentID`): [How annotations are stored](annotation-data-model.md#structure-links). How to make, flip and check links: [Trace a cell and its connections](../how-to/trace-a-cell-and-its-connections.md).
Which type pairs annotators have linked in RC1, and why Viking refuses a link:
[Structure types and links](../reference/structure-types-and-links.md). What each contact looks like in the tissue:
[Recognise structures](recognise-structures.md).

(boundary-markers)=
## Boundary markers

A boundary marker is neither a child nor linked: it is a point on the border between two tissue layers, and the
analyses read all markers of one border together as a surface, to give every other annotation a depth between two
layers. For now the analyses know them only by their structure type ID. See [Boundary markers](boundary-markers.md).

## Defaults in Viking today

These are Viking's built-in defaults (a volume can ship its own). They are not conventions from the example guide.

| Default | What Viking does |
| --- | --- |
| Cell shape | **C** places a cell as a circle; **Shift+C** as a closed curve (an outline). |
| Child structure shape | Synapse, post-synaptic density, gap junction and adherens keys place an open curve (a line along the membrane), not a disc. |
| Tags preset on creation | The ribbon and bipolar post-synaptic density keys add tags to the new structure: `Bipolar`, `Ribbon`, `Glutamate`, or `Bipolar`, `Conventional`, `Glutamate`. The conventional one adds `Conventional`. |
| Work status | `In Progress`, `Check`, `Done` and `Needs Work` tags carry the user's name ([Work alongside other annotators](../how-to/work-alongside-other-annotators.md)). |
| Location doubt | `Questionable` and `Untraceable` tags carry the user's name; older tags may have none ([Label, tag and add notes](../how-to/label-tag-and-note-a-structure.md)). |
| Branch ends | **Terminal**, **Off Edge**, `Untraceable` and `Varicosity Cap` mark real ends ([Mark the ends of a cell](../how-to/mark-the-ends-of-a-cell.md)). |

Some keys the example guide names now do other things: **P** no longer places a postsynaptic density (**Ctrl+S** places a
conventional one), and **D** places a neuroglial adherens; **A** places an adherens.
