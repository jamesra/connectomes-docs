---
page-kind: reference
sources:
  - "nornir:docs/concepts.rst (moved here and to explanation/nornir-volume-structure.md)"
  - "nornir:docs/overview_alignment_theory.rst"
  - "nornir:docs/pipelines.rst"
  - "nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml"
  - "nornir:nornir-buildmanager/nornir_buildmanager/volumemanager/*.py"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/vikingxml.py"
  - "Viking:Documentation/source/server/viking_volume_xml.rst"
  - "Viking:Documentation/source/developerdocs/grpc/shared-types.rst"
  - "Viking:Documentation/source/methods/viking-methods-paper.md"
  - "Viking:Documentation/source/Client/useage.rst"
  - "Viking:AnnotationVizLib/AttributeMapping/*.cs"
  - "Viking:Clients/VikingAU/Program.cs (update-positions)"
  - "Viking:Servers/SQL/DatabaseCreateUpdate/CreateUpdateDatabase.sql (DBVersion)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/volumemanager/blocknode.py (NonStosSectionNumbers)"
  - "Viking-Net4.8:Clients/WebAnnotationWPFControls/MockData/MockData.cs"
  - "Papers:19855814.pdf (Anderson et al. 2009, PLoS Biology)"
  - "Papers:21311605.pdf (Anderson et al. 2011, Molecular Vision)"
---

# Glossary

The words Nornir and Viking use for the data, defined as the tools use them, with the word other tools use for the
same thing.

"Also called" lines name the word used by peer tools (CATMAID, webKnossos, Neuroglancer, VAST, SerialEM, IMOD,
TrakEM2) or in general image registration. Use the term on the left on this site. For retinal anatomy, see
[Webvision](https://www.webvision.pitt.edu/).

## Imaging

```{glossary}
CMP
computational molecular phenotyping
  A light-microscope method that labels sections with antibodies against small molecules (for example GABA, glycine,
  glutamate, taurine) and classifies cells by their molecular signature. CMP sections are registered with the TEM
  sections, so a traced cell can be matched to its molecular class (Anderson et al. 2009, 2011).

  Also called: small-molecule immunocytochemistry; multiplexed molecular profiling.

section
slice
  One thin physical cut from the {term}`block`, about 70 nm thick on RC1, and one Z level in the volume. Sections are
  numbered in cutting order; a lost section leaves a gap in the numbers. Nornir and Viking also say "slice" for the
  same thing.

  Also called: slice or z-slice (CATMAID, Neuroglancer); layer (TrakEM2); section (SerialEM, IMOD).

SerialEM
  The microscope-control program (University of Colorado) that captures each section as many overlapping tiles
  without an operator. It writes the stage position of every tile to an `.idoc` file, which Nornir imports.

ssTEM
serial-section TEM
  Serial-section transmission electron microscopy: TEM images of consecutive sections, stacked into a volume. This is
  how RC1 and the other Marc lab volumes were made.

  Also called: ssTEM, serial-section EM. Differs from block-face methods (SBEM, FIB-SEM), which image the block face
  and need no section registration.

TEM
  Transmission electron microscopy: an electron beam passes through a thin section. At about 2 nm per pixel
  (2.18 nm on RC1) it resolves membranes, synaptic vesicles and gap junctions.

tile
  One microscope image of part of a section. Neighbouring tiles overlap on purpose (about 10-12 %), so Nornir can
  measure where they meet. Viking's {term}`tileset` also uses "tile" for a fixed-size, non-overlapping display image;
  that is a different thing.

  Also called: piece or frame (SerialEM, IMOD montages); patch (TrakEM2). In CATMAID, Neuroglancer and webKnossos a
  "tile" or "chunk" is a non-overlapping storage image, like a tileset tile.
```

## Building a volume (Nornir)

```{glossary}
assemble
  Render one image from a {term}`mosaic`'s tiles and {term}`transform`, at one {term}`downsample`. The `Assemble`
  pipeline does this.

  Also called: stitch, render, blend.

block
  The resin-embedded tissue sample before it is cut. In Nornir's volume tree a block groups the sections cut from it
  and is the unit of batch processing; it also holds the slice-to-slice transforms between its sections (see
  [How a Nornir volume folder is organised](../explanation/nornir-volume-structure.md)).

  Also called: sample. In chunked image formats (N5, Zarr, Neuroglancer precomputed) "block" or "chunk" means a
  storage cube, not a tissue sample.

blob filter
  A {term}`filter` that turns texture into black and white regions: each pixel becomes black or white by whether its
  neighbourhood varies more or less than the image's median. Blob regions survive heavy downsampling, so slice-to-slice
  brute-force alignment uses them. `CreateBlobFilter` builds it.

  Also called: texture or variance map. Not the same as blob detection (Laplacian of Gaussian) in general image
  analysis.

center section
  The section chosen as the origin of the volume. Every other section's slice-to-slice transforms are chained toward
  it.

  Also called: reference section, anchor section.

channel
  A named set of images of a section, such as `TEM` or one CMP marker. In Nornir a channel holds one or more
  {term}`filter`s. In Viking a channel is one image set you can show, named `<channel>.<filter>` (for example
  `TEM.Leveled`) by `CreateVikingXML`.

  Also called: image layer or color layer (Neuroglancer, webKnossos); channel (general microscopy).

control section
mapped section
  The two sides of a slice-to-slice transform: the mapped section is warped onto the control section, which does not
  move.

  Also called: fixed and moving image (general image registration, ITK, elastix); target and source.

damaged section
  A section listed in its {term}`block`'s `NonStosSectionNumbers`: it is still registered to a neighbour, but no
  other section is registered to it, so the registration chain steps over it. See
  [Handle damaged and missing sections](../how-to/handle-damaged-and-missing-sections.md).

  Also called: bad section, excluded reference section.

downsample
  The integer factor by which an image is reduced from full resolution: 1 is full resolution, 4 is one quarter of
  the width and height. Nornir and Viking name {term}`pyramid level`s by this number, and Viking's status bar shows it
  as DS.

  Also called: zoom level (CATMAID, where level 0 is full resolution and level n is downsample 2^n); mag
  (webKnossos, written 4 or 4-4-4); scale (Neuroglancer); mip level (VAST); binning (SerialEM, IMOD).

filter
  One processed version of a {term}`channel`'s images, such as raw, leveled (contrast-corrected) or blob. Pipelines
  pick their input by filter name (`-InputFilter`). A filter holds a {term}`tile pyramid`, an {term}`image set`, or
  both.

  Also called: no direct peer word. Elsewhere "filter" means an image operation (a Gaussian filter), not its result;
  the closest peer words are layer or image version.

grid
  Two meanings. (1) In registration, a grid of cells laid over a tile or section; each cell gets its own measured
  offset, and the result is a grid (mesh) transform that corrects local distortion. (2) In TEM, the small metal grid
  that holds a section in the microscope.

  Also called: (1) mesh, B-spline or elastic transform, deformation field; (2) EM grid, slot grid.

image set
  The whole section assembled into one image at a few {term}`downsample`s, kept in a {term}`filter`'s `Images`
  folder with one subfolder per level. `Assemble` writes it; contrast setting, blob filters and section
  registration read it.

  Also called: assembled or stitched image; overview image.

mask
  A 1-bit image that marks which pixels of an assembled section hold tissue (covered by tiles) and which are empty.
  `Assemble` writes it into a `Mask` filter beside each assembled image, and every slice-to-slice registration uses
  it so empty borders do not count.

  Also called: tissue mask, foreground mask, valid-data mask.

mosaic
  All tiles of one section plus the transform that places each tile, stored as a `.mosaic` file. The assembled image
  made from it is also called the mosaic.

  Also called: montage (SerialEM, IMOD, TrakEM2); stitched image (general image processing).

prune
  Drop tiles with too little texture to align from a mosaic transform before tile registration. The images are kept;
  only the transform leaves them out. The `Prune` pipeline does this.

  Also called: tile exclusion. In skeleton tools "prune" means cutting short branches off a traced neuron, which is
  unrelated.

Pyre
  Nornir's interactive program for checking and correcting slice-to-slice transforms by placing control points.

  Also called: manual alignment tool; earlier tools include ir-tweak and TrakEM2's manual alignment.

pyramid level
  One copy of a section's images at one {term}`downsample`, stored in a folder named by that number (`001`, `002`,
  `004`, ...). Viewers load the level that matches the screen zoom; registration usually measures a downsampled level.

  Also called: zoom level (CATMAID); mag (webKnossos); scale (Neuroglancer); mip level (VAST); mipmap level.

slice-to-slice transform
.stos
  A transform that warps one section (the {term}`mapped section`) onto its neighbour (the {term}`control section`),
  stored as a `.stos` file. Nornir finds it in two steps: a brute-force rotation, scale and translation search on
  downsampled blob images, then a grid refinement.

  Also called: section-to-section or pairwise registration; z-alignment.

slice-to-volume transform
  The transform that maps a section's mosaic straight into the volume, made by chaining its slice-to-slice transforms
  to the {term}`center section`. The `SliceToVolume` pipeline builds it.

  Also called: global alignment; transform to the aligned stack.

StosGroup
  A named set of slice-to-slice (or slice-to-volume) transforms made at one {term}`downsample`, such as `Grid32` or
  `SliceToVolume1`. `CreateVikingXML -StosGroup` picks which groups Viking loads, and the group name is the label in
  Viking's transform menu.

  Also called: no peer word; elsewhere this is one alignment run or alignment version.

StosMap
  The list of which section is registered to which control section. Nornir only registers the pairs it names.

  Also called: alignment pair list, section adjacency.

tile pyramid
  A {term}`filter`'s microscope {term}`tile`s, each stored at every {term}`pyramid level` (`TilePyramid/001`,
  `TilePyramid/002`, ...). The tiles stay separate and overlapping; mosaic registration measures them, and Viking can
  draw them through the mosaic transform.

  Also called: image pyramid or mipmaps of the raw tiles. Not the same as a {term}`tileset`, which is cut from the
  assembled section.

transform
  A mapping of points from one image space to another. Nornir uses them at two scales: per tile in a `.mosaic` file
  (tile to section) and per section in a `.stos` file (section to section). They are stored in ITK text format.

  Also called: registration, warp, deformation field, transformation model.

volume
  The registered stack of all sections of one sample. On disk, Nornir's volume is a folder tree of blocks, sections,
  channels, filters and levels; [How a Nornir volume folder is organised](../explanation/nornir-volume-structure.md)
  walks through it.

  Also called: dataset (webKnossos); stack or project (CATMAID); volume (Neuroglancer precomputed).

VolumeData.xml
  Nornir's build record: one file in each folder of the volume tree, listing what that folder holds and the inputs
  each product was built from. Only Nornir reads it; Viking reads the {term}`VikingXML` file. See
  [How a Nornir volume folder is organised](../explanation/nornir-volume-structure.md).
```

## Viewing and annotating (Viking)

```{glossary}
annotation
  Anything a person records in Viking's annotation database: {term}`structure`s, {term}`location`s and the links
  between them. In everyday use, "an annotation" often means one location.

  Also called: annotation (Neuroglancer: points, lines, boxes, ellipsoids, the closest match); tracing or
  reconstruction. Not the same as a CATMAID annotation (a text label on a neuron) or a webKnossos annotation (a whole
  tracing document).

annotation context
  What a user opens in Viking: one volume bound to its {term}`annotation server`, plus its registration
  ({term}`StosGroup`) and services. Identity holds the list of contexts and who may open each one. See
  [Add a volume to the services](../how-to/add-a-volume-to-the-services.md).

  Also called: volume (in Viking's volume list); dataset (webKnossos); project (CATMAID).

annotation server
  The service that stores one annotation database ({term}`structure`s, {term}`location`s and links) and answers
  Viking's reads and saves. Read, Annotate and Review rights are granted on it and apply to every
  {term}`annotation context` that uses its database. See
  [Manage users and permissions](../how-to/manage-users-and-permissions.md).

entity set
  One table of the {term}`OData` service, such as `Structures`, `Locations` or `StructureLinks`. A query names an
  entity set, or one record of it, then options after `?`. See
  [Query annotations with OData](../how-to/query-annotations-with-odata.md).

  Also called: table, resource, collection.

gap junction
  An electrical synapse: a patch where two cell membranes come very close and are joined by channels. In Viking it is
  a structure of type "Gap Junction" on each of the two cells, joined by a structure link. See Webvision for the
  anatomy.

  Also called: electrical synapse.

location
  One shape on one section that marks where a structure is: a circle, a point, a line or an outline (polygon or
  curve). It belongs to one structure and is stored in mosaic space.

  Also called: node or treenode (CATMAID, webKnossos skeletons); for outlines, one section's part of a segment
  (VAST, webKnossos volume annotation).

location link
  A link between two locations of the same structure, usually on adjacent sections, that says they are the same
  process continued across the cut. Location links make up a cell's skeleton.

  Also called: edge (CATMAID, webKnossos skeletons).

mosaic space
volume space
  Two coordinate systems for points on a section. Mosaic space is the pixels of that section's own assembled
  mosaic at full resolution. Volume space is the same point after the section's {term}`slice-to-volume transform`, so
  all sections line up. Viking stores annotations in mosaic space; volume positions are computed from them.

  Also called: section (local, unaligned) coordinates and global (aligned, world) coordinates.

organizational unit
  A lab or group in Identity that owns {term}`annotation context`s. An Administrator of the unit manages its
  contexts and their permissions; the role gives no annotation rights by itself. See
  [Manage users and permissions](../how-to/manage-users-and-permissions.md).

  Also called: organization, lab.

OData
  The read-only web query service each volume's annotation database offers at
  `https://websvc.codepharm.net/<volume>/OData/`: structures, locations, links and their types as tables you can
  filter from Python, R or Excel. See [Export annotations](../how-to/export-annotations.md).

  Also called: REST API, query endpoint.

SAM2
  Segment Anything Model 2 (Meta), the image segmentation model behind Viking's segmentation servers. It proposes a
  cell outline from a circle or painted strokes; an annotator accepts or corrects it
  ([Draw outlines](../how-to/draw-outlines-pen-and-segmentation.md)). How it works and how accurate it is:
  [How automatic segmentation works](../explanation/automatic-segmentation.md).

  Also called: automatic segmentation, auto-segment.

structure
  One annotated biological object, such as a cell, a synapse or an organelle. A structure has a
  {term}`structure type`, can have a parent structure (a synapse's parent is the cell it sits on), and is drawn as
  locations on many sections.

  Also called: neuron or skeleton (CATMAID); tree or segment (webKnossos); segment (Neuroglancer, VAST); object.

structure link
  A link between two structures, usually the two sides of a synapse or gap junction. It is one-way (from source to
  target) or bidirectional. Structure links make up the circuit graph.

  Also called: connector link (CATMAID: presynaptic_to, postsynaptic_to); synaptic edge or connection.

structure type
  The kind of a structure, such as Cell, Ribbon Synapse, Conventional, Post-synapse or Gap Junction. A type sets the
  name, colour, hotkey and allowed shapes, and the schema lists which types may be linked to which (permitted
  links).

  Also called: class, label or ontology term.

tag
  A name and an optional value attached to a {term}`structure` or a {term}`location`, drawn as `Name: Value` (for
  example `CLS: DONE`). Annotators use tags to say what is done or doubtful. See
  [Label, tag and add notes to a cell](../how-to/label-tag-and-note-a-structure.md).

  Also called: label or annotation (CATMAID text label); property.

terminal
end mark
  A mark on the last {term}`location` of a branch that says why the trace stops: **Terminal** (the tip is
  visible), **Off Edge** (the process leaves the imaged volume), and the tags **Untraceable** (it cannot be
  followed further) and **Varicosity Cap** (it ends in a swelling). See
  [Mark the ends of a cell](../how-to/mark-the-ends-of-a-cell.md).

  Also called: ending or end node (CATMAID, webKnossos).

synapse
ribbon synapse
conventional synapse
  A chemical synapse. A ribbon synapse has a presynaptic ribbon that holds vesicles (photoreceptors and bipolar cells
  in the retina); a conventional synapse has none (for example amacrine cell synapses). In Viking each side is its own
  structure on its cell (types "Ribbon Synapse" or "Conventional" before the cleft, "Post-synapse" after it), joined by
  a structure link. See Webvision for the anatomy.

  Also called: connector (CATMAID); synaptic partner pair; pre- and postsynaptic site.

tileset
  The images Viking displays: each pyramid level cut into fixed-size tiles (usually 256 x 256 pixels) on a grid,
  with no overlap. Nornir's `AssembleTiles` renders them from a {term}`tile pyramid` and the mosaic transform into a
  filter's `Tileset` folder.

  Also called: tile pyramid; precomputed chunks (Neuroglancer); tile source (CATMAID).

VikingXML
  The file Viking opens to load a volume (`Volume.VikingXML` by default). It lists each section's channels, pyramid
  levels, tilesets and transforms, and the slice-to-slice transforms. `CreateVikingXML` writes it. See
  [The VikingXML format](https://github.com/jamesra/Viking/blob/dev/Documentation/source/server/viking_volume_xml.rst).

  Also called: info file (Neuroglancer precomputed); datasource-properties.json (webKnossos); stack definition
  (CATMAID).
```

## Segmentation (SAM2)

```{glossary}
core recall
  The share of a cell's interior (10 pixels or more inside the traced edge) that SAM2's proposal covers. The goal is
  97.5 % or more. See {ref}`What accuracy to expect <what-accuracy-to-expect>`.

gold set
  A fixed, randomly drawn sample of locations whose masks a person has checked, used to measure every model the
  same way. See [Review masks in the segmentation gallery](../how-to/review-masks-in-the-segmentation-gallery.md).

merge rate
  The share of cells whose proposal covers 5 % or more of one neighbour's interior. Lower is better. See
  {ref}`What accuracy to expect <what-accuracy-to-expect>`.

model version
  The name of a trained model, `v<VERSION>.<EPOCH>`, for example `v5.7`: training run 5 after its pass 7 (counted
  from 0). It is not the number of the {term}`training set`. See
  [Train a segmentation model](../how-to/train-a-segmentation-model.md).

prompt
  What you give {term}`SAM2` to say which object you mean: clicks inside or outside it, a box, or a rough mask. In
  Viking a circle, painted strokes or a polygon becomes the prompt. See
  [How automatic segmentation works](../explanation/automatic-segmentation.md).

training set
  The images and masks exported from the annotation database to train a model, named `v<SET>` (`v4.1` is a
  re-export with the same rules). A changed export recipe is a new set number. See
  [Train a segmentation model](../how-to/train-a-segmentation-model.md).
```

## Servers and source code

```{glossary}
DBVersion step
  One numbered schema upgrade of an annotation database, written in Viking's `CreateUpdateDatabase.sql`. The
  database owner applies each step; operators do not.
  See [Back up the server data](../how-to/back-up-the-server-data.md).

Net4.8
dev
  The two branches of the Viking repository. `Net4.8` holds the Viking client people install (WCF), VikingAU and the
  WCF annotation server, in .NET Framework 4.8; `dev` holds the gRPC servers, Docker files and the gRPC clients, in
  .NET 10. See [Build and test from source](../how-to/build-and-test-from-source.md).

submodule pointer
  The commit of a submodule's repository that the parent repository records. After you commit inside a submodule,
  commit the new pointer in the parent too. `git submodule status` shows `+` where they differ. See
  [Build and test from source](../how-to/build-and-test-from-source.md).

VikingAU
  Viking's command-line tool for bulk annotation maintenance, such as recomputing the stored volume positions
  (`update-positions`) after a registration improves. See
  [Annotation data model](../explanation/annotation-data-model.md).
```
