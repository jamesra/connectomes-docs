---
page-kind: how-to
sources:
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml (G Annotate Gap Junction, an open curve; no key for Annular Gap Junction 253 or GJ Endo 263; Shift+Q Toggle Questionable Tag)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/StructureLink.cs (Gap Junction halves link two-way)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/TemporarilyHiddenAnnotations.cs (Del hides the annotation under the mouse for a while, Insert brings it back)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Location_ViewModelBase.cs (Delete on the right double-click menu removes the location and its links; neighbours are not relinked)"
  - "connectomes-docs:source/explanation/recognise-structures.md (Gap junction), explanation/annotation-conventions.md (child structures; RC1 places Annular Gap Junction and GJ Endo under the cell), how-to/tell-an-oblique-gap-junction-from-an-adherens-junction.md, trace-a-gap-junction-partner-from-start-to-finish.md, tell-a-coated-vesicle-or-endosome-from-a-synaptic-vesicle-near-the-membrane.md, recognise-a-keyhole-and-trace-the-process-through-it.md, place-a-structure-type-that-has-no-key.md, reference/structure-types-and-links.md (linked, not repeated)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (StructureTypes 253 Annular Gap Junction and 263 GJ Endo, parent type Gap Junction 28, 263 Notes 'use for scar and bud stages'; Structures of both types: parents are cells, drawn as circles, no StructureLinks; Structures(123711) on cell 5464, Locations 1260750, 1260748, 1260753 on sections 192 to 194; checked 2026-12-07)"
  - "Jordan K, Chodock R, Hand AR, Laird DW (2001). The origin of annular junctions: a mechanism of gap junction internalization. J Cell Sci 114:763-773 (PMID 11171382)"
  - "Piehl M, Lehmann C, Gumpert A, Denizot JP, Segretain D, Falk MM (2007). Internalization of large double-membrane intercellular vesicles by a clathrin-dependent endocytic process. Mol Biol Cell 18:337-347 (PMID 17108328)"
  - "Falk MM, Baker SM, Gumpert AM, Segretain D, Buckheit RW (2009). Gap junction turnover is achieved by the internalization of small endocytic double-membrane vesicles. Mol Biol Cell 20:3342-3352 (PMID 19458184)"
  - viking-net48:Clients/Viking/WebAnnotation/UI/AnnotationMenu.cs at 1a5191e21
---

# Tell an annular gap junction from a gap junction at the membrane

How to tell a ring of gap junction membrane inside one cell (an {term}`annular gap junction`) from a gap junction between
two cells, and how to record each.

Why it matters: a gap junction at the membrane joins two cells, and its link is counted as electrical coupling
between them. An annular gap junction joins nothing. It is a gap junction plaque that one of the two cells has pulled
into itself, with a piece of the other cell's membrane, as a closed double-membrane vesicle on its way to being
broken down (Jordan et al. 2001; Piehl et al. 2007; Falk et al. 2009). Recorded as a gap junction between two cells,
it adds coupling that isn't there; ignored, it loses a sign of gap junction turnover, which a study of coupling may
want to count per cell.

How a gap junction at the membrane looks, and how to trace one to its partner, are on
[Recognise structures in the tissue](../explanation/recognise-structures.md) ("Gap junction") and
[Trace a gap-junction partner from start to finish](trace-a-gap-junction-partner-from-start-to-finish.md). The cues
below are general; which structure type a volume uses for internalised gap junction membrane, if any, is the
volume's convention, and RC1 appears only as an example.

(annular-gj-cues)=
## What sets them apart

| Cue | Gap junction at the membrane | Annular gap junction |
| --- | --- | --- |
| Where | On the plasma membranes where two cells meet; a cell on each side | Inside one cell's cytoplasm, away from its plasma membrane, or just under it |
| Shape on a section | A short straight or gently curved band | A closed ring or oval, often a few hundred nanometres across |
| Membrane | One thin dark band where the two cells' membranes pinch together, with no space between the cells | The same dark paired-membrane band, bent round into a ring |
| Inside | The other cell's cytoplasm continues away from the junction | A small pocket of cytoplasm, the other cell's, enclosed by the ring |
| Across sections | Each side continues into its own cell's membrane on every section | The ring opens on no section, shrinks and closes within a few sections, like a vesicle |
| Partner | A second cell you can follow | None: nothing across the ring belongs to another cell |

Two stages lie between the two (Piehl et al. 2007): a junction bowing into one cell, still continuous with both
plasma membranes on some sections (a bud), and a ring nearly closed but still attached at one point. Treat these as
the volume's convention says; in the RC1 example they have a type of their own (below).

## 1. Look at the ring on the sections round it

1. Zoom in to full resolution ([Judge a small structure](judge-a-small-structure-zoom-contrast-and-adjacent-sections.md)).
2. Check the membrane. A gap junction ring has the dense, paired band of a gap junction, darker and thicker than a
   single membrane. A single thin membrane round a pale or grey interior is a vesicle, endosome or multivesicular
   body ([Tell a coated vesicle or endosome from a synaptic vesicle](tell-a-coated-vesicle-or-endosome-from-a-synaptic-vesicle-near-the-membrane.md)).
   A double membrane with folds (cristae) across the inside is a mitochondrion.
3. Step one section at a time each way with **=** and **-**, to where the ring disappears on both sides.
4. On each section, ask whether the ring or the band touches the cell's plasma membrane, and whether the profile
   inside it continues into a cell outside.

| What the sections show | It is |
| --- | --- |
| Closed on every section, ends within a few sections, never meets the plasma membrane | An annular gap junction |
| Opens on some section onto the plasma membrane; the pocket is continuous with the neighbour | A bud: a junction partly pulled in |
| The "inside" profile runs on for many sections and joins a neighbouring cell | A process of the neighbour passing through or pressed into this cell, with a gap junction round it: a gap junction at the membrane. A loop of the cell round another process, closed by a gap junction with itself, is a {term}`keyhole` ([Recognise a keyhole and trace the process through it](recognise-a-keyhole-and-trace-the-process-through-it.md)) |
| A straight band between two cells | A gap junction at the membrane |

The band of a gap junction cut at a slant is grey and blurred, and looks like an adherens junction; judge the membrane
on the section that cuts the ring straight across
([Tell an oblique gap junction from an adherens junction](tell-an-oblique-gap-junction-from-an-adherens-junction.md)).

## 2. Find whose cytoplasm holds it

The annular gap junction belongs to the cell whose cytoplasm surrounds the ring: that cell took it in. The pocket
inside is the other cell's cytoplasm, but it is no longer connected to it. A ring right under the plasma membrane
usually sits beside the junction it came from: look along the membrane on the same sections for a gap junction
with a neighbour, and note the neighbour's number in the notes if your study needs it.

## 3. Record it

**A gap junction at the membrane:** both halves, one link
([Trace a gap-junction partner from start to finish](trace-a-gap-junction-partner-from-start-to-finish.md)).

**An annular gap junction:**

1. Read your volume's structure types first
   ([Read a volume's structure types before you start](read-a-volumes-structure-types-before-you-start.md)). If it has
   a type for internalised gap junction membrane, use it. It usually has no key: place it from the **Structure Types**
   tab or a favourite ([Place a structure type that has no key](place-a-structure-type-that-has-no-key.md)).
2. Parent: the cell that holds the ring. A type list may also allow a gap junction as parent; where it does, the
   volume's convention decides
   ([Annotation conventions](../explanation/annotation-conventions.md#child-structures)).
3. Shape: follow the volume's convention; a circle round the ring is common. Continue it on each section the ring
   shows, as for an organelle ([Mark organelles and markers](mark-organelles-and-markers.md), "Place one").
4. Don't link it. It has no partner, and a link would turn it into coupling between cells in every export.
5. **No type in your volume:** don't use the gap junction type for it. Write it in the cell's notes with the location
   and sections, for example "annular gap junction in the cytoplasm, sections 192 to 194, near location 1260750"
   ([Label, tag and add notes](label-tag-and-note-a-structure.md)). If you can't decide between a ring and a junction,
   record the doubt as [Unknown, Questionable or a note](use-unknown-structure-the-questionable-tag-or-a-note.md) says.

**A bud:** the volume's convention decides whether it is still a junction between the two cells (both halves and a
link) or internalised membrane. Say in the notes which you chose.

### Fix one recorded the wrong way

1. **A ring recorded as a gap junction half, linked to a neighbour:** right double-click the link and **Delete** it,
   then replace the half with the right type, or **Change Parent** if only the cell is wrong
   ([Fix a synapse half on the wrong cell or of the wrong type](fix-a-synapse-half-on-the-wrong-cell-or-type.md)).
2. **A junction between two cells recorded as an annular gap junction:** replace it with gap junction halves on both
   cells and link them.
3. A location you remove: right double-click it and choose **Delete**. Viking does not relink the locations on either
   side; link them by hand if the structure goes on. **Del** only hides an annotation for a while (**Insert** brings it
   back early); use it to reach a ring under a larger shape.

## RC1 example

RC1's type list has two types for internalised gap junction membrane, **Annular Gap Junction** (253) and **GJ Endo**
(263, whose note reads "use for scar and bud stages"). Both have Gap Junction as their parent type, but RC1's
annotators place them under the cell, draw them almost all as circles, and never link them
([Structure types and links](../reference/structure-types-and-links.md)). These are RC1's choices, not a rule.

Annular Gap Junction 123711 is on AII amacrine cell 5464, sections 192 to 194. Press **F12** (**Go to Location ID**) and
enter `1260750` to see it on section 192, then step **=** to see the ring close.

% check: odata Structures(123711)?$select=ID,TypeID,ParentID
```json
{"ID": 123711, "TypeID": 253, "ParentID": 5464}
```

<!-- media wanted: RC1 pair (tissue / annotated) of Annular Gap Junction 123711 in cell 5464 on sections 192 to 194,
three panels top to bottom at full resolution, beside a gap junction at the membrane at the same zoom; captioned
stills at 1280 px, made like the structure gallery (media/scripts/structure_gallery.py). -->

## Troubleshooting

| What you see | Cause | What to do |
| --- | --- | --- |
| A gap junction half with no partner link, deep in the cytoplasm | An annular gap junction recorded as a gap junction | Replace it with your volume's type, or a note (step 3); it then leaves unlinked-half lists. |
| A cell has gap junction links to a neighbour where no membrane contact is visible | A ring linked as coupling | Delete the link and re-record the ring ("Fix one recorded the wrong way"). |
| The ring seems to open on one section | A bud, or the ring cut at a slant at its edge | Step one more section each way; judge on the section that cuts it straight across. |
| The type you need is not in the **Structure Types** tab | Your volume has no such type | Record it in the notes (step 3, item 5); ask the volume's owners whether they want a type. |
| You can't click the ring under the cell's circle | The cell is drawn on top | **Del** over the cell hides it for a while; **Insert** brings it back. |
