---
page-kind: how-to
sources:
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml (E Annotate Endocytosis circle, J Annotate Caveola, Coated Pits action with no key, Ctrl+R Annotate Ribbon Post-Synaptic Density with preset tags Bipolar;Ribbon;Glutamate, Shift+Q Toggle Questionable Tag)"
  - "Viking-Net4.8:Clients/Viking/NGVV/UI/Command/Command.cs (Plus and Minus step one section, Shift+Plus ten)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/TemporarilyHiddenAnnotations.cs and UI/AnnotationOverlay.cs (Del hides the annotation under the mouse for a while, Insert brings it back; nothing is deleted; GoToLocation: F12 and Ctrl+G clear the last edited location; Backspace keeps it)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Location_ViewModelBase.cs (Delete on the right double-click menu removes the location and its links; neighbours are not relinked)"
  - "Viking:AnnotationVizLibODataClient/ODataNeuronFactory.cs (network edges come only from structure links)"
  - "connectomes-docs:source/explanation/recognise-organelles.md (caveola, coated pit gallery), recognise-structures.md, source/how-to/mark-organelles-and-markers.md, judge-a-small-structure-zoom-contrast-and-adjacent-sections.md, tell-a-dense-core-vesicle-or-multivesicular-body-from-a-vesicle-cluster-at-a-release-site.md, tell-a-cistern-contact-from-a-conventional-synapse-across-sections.md, tell-a-conventional-synapse-from-an-oblique-membrane-cut-or-a-fold.md, use-unknown-structure-the-questionable-tag-or-a-note.md (linked, not repeated)"
  - "connectomes-docs:source/reference/example-volumes.md (rc1-volume-positions-stale)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (StructureTypes 220 Endocytosis, 247 Caveola, 262 Coated Pits with Notes, 263 GJ Endo with parent type Gap Junction and Notes 'use for scar and bud stages'; Structure 17469 Endocytosis on cell 6153, Locations(313498) on section 236; checked 2026-12-07)"
  - "PubMed:4348786 (Heuser and Reese 1973, J Cell Biol 57:315-344: coated vesicles retrieve vesicle membrane at regions away from release sites; retrieved membrane appears as irregular cisternae inside the terminal, which later give new synaptic vesicles)"
  - "PubMed:14761649 (Holt et al. 2004, Curr Biol 14:173-183: at the retinal bipolar cell ribbon terminal most retrieved membrane is taken up into cisternae that pinch off from the surface)"
---

# Tell a coated vesicle or endosome from a synaptic vesicle near the membrane

How to decide whether a round profile at or near a cell's membrane is a {term}`synaptic vesicle` of a release site, a
{term}`coated vesicle` or coated pit, or an {term}`endosome`, by reading the adjacent sections, and what to mark for
each.

Why it matters: synaptic vesicles gathered against the membrane, with a density on the other cell, are a release
site: a synapse, linked, and counted in every connectivity analysis. Coated vesicles, coated pits and endosomes are
how a cell takes membrane back in. At a busy terminal they sit beside the release sites, because the membrane that
vesicles add when they release is taken back nearby
([Heuser and Reese 1973](https://doi.org/10.1083/jcb.57.2.315)). In retinal bipolar cell terminals most of it is
taken back as larger sacs that pinch off from the surface
([Holt et al. 2004](https://doi.org/10.1016/j.cub.2003.12.053)). Marked as a synapse, such a profile adds a
connection the tissue does not have; dismissed as membrane traffic, a real release site next to it is lost.

What each looks like, with pictures: [Recognise organelles in the tissue](../explanation/recognise-organelles.md)
(caveola, coated pit) and [Recognise structures in the tissue](../explanation/recognise-structures.md) (synapses).
Related decisions are on their own pages:
[a dense-core vesicle or multivesicular body](tell-a-dense-core-vesicle-or-multivesicular-body-from-a-vesicle-cluster-at-a-release-site.md),
[a cistern contact](tell-a-cistern-contact-from-a-conventional-synapse-across-sections.md), and
[an oblique membrane or a fold](tell-a-conventional-synapse-from-an-oblique-membrane-cut-or-a-fold.md). The cues are
general; RC1 appears only as an example. Which types your volume has for these belongs to the volume
([Read a volume's structure types before you start](read-a-volumes-structure-types-before-you-start.md)).

(coated-endosome-cues)=
## The cues

| Cue | Synaptic vesicles at a release site | Coated pit or coated vesicle | Endosome |
| --- | --- | --- | --- |
| Shape and size | Many, small, round, clear and all of one size | One, round, larger than the synaptic vesicles | One sac, larger still, often flattened, tubular or irregular |
| Its edge | A thin membrane only | A fuzzy dark coat on the outside of the membrane, thicker and greyer than the membrane itself | A thin membrane; no coat, or a coat on one small part |
| Inside | Pale | Pale | Pale, sometimes with a few small vesicles (many inside one membrane: a [multivesicular body](tell-a-dense-core-vesicle-or-multivesicular-body-from-a-vesicle-cluster-at-a-release-site.md)) |
| Where | Gathered against one stretch of membrane, at a ribbon or an active zone | At the membrane, often beside a release site rather than on it; or just inside it | In the cytoplasm near the membrane, among or behind the synaptic vesicles |
| Across the membrane | A cleft and a {term}`postsynaptic density` on the other cell | Nothing | Nothing |
| On the adjacent sections | The cluster stays against the same membrane, with the density opposite, for several sections | A pit opens onto the membrane on one section and is closed on the next; a coated vesicle is gone within one or two | Changes shape from section to section and may last several; never opens to a density on another cell |

A caveola is a pit without a coat; see the gallery. One profile that is larger than its neighbours in a vesicle
cluster is not enough to call it an endosome: look for the cues in the table on the sections either side.

<!-- media wanted: strips of adjacent sections from a volume listed in reference/example-volumes.md: a coated pit opening onto the membrane beside a ribbon release site, and an endosome behind a vesicle cluster; yellow ticks at the same place on every section; captioned stills at 1280 px, made like media/scripts/small_structure_figures.py. -->

## 1. Read the sections

1. Zoom past your tracing zoom, hold **Space** to hide the annotations, and brighten the section one or two steps if
   the edges are faint: a coat is grey, and grey edges stand out on a paler background
   ([Judge a small structure](judge-a-small-structure-zoom-contrast-and-adjacent-sections.md)).
2. Step one section at a time (**+**, **-**) two or three sections each way. Never **Shift+Plus** here: a coated
   vesicle may show on one section only.
3. On each section note: how many profiles, their size against the vesicles around them, whether one has a coat,
   whether it opens to the membrane, and whether there is a density on the other cell.

## 2. Decide

1. **A cluster of small clear vesicles against the membrane, a cleft and a density on the other cell:** a release
   site. Mark the synapse and link its halves, even if a coated pit or an endosome lies beside it. With a ribbon on
   this or a nearby section: [Trace a dyad or triad](trace-a-dyad-or-triad.md); in many volumes **Ctrl+R** places the
   postsynaptic half with the preset tags `Bipolar`, `Ribbon` and `Glutamate`: check them against your volume's
   convention. With no ribbon on any section:
   [Choose the type of a synapse without a ribbon](choose-the-type-of-a-synapse-without-a-ribbon.md).
2. **A coated pit or coated vesicle, no density across the membrane:** an organelle. If your volume marks these,
   mark it as a child of the cell on each section where it shows, and link it to nothing
   ([Mark organelles and markers](mark-organelles-and-markers.md)). Many volumes don't mark them; then mark nothing.
3. **An endosome:** the same. Mark it only if your volume has a type for it (for example an endocytosis type, **E** in
   many volumes); otherwise mark nothing and trace on.
4. **A pit without a coat, a little larger than a synaptic vesicle:** a caveola
   ([Recognise organelles in the tissue](../explanation/recognise-organelles.md)).
5. **You can't tell** (the edge is cut at a slant, or a section is damaged): mark your best guess, press **Shift+Q**
   over it (the Questionable tag) and write what you saw in a note
   ([Unknown, Questionable or a note](use-unknown-structure-the-questionable-tag-or-a-note.md)).

An organelle is never linked to a synapse, even when it sits beside one: a link makes it an edge in every network
export.

## RC1 example

RC1 has types for endocytosis, caveolae and coated pits, each a child of the cell, and one for gap junction material
taken into a cell (`GJ Endo`, a child of a gap junction; its note reads "use for scar and bud stages"). Those types
and their notes are RC1's, not a rule. Endocytosis 17469 is on cell 6153, section 236: press **F12**, enter `313498`
and step from 234 to 238.

% check: odata Locations(313498)?$select=ID,ParentID,Z
```json
{"ID": 313498, "ParentID": 17469, "Z": 236}
```

Compare positions in Viking, not from exported volume positions, unless they are current; on RC1 they are stale at
the moment ({ref}`RC1 volume positions <rc1-volume-positions-stale>`).

## 3. Fix one marked wrong

1. **A coated pit or endosome marked as a synapse half:** replace the half with the organelle type, or delete it,
   and remove the link
   ([Fix a synapse half on the wrong cell or of the wrong type](fix-a-synapse-half-on-the-wrong-cell-or-type.md)).
2. **A location that must go:** right double-click it and choose **Delete**. Delete removes the location's links and
   does not link its neighbours to each other; link the locations on either side by hand.
3. **A small circle hidden under a larger annotation:** point at the larger one and press **Del**. It hides for a
   while; nothing is deleted. **Insert** over the spot brings it back early.

After a jump with **F12** or **Ctrl+G**, **Enter** places nothing until you place or drag a location: the jump clears
the location Viking continues from. **Backspace** returns to the location you edited last in this session and keeps
it. **Enter** after **Shift+Plus** makes one link across all ten sections; step one section at a time here.

## Troubleshooting

| What you see | Cause | What to do |
| --- | --- | --- |
| A synapse half with no partner at one round profile with a grey rim | A coated pit was marked as a release site | Look for the density on the other cell (step 1); fix as in step 3. |
| An organelle shows as a connection in a network export | It was linked to another structure | Remove the link; organelles are never linked. |
| Coated pits are marked, but no synapse beside them, though small vesicles touch the membrane there | The release site was missed | Read the sections (step 1) and mark the synapse (step 2, item 1). |
| The circle you place disappears on the next section | A coated vesicle often shows on one or two sections only | Mark only the sections where it shows. |
| **Enter** after **F12** adds nothing | The jump cleared the location Viking continues from | Place or drag a location first, or press **Backspace**. |
