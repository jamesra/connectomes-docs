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
  - "Viking:Servers/IdentityServer/DevTest/Config.cs"
  - "Viking:.cursor/skills/deploy-iis-services/SKILL.md"
  - "nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml (Pipeline, PythonCall, NoDelete)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml (status tag keys)"
---

# Glossary

The words Nornir and Viking use for the data, defined as the tools use them, with the word other tools use for the
same thing.

"Also called" lines name the word used by peer tools (CATMAID, webKnossos, Neuroglancer, VAST, SerialEM, IMOD,
TrakEM2) or in general image registration. Use the term on the left on this site. For retinal anatomy, see
[Webvision](https://www.webvision.pitt.edu/).

## Imaging

```{glossary}
chatter
  Light and dark stripes at a regular spacing, parallel to the knife edge, from the knife or block vibrating during
  the cut. See [Tell a knife mark or chatter from a membrane](../how-to/tell-a-knife-mark-or-chatter-from-a-membrane.md).

CMP
computational molecular phenotyping
  A light-microscope method that labels sections with antibodies against small molecules (for example GABA, glycine,
  glutamate, taurine) and classifies cells by their molecular signature. CMP sections are registered with the TEM
  sections, so a traced cell can be matched to its molecular class (Anderson et al. 2009, 2011).

  Also called: small-molecule immunocytochemistry; multiplexed molecular profiling.

crease
  The line where a section turned over on itself: the edges of a fold, or a single line where it bent. It runs
  straight across cells and is on one section only. See
  [Tell a fold's crease from a membrane](../how-to/tell-a-folds-crease-from-a-membrane.md).

en face
  Seen face-on. Of a contact (a synapse or gap junction), lying flat in the section, so the section holds a slab of it
  seen from above: a grey patch instead of a line. Analysis pages also say "en face" for the retina seen from above,
  the plane of RC1's sections. See
  [Tell a synapse or gap junction cut flat from a membrane cut at a slant](../how-to/tell-a-synapse-or-gap-junction-cut-flat-from-a-membrane-cut-at-a-slant.md).

  Also called: face-on; cut flat; tangential section (of a contact).

fold
  A place where a section folded over on itself while it was cut or picked up: a band darker than any membrane, on one
  section only. See [Tell a conventional synapse from an oblique membrane cut or a fold](../how-to/tell-a-conventional-synapse-from-an-oblique-membrane-cut-or-a-fold.md)
  and [Tell a fold's crease from a membrane](../how-to/tell-a-folds-crease-from-a-membrane.md).

knife mark
  A straight line left in a section by a nick or debris on the knife edge, along the cutting direction. Usually paler
  than the tissue (the section is thinner there) and may split. A nick marks the same place on a run of sections;
  debris marks one or a few. See
  [Tell a knife mark or chatter from a membrane](../how-to/tell-a-knife-mark-or-chatter-from-a-membrane.md).

  Also called: score; knife score.

MRC
  A file format for a stack of images, written by SerialEM and IMOD, with a header that holds the pixel size and, in an
  extended header, the stage position of each tile. Nornir imports one `.mrc` stack per section with `ImportMRC`. See
  [Import from DM4, MRC or a plain image folder](../how-to/import-from-dm4-mrc-or-a-plain-image-folder.md).

oblique cut
  A membrane that runs at a slant through the section's thickness, so it shows as a grey smudge without a sharp edge
  instead of a thin dark line.

RC1
  The Marc lab's rabbit-retina volume, the example volume on this site: serial-section TEM at 70 nm per section and
  2.18 nm per pixel, with {term}`CMP` sections. Its published papers are listed in
  [Example volumes](example-volumes.md).

recapture
  Imaging a section again, for example after a focus failure. The new capture folder takes the section number with a
  version letter (`0347B`), and Nornir imports the folder with the highest letter. See
  [Rebuild one section after replacing its tiles](../how-to/rebuild-one-section-after-replacing-its-tiles.md).

section
slice
  One thin physical cut from the {term}`block`, about 70 nm thick on RC1, and one Z level in the volume. Sections are
  numbered in cutting order; a lost section leaves a gap in the numbers. Nornir and Viking also say "slice" for the
  same thing.

  Also called: slice or z-slice (CATMAID, Neuroglancer); layer (TrakEM2); section (SerialEM, IMOD).

SerialEM
  The microscope-control program (University of Colorado) that captures each section as many overlapping tiles
  without an operator. It writes the stage position of every tile to an `.idoc` file, which Nornir imports.

idoc
.idoc
  The text file {term}`SerialEM` writes for a section: one block per tile with its image file and stage position.
  `ImportIDoc` reads it. See [Build a volume](../how-to/build-a-volume.md).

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

  Also called: piece or frame (SerialEM, IMOD); patch (TrakEM2).
```

## Building a volume (Nornir)

```{glossary}
About.xml
  An optional XML file in a volume's folder or a folder above it. `CreateVikingXML` merges its elements and `host`
  into every VikingXML it writes, so settings put there survive a rebuild. See
  [How About.xml works](../explanation/how-about-xml-works.md).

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

  Also called: texture or variance map.

brute-force registration
  The first, coarse step of registering a section to its neighbour: Nornir tries every rotation and shift of one
  image against the other and keeps the best match, so it needs no starting guess. `AlignSections` does it, on the GPU
  when one is available. See [Alignment theory](../explanation/alignment-theory.md) and
  [Run brute-force registration on GPU workers](../how-to/run-brute-force-registration-on-gpu-workers.md).

build appliance
  `nornir-build`, the container on a {term}`compute host` that runs Nornir: it reads captures and volumes on the NAS
  and runs the {term}`TEM scripts <TEMAlign>`. See [Run the build appliance](../how-to/run-the-build-appliance.md).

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

crushed
Quantized
CrushK
  How Nornir's import stores tiles deeper than 8 bits: each pixel becomes an 8-bit code, its count divided by a
  step of a few times the section's measured detector noise, kept in the `Quantized` {term}`filter`. `-CrushK` sets
  the step in noise sigmas (default 2.5). A step is small
  next to the contrast of a membrane or a vesicle, so tracing loses nothing visible. See
  [What the Nornir TEM pipeline does to the images](../explanation/nornir-tem-pipeline.md).

damaged section
  A section that is torn, folded, holed, warped, stained or partly without image. Most stay in the registration
  chain; one with a large hole or warp may be made a {term}`leaf section`. See
  [Recognise damaged and missing sections while tracing](../how-to/recognise-damaged-and-missing-sections-while-tracing.md)
  and [Handle damaged and missing sections](../how-to/handle-damaged-and-missing-sections.md).

  Also called: bad section.

dashboard
  The Nornir build dashboard: a web page, run beside `nornir-build` with a message broker, that shows each run's
  progress, status and log lines, and keeps finished runs in a database. See
  [Watch builds on the dashboard](../how-to/watch-builds-on-the-dashboard.md).

DefaultStosGroup
  An attribute of the `<Volume>` element in the {term}`VikingXML` that names the {term}`StosGroup` Viking opens with.
  Without it, or if that group does not load, Viking uses the first group in the
  file. `CreateVikingXML` writes none, but keeps a hand-added one and lists that group first; otherwise groups are in
  `-StosGroup` order. See
  [Choose the volume transform](../how-to/choose-the-volume-transform.md).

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

  Also called: layer or image version. Elsewhere "filter" means an image operation, not its result.

FinalStosMap
  The {term}`StosMap` a build places the volume from: one control section for each section, forming a chain to the
  {term}`center section`. `TEMAlign` picks it from the candidate pairs; a missing pair splits the chain. See
  [How StosMaps pick the pairs each VikingXML lists](../explanation/how-stosmaps-pick-the-pairs-each-vikingxml-lists.md).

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

LinearizeVolume
  The `TEMAlign` step that pulls each section's transform in {term}`SliceToVolume1` part of the way toward its best
  rigid fit (shift, rotation, one scale), making `SliceToVolumeLinear1` with less of the slow, false bending that
  adds up over many sections. See
  [SliceToVolume1 and SliceToVolumeLinear1](../explanation/slicetovolume1-and-slicetovolumelinear1.md).

locked
lock
  A mark (`Locked="1"` in {term}`VolumeData.xml`) on a section's {term}`transform` (mosaic) or {term}`filter` that
  stops Nornir from deleting or rebuilding it when its inputs change. Lock a mosaic that annotations were traced on
  before rebuilding around it. Set with `SetMosaicLock`, `SetTransformLock` and `SetFilterLock`; see
  [Lock and no-delete pipelines](nornir-locks-and-no-delete.md).

  Also called: frozen or pinned alignment.

macvlan
  A Docker network that gives a container its own MAC and IP address on the host's LAN or VLAN, so it is reached
  directly rather than through the host. The host itself cannot reach that address. See
  [Give the proxy and Identity their own address on the public VLAN](../how-to/give-the-proxy-and-identity-their-own-address-on-the-public-vlan.md).

Manual folder
  The `Manual` subfolder of a {term}`StosGroup` (for example `Grid32/Manual`). A `.stos` file there is that pair's
  result in the group on every run, copied over the group's own file and never registered again; Pyre saves hand
  fixes there. See [Protect a slice-to-slice pair](../how-to/protect-a-slice-to-slice-pair.md).

manual offset
  An offset between two {term}`tile`s of a section that an operator gives Translate, in the section's
  `Translated_Prune_ManualOffsets.csv`. Translate weighs it ten times any offset it measures. See
  [Fix a section's tile placement with manual offsets](../how-to/fix-tile-placement-with-manual-offsets.md).

  Also called: known offset (in Nornir's code and the {term}`Translate report`).

mask
  A 1-bit image that marks which pixels of an assembled section have data (where tiles cover the assembled image) and which are empty.
  `Assemble` writes it into a `Mask` filter beside each assembled image, and every slice-to-slice registration uses
  it so empty borders do not count.

  Also called: foreground mask, valid-data mask.

mosaic
  All tiles of one section plus the transform that places each tile, stored as a `.mosaic` file. The assembled image
  made from it is also called the mosaic.

  Also called: montage (SerialEM, IMOD, TrakEM2); stitched image (general image processing).

mosaic report
  `MosaicReport.html` in the volume folder, written by `TEMBuild`: one row per section with its assembled mosaic,
  to check before the sections are registered. See [Read the mosaic report](../how-to/read-the-mosaic-report.md).

no-delete
  A `nornir-build` run that deletes nothing: each output it would clean is logged and kept. Set per run with the
  global flag `-no-delete`, or always for one pipeline with `NoDelete="True"` in `Pipelines.xml`. It is not a dry run:
  stages still run and create missing outputs. See
  [Lock and no-delete pipelines](nornir-locks-and-no-delete.md).

pipeline
  One `nornir-build` command, defined as a `<Pipeline>` element in Nornir's `Pipelines.xml`, such as `Prune`,
  `Assemble` or `SetMosaicLock`. Its arguments are the command's options; its body walks the volume tree and runs
  {term}`stage`s. See [Write a Nornir pipeline stage](../how-to/write-a-nornir-pipeline-stage.md).

  Also called: workflow, task.

profile
  The cut through one process or soma on one section. One location marks one profile; two cells traced through one
  profile is a tracing error.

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

registration
  Finding the {term}`transform` that places one image on another so that the same structure lies on the same pixels:
  tiles into a {term}`mosaic`, each section onto its neighbour, then every section into the volume. Accurate
  registration is what lets a cell's trace continue from one section to the next. See
  [Alignment theory](../explanation/alignment-theory.md).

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

SliceToVolume1
SliceToVolumeLinear1
  The two whole-volume registrations `TEMAlign` publishes, as {term}`StosGroup`s. `SliceToVolume1` holds each
  section's {term}`slice-to-volume transform` at full resolution; `SliceToVolumeLinear1` is the same, pulled toward a
  rigid fit by {term}`LinearizeVolume`. Viking opens a Nornir volume in `SliceToVolume1`. See
  [SliceToVolume1 and SliceToVolumeLinear1](../explanation/slicetovolume1-and-slicetovolumelinear1.md).

stage
  One step of a {term}`pipeline`: a `<PythonCall>` element that runs one function from
  `nornir_buildmanager.operations` on each node the pipeline selects. See
  [Write a Nornir pipeline stage](../how-to/write-a-nornir-pipeline-stage.md). Not the same as the `Stage` mosaic, the
  tile positions imported from the microscope.

  Also called: step, task.

StosGroup
  A named set of slice-to-slice (or slice-to-volume) transforms made at one {term}`downsample`, such as `Grid32` or
  `SliceToVolume1`. `CreateVikingXML -StosGroup` picks which groups Viking loads, and the group name is the label in
  Viking's transform menu.

  Also called: no peer word; elsewhere this is one alignment run or alignment version.

StosMap
  The list of which section is registered to which control section. Nornir only registers the pairs it names.

  Also called: alignment pair list, section adjacency.

TEMAlign
TEMBuild
TEMImport
  The three scripts that build a TEM volume in the {term}`build appliance`, run in order: `TEMImport` imports the
  microscope's tiles, `TEMBuild` builds each section's {term}`mosaic`, and `TEMAlign` registers the sections and builds
  the volume. See [Run the TEM scripts](../how-to/run-the-tem-scripts.md) and
  [TEM script step names](tem-script-step-names.md).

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

Translate
  The first step of the `Mosaic` {term}`pipeline`: it measures the offset of each pair of overlapping tiles by
  correlating the overlap, then moves all tiles together until the offsets agree as well as possible. It removes the
  stage's position error but not tile distortion, which {term}`grid refine` handles. See
  [What the Nornir TEM pipeline does to the images](../explanation/nornir-tem-pipeline.md).

grid refine
  The step after {term}`Translate` in `Mosaic`, and the step after brute force for a pair of sections
  (`RefineSectionAlignment`): a {term}`grid` is laid over each tile or section and each grid point is moved
  separately, so local distortion is corrected as well as position. See
  [What the Nornir TEM pipeline does to the images](../explanation/nornir-tem-pipeline.md).

  Also called: elastic or non-rigid refinement.

Translate report
  The JSON file Translate writes per section (`Translated_Prune_TranslateReport.json`): the overlaps it could not
  measure, the {term}`manual offset`s it applied or skipped, how well the overlaps match, and why the section was
  flagged for review. See
  [Read the mosaic report and decide what to fix](../how-to/read-the-mosaic-report.md).

volume
  The registered stack of all sections of one sample. On disk, Nornir's volume is a folder tree of blocks, sections,
  channels, filters and levels; [How a Nornir volume folder is organised](../explanation/nornir-volume-structure.md)
  walks through it.

  Also called: dataset (webKnossos); stack or project (CATMAID); volume (Neuroglancer precomputed).

volume report
  `VolumeReport.html` in the volume folder, written by `TEMAlign`: the {term}`mosaic report`'s rows with each
  section's registered image added, to find where the sections stop lining up. See
  [Read the volume report for registration faults](../how-to/read-the-volume-report-for-registration-faults.md).

VolumeData.xml
  Nornir's build record: one file in each folder of the volume tree, listing what that folder holds and the inputs
  each product was built from. Only Nornir reads it; Viking reads the {term}`VikingXML` file. See
  [How a Nornir volume folder is organised](../explanation/nornir-volume-structure.md).

warp metric
  For each control point of a {term}`slice-to-slice transform`, the largest change of any corner angle of the
  triangles meeting there, between the two sections. Shifting, turning or evenly scaling scores zero; only bending
  scores. See [Read the stos warp-metric heat maps](../how-to/read-the-stos-warp-metric-heat-maps.md).

ZNCC
  Zero-normalized cross-correlation: how alike two images are, from -1 to 1. It is Nornir's score for a section
  pair: `ScoreStosGroupQuality` measures it where the `.stos` places the two sections and writes it to
  `stos_quality.json`. See
  [Score every pair with ScoreStosGroupQuality](../how-to/score-every-pair-with-scorestosgroupquality.md).

  Also called: normalized cross-correlation (NCC).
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

arrow circle
  The marker Viking draws on the adjacent section for a location on this one; half the location's size by default
  (**Adjacent Section Radius**).

Bidirectional
  A {term}`structure link` that points both ways, as a gap junction does. A one-way link has a source and a target, as
  a synapse does. **Bidirectional** on a structure link's menu switches a link between the two. See
  [Find synapse halves whose link points the wrong way](../how-to/find-synapse-halves-whose-link-points-the-wrong-way.md).

bookmark
  A named spot in a volume that you place with **Place Bookmark...** in the **Bookmarks** tab. It is kept on your own
  PC, not on the annotation server. See [Bookmarks and measuring](../how-to/bookmarks-and-measuring.md).

boundary marker
  A special kind of annotation: a point on the border between two tissue layers, with no parent and no links.
  Analyses join the markers of one border into a surface and read each annotation's depth between two such
  surfaces. For now known only by its {term}`structure type` ID (in RC1, `INL-IPL Boundary` and `IPL-GCL Boundary`).
  See [Boundary markers](../explanation/boundary-markers.md).

branch point
  A {term}`location` linked to three or more others, where a process forks. See
  [Trace across a branch point and a tangential process](../how-to/trace-across-a-branch-point-and-a-tangential-process.md).

  Also called: branch node (CATMAID, webKnossos).

Change Parent
  The **Change Parent...** item on a structure's right double-click menu. It moves the structure to another parent
  structure, for example a synapse half onto the cell it sits on, and saves at once. See
  [Fix a synapse half on the wrong cell or of the wrong type](../how-to/fix-a-synapse-half-on-the-wrong-cell-or-type.md).

child structure
parent structure
  A {term}`structure` that belongs to another: a synapse half or gap junction half is a child of the cell it sits on,
  its parent (the structure's `ParentID`). A cell has no parent. See
  [Child structures](../explanation/annotation-conventions.md#child-structures).

Delete Link
  The item on a {term}`location link`'s menu that removes only that link; the locations stay. It is how you cut the
  last link joining two parts of a cell before a split. See
  [Fix a cell traced into its neighbour, or join two pieces of one cell](../how-to/split-or-merge-a-cell.md).

entity set
  One table of the {term}`OData` service, such as `Structures`, `Locations` or `StructureLinks`. A query names an
  entity set, or one record of it, then options after `?`. See
  [Query annotations with OData](../how-to/query-annotations-with-odata.md).

  Also called: table, resource, collection.

Flip Direction
  The item on a one-way {term}`structure link`'s menu that swaps its source and target, so a link drawn from the
  postsynaptic half to the presynaptic half points the right way. See
  [Find synapse halves whose link points the wrong way](../how-to/find-synapse-halves-whose-link-points-the-wrong-way.md).

gap junction
  An electrical synapse: a patch where two cell membranes come very close and are joined by channels. In Viking it is
  a structure of type "Gap Junction" on each of the two cells, joined by a structure link. See Webvision for the
  anatomy.

  Also called: electrical synapse.

Go to Location ID
  The **Annotation > Go to Location ID** command (**F12**). A box takes a location's ID number and jumps there; IDs are
  numbered per volume. See [Share a location](../how-to/share-a-location.md).

island
  One {term}`location` of a cell, or a few linked to each other, that no {term}`location link` joins to the rest of
  the cell: a missed link, a doubled circle or a stray click. The cell's skeleton leaves it out. See
  [Find unlinked location islands inside a cell](../how-to/find-unlinked-location-islands-inside-a-cell.md).

  Also called: disconnected component; orphan node (skeleton tracing).

label
  A structure's free-text name for its class, such as `CBb6` or the broad `AC`; analyses group cells by it. Viking
  checks neither the names nor how doubt is written; each volume has its own convention (in RC1 a trailing `?`, as
  in `GC?`). See
  [Record a cell's class when the class is uncertain](../how-to/record-a-cells-class-when-the-soma-is-outside-the-volume-or-the-class-is-uncertain.md).

  Also called: class, cell type; annotation (CATMAID).

Last Editor
  A column in Viking's structure lists: the user who last saved any change to that structure or location; not who created it, and earlier
  editors are not kept. With the
  {term}`status tag`s it shows who is working on a cell. See
  [Work alongside other annotators](../how-to/work-alongside-other-annotators.md).

  Also called: last modified by.

Linked location
  The choice offered after a pen stroke over the arrow of a location on another section: it saves the outline as a new
  location linked to that one. See
  [Trace a cell and its connections](../how-to/trace-a-cell-and-its-connections.md).

location
  One shape on one section that marks where a structure is: a circle, a point, a line or an outline (polygon or
  curve). It belongs to one structure and is stored in mosaic space.

  Also called: node or treenode (CATMAID, webKnossos skeletons); for outlines, one section's part of a segment
  (VAST, webKnossos volume annotation).

location link
  A link between two locations of the same structure, usually on adjacent sections, that says they are the same
  process continued across the cut. Location links make up a cell's skeleton.

  Also called: edge (CATMAID, webKnossos skeletons).

merge
split
  Two Viking fixes for a wrong trace, both needing Review rights and neither undone by Ctrl+Z. A split cuts a
  structure at one {term}`location link`, so the part beyond it becomes a new structure; a merge joins two structures
  of the same type into one. See
  [Fix a cell traced into its neighbour, or join two pieces of one cell](../how-to/split-or-merge-a-cell.md).

  Also called: split and merge (proofreading in CATMAID, webKnossos, FlyWire). Not the {term}`merge rate` of SAM2.

mosaic space
volume space
  Two coordinate systems for points on a section. Mosaic space is the pixels of that section's own assembled
  mosaic at full resolution. Volume space is the same point after the section's {term}`slice-to-volume transform`, so
  all sections line up. Viking stores annotations in mosaic space; volume positions are computed from them.

  Also called: section (local, unaligned) coordinates and global (aligned, world) coordinates.

Needs Work
  A {term}`status tag` set on a cell (default key **F9**) to say it is not right yet; the cell's notes say what to
  fix. See [Answer a reviewer's notes after Needs Work](../how-to/answer-a-reviewers-notes-after-needs-work.md).

note
  Free text on a {term}`structure`, in the **Notes** tab of its properties window, for the next annotator: what is
  done, what is doubtful and why. Unlike a {term}`tag`, a note has no name and value. See
  [Label, tag and add notes to a cell](../how-to/label-tag-and-note-a-structure.md).

Off Edge
  An end mark on a location: the process leaves the volume there. Stored as `OffEdge`. A mark exists only where an
  annotator set it; see [Estimate how much of a cell lies outside the volume](../how-to/estimate-how-much-of-a-cell-lies-outside-the-volume-before-measuring-it.md).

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

parent chain
  A structure's parent, that parent's parent, and so on up to the cell. Viking refuses a {term}`structure link`
  between two structures in one parent chain, such as a synapse half and its own cell. See
  [Find synapse halves linked to their own cell](../how-to/find-synapse-halves-linked-to-their-own-cell.md).

  Also called: ancestors.

parent type
type tree
  The {term}`structure type` that a type's structures belong under, set per type in Viking's Structure Type
  Manager window (**F7**). A child may go under a structure of its parent type or of any type above it; a type
  with no parent type is not a child. The parent types together form the volume's type tree. See
  [Child structures](../explanation/annotation-conventions.md#child-structures).

pen loop
  A closed stroke drawn round a profile in Viking's Pen Mode, ending across its own start; it becomes an outline of
  the type you then pick. See
  [Draw and correct cell outlines](../how-to/draw-outlines-pen-and-segmentation.md).

Pen Mode
  Viking's drawing mode for outlines: you stroke round a profile with a pen or the mouse instead of placing a circle.
  Switch it with `*` on the numeric keypad or **Shift+8**; the status bar reads **Pen On** or **Pen Off**. See
  [Draw and correct cell outlines](../how-to/draw-outlines-pen-and-segmentation.md).

Questionable
  A {term}`tag` on one {term}`location` (**Shift+Q**) that says its tracer placed it as a best guess: a doubtful link,
  a possible merge with a neighbour. It changes no export or count; the guess counts as a fact until someone settles
  it. See [Settle a volume's Questionable locations](../how-to/settle-a-volumes-questionable-locations.md).

  Also called: uncertain, flagged for review.

SAM2
  Segment Anything Model 2 (Meta), the image segmentation model behind Viking's segmentation servers. It proposes a
  cell outline from a circle or painted strokes; an annotator accepts or corrects it
  ([Get and accept a segmentation proposal](../how-to/get-and-accept-a-segmentation-proposal.md)). How it works and how accurate it is:
  [How automatic segmentation works](../explanation/automatic-segmentation.md).

  Also called: automatic segmentation, auto-segment.

IoU
intersection over union
  How well a proposed mask matches the annotator's trace: the area they share divided by the area either covers, from 0
  to 1. Higher is better. See [How automatic segmentation works](../explanation/automatic-segmentation.md).

connectivity matrix
  A table of cell classes against cell classes: each entry counts the linked {term}`synapses <synapse>` (or
  {term}`gap junctions <gap junction>`) between the two. It counts only contacts joined to a partner by a
  {term}`structure link`, so an empty entry means no linked contacts, not no connection. See
  [Build a class-by-class connectivity matrix for RC1](../tutorials/build-a-connectivity-matrix.md).

skeleton
  A cell's {term}`location`s joined by its {term}`location link`s: a tree of points, one or more per section, with no
  smoothing or resampling. Export it as an {term}`SWC` file with
  [Get a cell's skeleton in Python](../how-to/get-a-cell-skeleton.md).

  Also called: skeleton or neuron (CATMAID); tree (webKnossos); centerline tracing.

status tag
  A {term}`tag` that says where a cell stands, set with one key and given your user name as its value:
  such as `In Progress`, `Check`, `Done` or `Needs Work` (for example `Done: <user name>`). See
  [Work alongside other annotators](../how-to/work-alongside-other-annotators.md) and
  [Review a finished cell](../how-to/review-a-finished-cell.md).

  Also called: review state, proofreading status.

structure
  One annotated biological object, such as a cell, a synapse or an organelle. A structure has a
  {term}`structure type`, can have a parent structure (a synapse's parent is the cell it sits on), and is drawn as
  locations on many sections.

  Also called: neuron or skeleton (CATMAID); tree or segment (webKnossos); segment (Neuroglancer, VAST); object.

structure link
  A link between two structures, usually the two sides of a synapse or gap junction. It is one-way (from source to
  target) or bidirectional. Structure links make up the circuit graph.

  Also called: connector link (CATMAID: presynaptic_to, postsynaptic_to); synaptic edge or connection.

fragment
  A piece of a cell traced as its own Cell structure and not yet joined to the rest: often the process across from
  a synapse, drawn just far enough to hold its postsynaptic half. Counted as a cell by every partner analysis until
  it is merged. See [Check whether unlabelled partners are fragments](../how-to/check-whether-unlabelled-partners-are-fragments.md).

  Also called: orphan, stub, partial reconstruction.

pooled share
  A class's share computed over all its cells' sites together: every cell's hits added, divided by every cell's
  sites. It weights each cell by its number of sites, so the most completely traced cells set it. Compare it with
  the median of the per-cell shares before reporting it; see
  [Report a pooled share or a median of cells](../how-to/choose-a-pooled-share-or-a-median-of-cells.md).

  Also called: pooled rate, pooled proportion.

zero-inflated share
  A per-cell share that is zero for most cells of a class, such as self gap junctions or same-cell synapses. Its
  median is 0 % whatever the other cells do, so it is summarised as the share of cells with any plus the median among
  those with any, or as a mean with an interval from resampling cells. See
  [Summarise a share when most cells have none](../how-to/summarise-a-share-when-most-cells-have-none.md).

  Also called: excess zeros; hurdle or two-part data.

tracing extent
  How much of a cell has been traced: its sites of one kind (such as gap junction halves), the locations drawn on it,
  its cable or the sections it spans. A cell traced further has more chances to show a rare event, so classes are
  compared at similar extent; see
  [Match cells on tracing extent before comparing rates between classes](../how-to/match-cells-on-tracing-extent-before-comparing-rates-between-classes.md).

  Also called: reconstruction completeness, tracing completeness.

stratified permutation test
  A permutation test that shuffles the group labels only within strata (bands) of another variable, such as tracing
  extent, so every shuffled data set keeps the same balance on that variable as the real one. See
  [Match cells on tracing extent before comparing rates between classes](../how-to/match-cells-on-tracing-extent-before-comparing-rates-between-classes.md).

  Also called: restricted or blocked permutation test.

p value
  The chance of a difference at least as large as the one measured if the groups were the same. A small p value says
  chance is an unlikely explanation, not that the difference matters. A test run on many pairs at once needs a
  {term}`false discovery rate` correction. See
  [Compare two cell classes statistically](../how-to/compare-two-cell-classes-statistically.md).

false discovery rate
FDR
q-value
  The expected share of false positives among the results you call significant. When many pairs are tested at once,
  the Benjamini-Hochberg procedure turns each {term}`p value` into a q-value: sort the m p values, multiply the i-th
  smallest by m / i, and keep each no larger than any after it. A 5% FDR keeps the pairs with q below 0.05
  (Benjamini and Hochberg 1995). See
  [Test many class pairs at once](../how-to/test-many-class-pairs-at-once.md).

regularity index
  How evenly a class's somata are spaced: the mean of each soma's nearest-neighbour distance divided by its standard
  deviation. Higher is more regular, but the value of random points depends on their number and on the region's
  shape, so compare with random patterns, not a fixed threshold. Somata near the edge of the region are not used as
  reference points, because a nearer neighbour may lie beyond the edge (Wässle and Riemann 1978). See
  [Measure a class mosaic's regularity and density](../how-to/measure-a-class-mosaic-regularity-and-density.md).

  Also called: conformity ratio.

Cavalieri
  Cavalieri's principle: the volume of any shape equals the sum of its cross-section areas times the section
  thickness. For a soma, take the area of its circle or outline on each section, times the section thickness (70 nm
  on RC1), and sum. See
  [Measure soma volume and how much circles inflate it](../how-to/measure-soma-volume-and-how-much-circles-inflate-it.md).

permutation test
  A test that shuffles the group labels (or one variable) over the cells many times and asks how often the shuffled
  data give a difference at least as large as the real one; that share is the p value. It assumes no distribution.
  See [Compare ON and OFF bipolar classes on the reciprocal share](../how-to/compare-on-and-off-bipolar-classes-on-the-reciprocal-share.md).

  Also called: randomization test.

bootstrap interval
percentile bootstrap
  A confidence interval made by resampling: draw as many cells as the sample holds, with replacement, compute the
  value, repeat thousands of times, and take the 2.5th to 97.5th percentile of the results. Whole cells are drawn,
  never single synapses. See
  [Put a confidence interval on a per-band median](../how-to/put-a-confidence-interval-on-a-per-band-median.md).

  Also called: bootstrap confidence interval.

sign test
  A paired test that counts only on which side each cell's difference falls (for example, how many cells have one
  group deeper than the other) and asks whether that split could come from a fair coin. See
  [Compare where AII cells get bipolar input with where they couple](../how-to/compare-where-aii-cells-get-bipolar-input-with-where-they-couple.md).

statistical power
  The share of studies of a given size that would find a true difference of a given size at p < 0.05. With low power
  a "no significant difference" says little. See
  [Estimate how many cells you need to compare two classes](../how-to/estimate-how-many-cells-you-need-to-compare-two-classes.md).

  Also called: power.

inclusion rule
  The rule that decides which cells enter an analysis, such as "at least 50 % of the halves linked". Choose it before
  looking at the result, from evidence other than the quantity measured, and report how many cells it kept. See
  [Measure linking completeness per class](../how-to/measure-linking-completeness-per-class-before-a-partner-analysis.md).

  Also called: inclusion criterion, cut.

coupling density
  Linked {term}`gap junction`s per µm of a cell's traced cable, with the cell as the sample. See
  [Compute gap-junction coupling density per µm of cable](../how-to/compute-gap-junction-coupling-density-per-um-of-cable-matched-on-extent.md).

sensitivity check
  Running one analysis again with one choice changed, such as counting the cells with a doubtful label in their
  stated class, to see whether the result depends on that choice. A result is robust when its direction, size and
  decision hold both ways. See
  [Check how a result moves when doubtful cells are counted](../how-to/check-how-a-result-moves-when-doubtful-cells-are-counted.md).

  Also called: sensitivity analysis, robustness check.

leaf section
  A section that the registration chain registers onto one neighbour, with no section registered onto it; the next
  section is registered past it. Damage, holes and warp are common reasons.

linking completeness
  The share of a cell's synapse or gap junction halves that are joined by a {term}`structure link` to a partner
  half on another cell. Partner counts rise with it, so it is measured before any partner analysis. See
  [Measure linking completeness per class](../how-to/measure-linking-completeness-per-class-before-a-partner-analysis.md).

  Also called: linked share, Linked %.

structure type
  The kind of a structure, such as Cell, Ribbon Synapse, Conventional, Post-synapse or Gap Junction. A type sets the
  name, colour, hotkey and allowed shapes, and the schema lists which types may be linked to which (permitted
  links). Each volume has its own list, and the lab that annotates it defines what each type means. See
  [Structure types belong to the volume](../explanation/annotation-conventions.md#structure-types-belong-to-the-volume).

  Also called: class, label or ontology term.

SWC
  A plain-text file format for neuron skeletons: one row per point with its number, type, x, y, z, radius and parent
  row. NEURON, navis and Vaa3D read it. See [Get a cell's skeleton in Python](../how-to/get-a-cell-skeleton.md) and the
  [SWC specification](https://swc-specification.readthedocs.io/).

GraphML
  An XML file format for a graph: its nodes (here cells) and edges (here connections between them), each with
  attributes. The Network export writes it as a `.graphml` file. See
  [Network export fields](../reference/network-export-fields.md#graphml) and the
  [GraphML specification](http://graphml.graphdrawing.org/).

NetworkX
  A Python library for building, reading and analysing graphs. It reads the Network export's {term}`GraphML` file.
  See [Analyse cell 180's connections in Python](../tutorials/analyze-a-cell-network.md) and the
  [NetworkX documentation](https://networkx.org/).

tag
  A name and an optional value attached to a {term}`structure` or a {term}`location`, drawn as `Name: Value` (for
  example `Soma: 1.0`). Annotators use tags to say what is done or doubtful. See
  [Label, tag and add notes to a cell](../how-to/label-tag-and-note-a-structure.md).

  Also called: label or annotation (CATMAID text label); property.

tangential process
  A process that runs along the section instead of through it, so it shows as a long profile on one to three
  sections. It is traced with one outline round the whole profile on each section, linked section to section. Older
  circle-traced cells may show "Hopscotch" (locations alternating between two sections), a workaround for the old 3D
  rendering that is no longer needed. See
  [Trace across a branch point and a tangential process](../how-to/trace-across-a-branch-point-and-a-tangential-process.md).

terminal
end mark
  A mark on the last {term}`location` of a branch that says why the trace stops: **Terminal** (the tip is
  visible), **Off Edge** (the process leaves the imaged volume), and the tags **Untraceable** (it cannot be
  followed further) and **Varicosity Cap** (it ends in a swelling). See
  [Mark the ends of a cell](../how-to/mark-the-ends-of-a-cell.md).

  Also called: ending or end node (CATMAID, webKnossos).

text version
  A written description that follows a figure or movie on this site and says everything the picture shows, for readers
  who cannot see it. See
  [Write alt text and a text version for a tissue figure](../how-to/write-alt-text-and-a-text-version-for-a-tissue-figure.md).

unmarked end
Unmarked process terminals
  A branch end nobody has marked: Viking draws its ID in orange with ` ?` after it. The item **Unmarked process
  terminals** on a location's right double-click menu lists the unfinished ends by section. See
  [Mark the ends of a cell and find unfinished branches](../how-to/mark-the-ends-of-a-cell.md).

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

TLP
  The file format of the [Tulip](https://tulip.labri.fr/) graph viewer. Viking's Network export (cells and their
  connections) and Morphology export (a cell's 3D skeleton) can be downloaded as TLP. See
  [Export annotations](../how-to/export-annotations.md).

Unknown structure
  A child structure for a contact between two cells that its tracer could not type (key **U**): a half on each cell,
  linked. It stays out of every synapse count until someone retypes it. See
  [Settle a volume's Unknown structures](../how-to/settle-a-volumes-unknown-structures.md).

  Also called: unclassified contact; uncertain synapse.

untraced section
  A section whose images are good but where nobody has traced yet, so every cell passing through skips it. Unlike a
  {term}`damaged section`, skipping it is a gap in the data: a branch, synapse or gap junction there is never seen.
  See [List a volume's untraced sections](../how-to/list-a-volumes-untraced-sections.md).

Untraceable
  A tag (default key **Shift+U**) on the last {term}`location` of a branch that cannot be followed further because a
  fold, tear, stain or missing tiles cover it, although the tissue goes on. See
  [Choose Off Edge or Untraceable at the end of a process](../how-to/choose-off-edge-or-untraceable.md).

Update Volume Positions
  The **Annotation > Update Volume Positions…** command. It recomputes the stored volume positions of the
  annotations on the sections you list, after those sections were re-registered. It needs the Review or Admin role and moves no
  annotation. See [Update volume positions](../how-to/update-volume-positions.md).

Varicosity Cap
  A tag (default key **Shift+V**) on the last {term}`location` of a branch that ends in a varicosity, a swelling. See
  [Mark the ends of a cell and find unfinished branches](../how-to/mark-the-ends-of-a-cell.md).

VikingXML
  The file Viking opens to load a volume (`Volume.VikingXML` by default). It lists each section's channels, pyramid
  levels, tilesets and transforms, and the slice-to-slice transforms. `CreateVikingXML` writes it. See
  [The VikingXML format](https://github.com/jamesra/Viking/blob/dev/Documentation/source/server/viking_volume_xml.rst).

  Also called: info file (Neuroglancer precomputed); datasource-properties.json (webKnossos); stack definition
  (CATMAID).
```

## Segmentation (SAM2)

```{glossary}
AutoPoly
Auto Polygonize
  Viking's switch (status bar **AutoPoly**, or **Annotation > Auto Polygonize Circles**) that sends each cell circle
  in view to the {term}`segmentation service` and shows the outline it returns as a {term}`proposal`. Circles of
  child structures, and circles smaller than **Auto Polygonize Min Size**, get none. See
  [Get and accept a segmentation proposal](../how-to/get-and-accept-a-segmentation-proposal.md).

core recall
  The share of a cell's interior (10 pixels or more inside the traced edge) that SAM2's proposal covers. The goal is
  97.5 % or more. See {ref}`What accuracy to expect <what-accuracy-to-expect>`.

gold set
  A fixed, randomly drawn sample of locations whose masks a person has checked, used to measure every model the
  same way. See [Review masks in the segmentation gallery](../how-to/review-masks-in-the-segmentation-gallery.md).

merge rate
  The share of cells whose proposal covers 5 % or more of one neighbour's interior. Lower is better. See
  {ref}`What accuracy to expect <what-accuracy-to-expect>`.

model row
  One entry of a segmentation host's `models.json`: a prefix (the host name `<prefix>.segmentation.<domain>` and the
  container `segmentation-<prefix>`) and the weights file it serves. See
  [Retire or rename a segmentation model row safely](../how-to/retire-or-rename-a-segmentation-model-row-safely.md).

model version
  The name of a trained model, `v<VERSION>.<EPOCH>`, for example `v5.7`: training run 5 after its pass 7 (counted
  from 0). It is not the number of the {term}`training set`. See
  [Train a segmentation model](../how-to/train-a-segmentation-model.md).

prompt
  What you give {term}`SAM2` to say which object you mean: clicks inside or outside it, a box, or a rough mask. In
  Viking a circle, painted strokes or a polygon becomes the prompt. See
  [How automatic segmentation works](../explanation/automatic-segmentation.md).

proposal
  An outline {term}`SAM2` returns for a {term}`prompt`, drawn over the circle in the cell's colour. Nothing is saved
  until you accept it; then it is saved as the cell's outline on that section. See
  [Get and accept a segmentation proposal](../how-to/get-and-accept-a-segmentation-proposal.md).

  Also called: suggested outline, predicted mask.

segmentation service
  One segmentation server running one {term}`SAM2` model, which Viking sends circles and paint to for proposed
  outlines. Your account may use the services your volume's administrator grants. See
  [Choose a segmentation service and model in Viking](../how-to/choose-a-segmentation-service.md).

  Also called: segmentation server, inference server.

training set
  The images and masks exported from the annotation database to train a model, named `v<SET>` (`v4.1` is a
  re-export with the same rules). A changed export recipe is a new set number. See
  [Train a segmentation model](../how-to/train-a-segmentation-model.md).
```

## Servers and source code

```{glossary}
ACME
  The protocol a certificate authority uses to issue and renew certificates without a person. `viking-certs` on the
  web host uses it to renew the shared certificate, from Let's Encrypt or, with {term}`EAB`, from another authority.
  See [How one certificate reaches every host](../explanation/how-one-certificate-reaches-every-host.md).

application pool
  An IIS worker-process group that one or more web applications run in. Each volume has its own pools (its .NET 4
  pool, and `net9-<volume>` for Export). See
  [Add a volume to the services](../how-to/add-a-volume-to-the-services.md).

application pool identity
  The Windows account an {term}`application pool` runs as. Where a volume's database is on another machine it is a
  domain account, because SQL Server signs in the pool by that account; IIS keeps its own copy of the password. See
  [Change an IIS pool account's password](../how-to/change-an-iis-pool-accounts-password.md).

build host
  A machine that runs `nornir-build` and holds the working folders of a build, with the volume itself often on the
  {term}`NAS`. How much memory and how many workers it can use:
  [Size a build host's memory and concurrency](../how-to/size-a-build-hosts-memory-and-concurrency.md).

CDC
change data capture
  A SQL Server feature that copies every change to the tracked tables into capture tables, read from the
  transaction log by a SQL Server Agent job. Each volume's annotation database keeps its edit history this way. See
  [Recover annotation history from change data capture](../how-to/recover-annotation-history-from-change-data-capture.md).

compose overlay
  An extra Docker Compose file merged after a stack's own compose files to vary the stack on one host, such as
  `compose.macvlan.yaml` (an own address on the LAN) or `compose.backend.yaml` (the proxy on the network it shares
  with the segmentation servers). `STACK_COMPOSE_OVERLAYS` in the stack's run env turns it on. See
  [How stack.ps1 builds a stack's compose command](../explanation/how-stack-ps1-builds-a-stacks-compose-command.md).

  Also called: override file, `-f` file (Docker Compose).

compose profile
  A named group of optional services in a compose file, started only when the profile is turned on (`STACK_PROFILES`
  or `-Profile`), such as `local-sql` in `viking-annotation`. Turning it off does not stop its containers. Not the
  same as a cell {term}`profile`. See
  [Turn a compose profile on or off safely](../how-to/turn-a-compose-profile-on-or-off-safely.md).

compose project
  Docker Compose's name (`-p`) for the containers and networks one compose command starts and later stops together.
  `stack.ps1` uses the {term}`stack` key as the name, unless the stack registry sets another; `docker compose ls`
  lists them. See
  [How stack.ps1 builds a stack's compose command](../explanation/how-stack-ps1-builds-a-stacks-compose-command.md).

compute host
  The Linux GPU server that runs `nornir-build`, the build dashboard and the segmentation servers. See
  [Ports and remote access](ports-and-remote-access.md).

correction set
section-correction map
  For one volume and one {term}`StosGroup`, how far points still sit from the consensus of the neighbouring sections
  after registration, stored as a sparse grid of offsets in volume nanometres. The section-correction service
  (`viking-corrections`) builds them from the annotations without changing them, and Viking uses them to straighten
  cells across sections. See
  [Operate the section-correction service](../how-to/operate-the-section-correction-service.md).

  Also called: residual field, correction map.

DBVersion step
  One numbered schema upgrade of an annotation database, written in Viking's `CreateUpdateDatabase.sql`. The
  database owner applies each step; operators do not. The highest `DBVersionID` is the schema version: see
  [Check a volume's annotation schema version](../how-to/check-a-volumes-annotation-schema-version-before-publishing-it.md).

default upstream
  Where the web host's proxy (`viking-proxy`) sends a connection whose host name is in none of its map lines:
  `VIKING_UPSTREAM_DEFAULT`, the IIS host unless set. A retired or mistyped model name lands there and fails with a
  certificate error. See [Where a segmentation request goes](../explanation/where-a-segmentation-request-goes.md).

dev box
  The Windows machine operators deploy from: it holds `Run/_host/targets.psd1` and runs `stack.ps1` against the other
  hosts. See [Host layout](host-layout.md#dev-box) and
  [Recover the dev box after a Docker Desktop or WSL restart](../how-to/recover-the-dev-box-after-a-docker-desktop-or-wsl-restart.md).

  Also called: the workstation, the GPU workstation.

DevTest Identity
  A small Identity server for tests (`Servers/IdentityServer/DevTest`, container `identity-devtest`) with one test
  user and the test clients, all in memory. The {term}`test stack`'s annotation server accepts only its tokens. See
  [Run the servers locally](../how-to/run-the-servers-locally.md); to debug the real Identity, see
  [Debug the Identity server locally](../how-to/debug-the-identity-server-locally.md).

digest
  The `sha256:...` hash that names one container image exactly. A tag can move to a new image; a digest cannot. See
  [Publish and pin a release image set](../how-to/publish-and-pin-a-release-image-set.md).

  Also called: image ID (for the local image), content hash.

EAB
external account binding
  An {term}`ACME` login tied to an account you already hold with a certificate authority that does not serve
  everyone, such as InCommon through a university IT department; `TLS_MODE=acme-eab` on the web host. See
  [Switch the web host between Let's Encrypt and ACME-EAB](../how-to/switch-the-web-host-between-lets-encrypt-and-acme-eab.md).

Export Portal
  The static page at `/Export/` on the IIS host where you choose a volume, cells and an export type; it builds the URL
  and calls that volume's own Export service (`/<volume>/Export`). It holds no data or settings. See
  [Deploy and check the Export Portal](../how-to/deploy-and-check-the-export-portal.md).

GHCR
  GitHub Container Registry (`ghcr.io`), where published container images such as the Nornir images and
  `viking-segmentation` are stored; hosts pull them from there. See
  [System context](../explanation/architecture/context.md).

grants database
  The database where Identity (Duende IdentityServer) keeps its stored grants, such as refresh tokens, and its
  automatically created signing keys, protected with the {term}`key ring`. It is useless without that key ring, so
  back up both from the same time. See
  [Moving the working Identity off the dev box](../explanation/moving-identity-off-the-dev-box.md).

gRPC
  The remote-procedure protocol the current Viking annotation servers and clients use. The older
  {term}`WCF` annotation server is the Net4.8 equivalent. See
  [Operate the dev box's gRPC annotation services](../how-to/operate-the-dev-boxs-grpc-annotation-services.md).

health check
  A command Docker runs inside a container on a timer; its result shows as `(healthy)` or `(unhealthy)` and changes
  nothing by itself. It says only that the probe passed from inside the container. See
  [What a Docker health check tells you](../explanation/what-a-docker-health-check-tells-you.md).

host.env
  `Run/_host/host.env` under the {term}`layout root`: the host settings file. It holds the machine's settings for every
  {term}`stack` on that host (domain, TLS mode, checkout folders, and `NORNIR_DOCKER_HOST_STACKS`, the stacks the host
  runs and the order `stack.ps1 all up` starts them), but no secrets. `Initialize-DockerHost.ps1` creates it from the
  example. See [Host layout](host-layout.md).

host secrets file
  `Run/_host/secrets/secrets.env` under the {term}`layout root`: the secrets every {term}`stack` on that host reads,
  such as each {term}`shared client secret`. It is read after `host.env` and before each stack's {term}`run env`, so
  a key in a run env, even an empty one, hides it. See [Host layout](host-layout.md).

Identity server
  The login server for Viking and the services. It checks your account, issues the sign-in token the annotation
  and other servers accept, and holds the list of who may open each volume. See
  [Update the Identity server safely](../how-to/update-the-identity-server-safely.md).

IIS
  Internet Information Services, the web server built into Windows. It runs the OData, Export and WCF annotation
  services for every volume. See {term}`IIS services` and
  [How the IIS services are deployed](../explanation/how-the-iis-services-are-deployed.md).

IIS host
  The Windows machine that runs the {term}`IIS services` for every volume; it is the `iis` {term}`target` and the
  default upstream of the web host's proxy. See
  [Build or rebuild the IIS host](../how-to/build-or-rebuild-the-iis-host.md).

IIS services
  The services that still run on Windows IIS rather than Docker: OData, Export and the WCF annotation server. All
  volumes run one shared copy of each. See
  [How the IIS services are deployed](../explanation/how-the-iis-services-are-deployed.md).

  Also called: legacy services, `viking-iis`.

introspection
  How a service checks a reference access token, which it cannot read itself: it sends the token to Identity's
  introspection endpoint (`/connect/introspect`), signing the request with its own id and secret, and Identity says
  whether it is valid and for whom. See
  [Register or replace the gRPC annotation service's introspection client](../how-to/register-or-replace-the-grpc-annotation-introspection-client.md).

issuer
  The Identity sign-in server that issues the tokens. Every token names its issuer's address, and each service
  accepts only tokens from the issuer it is set to (`VIKING_IDENTITY_URL` for the gRPC annotation services). See
  [Moving the working Identity off the dev box](../explanation/moving-identity-off-the-dev-box.md).

  Also called: authority, token issuer (OpenID Connect).

keep period
  How long a retired {term}`stack`'s image and files stay on the host as the quick way back: 14 days after it
  stopped, or until its replacement has run that long without a roll-back. See
  [Retire a stack from a host](../how-to/retire-a-stack-from-a-host.md).

key ring
  The folder of ASP.NET Core data-protection keys that Identity's sign-in server and management site share. It
  protects sign-in cookies, email links and Identity's stored signing keys and grants, and is itself encrypted with
  Identity's TLS certificate. See
  [Moving the working Identity off the dev box](../explanation/moving-identity-off-the-dev-box.md).

launch profile
  A named way to start a .NET project from Visual Studio or `dotnet run`, kept in the project's
  `Properties/launchSettings.json`: its address, environment (such as `Development`) and arguments. See
  [Debug the IIS services](../how-to/debug-the-iis-services.md).

layout root
  The one folder on each server host that holds every stack's settings, secrets, data, certificates and logs
  (`Run/`, `Data/`, `Certs/`, `Logs/`, ...): `/srv/docker` on Ubuntu, `D:\Docker` on Windows, set by
  `NORNIR_DOCKER_USER_ROOT`. See [Host layout](host-layout.md).

image tag
SHA tag
  The name after the `:` in a container image reference, such as `:latest`. A floating tag (`latest`, `cupy`) moves
  on every push; a versioned tag stays put. Viking and segmentation images get the first 8 characters of their build
  commit as their versioned tag (the SHA tag). See
  [Publish and pin a release image set](../how-to/publish-and-pin-a-release-image-set.md) and
  [Roll back an image](../how-to/roll-back-an-image.md).

migration
  One Entity Framework schema change to a database, applied in order. Identity applies the ones its databases lack
  each time its container starts, and some delete rows; a rollback then needs the database backup. See
  [Update the Identity server safely](../how-to/update-the-identity-server-safely.md). Annotation databases use
  {term}`DBVersion step`s instead.

  Also called: schema migration.

mirror
  One web address that serves a volume's section images, given as the URL of its VikingXML. Identity lists a
  volume's mirrors (**Image Set and Mirrors**) and sends clients to the enabled one with the lowest Priority. See
  [Move a volume to new web hosting](../how-to/move-a-volume-to-new-web-hosting.md).

NAS
  Network-attached storage: the lab's file server, which holds volumes and training sets and is mounted over SMB on
  build hosts and in WSL. See [Mount the NAS in WSL for the training mirror](../how-to/mount-the-nas-in-wsl-for-the-training-mirror.md).

Net4.8
dev
  The two branches of the Viking repository. `Net4.8` holds the Viking client people install (WCF), VikingAU and the
  WCF annotation server, in .NET Framework 4.8; `dev` holds the gRPC servers, Docker files and the gRPC clients, in
  .NET 9 and 10. See [Build and test from source](../how-to/build-and-test-from-source.md).

operator machine
  A Windows or Linux machine that deploys the stacks to the hosts over SSH with `stack.ps1 -Target`, but runs no
  service and holds no host secrets. It replaces or joins the {term}`dev box` as the place you deploy from. See
  [Set up a new operator machine](../how-to/set-up-a-new-operator-machine.md).

recovery model
  The SQL Server setting that decides how long the transaction log is kept. In `SIMPLE` (how `CreateUpdateDatabase.sql`
  creates every volume database) it is reused at once and log backups fail; in `FULL` it is kept until a log backup,
  which allows point-in-time restore. See
  [Back up the annotation transaction log and set a schedule](../how-to/back-up-the-annotation-transaction-log.md).

restart policy
  Docker's per-container rule for starting a container again after it stops or the host reboots: `no`,
  `on-failure`, `unless-stopped` or `always`. A container with `unless-stopped` or `always` comes back after every
  reboot, even one no {term}`stack` manages. See
  [Find containers a host runs outside its stacks](../how-to/find-containers-a-host-runs-outside-its-stacks.md).

reverse proxy
  A server that takes every incoming connection and passes it to the service behind it chosen by the name asked for.
  Viking's is `viking-proxy`, the one public entry on port 443. See
  [Route a name through the web host's proxy](../how-to/route-a-name-through-the-web-hosts-proxy.md).

run env
  A stack's own settings file, `Run/<stack>/<stack>.run.env` under the {term}`layout root`. It is read after the
  host's `host.env` and {term}`host secrets file`, so a key here wins over theirs. See
  [Host layout](host-layout.md).

Sam2Trainer
  The source repository for automatic segmentation: it trains the {term}`SAM2` models and holds the segmentation
  server. See
  [How Nornir, Viking and Sam2Trainer fit together](../explanation/how-nornir-viking-and-sam2trainer-fit-together.md).

scratch layout
  A private throwaway folder with a copy of a host's `Run/` settings, given to `stack.ps1` with `-Root`, so a
  settings change can be checked with `config` and `doctor` before the live stack reads it. See
  [Rehearse a stack change on a scratch layout](../how-to/rehearse-a-stack-change-on-a-scratch-layout.md).

  Also called: staging copy, dry-run configuration.

service account
  The domain account the IIS {term}`application pool`s run as (their {term}`application pool identity`) where a
  volume's database is on another machine. If it is locked or expired, every pool on it stops at its next restart.
  See [A service account is locked or expired](../how-to/recover-a-locked-or-expired-service-account.md).

shared client secret
  A `VIKING_<CLIENT>_CLIENT_SECRET` value that Identity and one client service (such as section correction,
  segmentation or a gallery) must both hold, with the same value, often on different hosts. It lives in each host's
  {term}`host secrets file`; `stack.ps1 secrets copy` moves it between hosts. See
  [Rotate a secret or client secret](../how-to/rotate-a-secret.md).

SNI
server name indication
  The host name a client sends at the start of an HTTPS connection, before anything is encrypted. The web host's
  proxy reads it to choose where to forward the connection ({term}`TLS passthrough`).

stack
  One unit that `stack.ps1` starts, stops and updates: a {term}`compose project` or a launcher script, named by its
  stack key (such as `viking-identity` or `nornir-build`), with its own `Run/<stack>/` folder. See
  [stack.ps1 commands](stack-commands.md).

submodule pointer
  The commit of a submodule's repository that the parent repository records. After you commit inside a submodule,
  commit the new pointer in the parent too. `git submodule status` shows `+` where they differ. See
  [Build and test from source](../how-to/build-and-test-from-source.md).

target
  A host that `stack.ps1` acts on from the {term}`operator machine`. The `-Target <name>` switch picks it; the name is
  the key of its entry in the {term}`targets file` (for example `compute`, `web` or `iis`). `all` with `-Target` acts
  on that entry's `Stacks`. Without `-Target` the command runs on the machine you type it on.

targets file
  `Run/_host/targets.psd1` on an {term}`operator machine`: one entry per host with its SSH login and folders, which
  `stack.ps1 -Target <host>` reads to reach that host. See
  [Set up the operator machine's targets file](../how-to/set-up-the-operator-machines-targets-file.md).

test stack
  The throwaway annotation server, SQL Server (database `AnnotationTest`) and {term}`DevTest Identity` that
  `Start-AnnotationTestStack.ps1` starts in Docker on your machine, rebuilt from the same data each run. Integration
  tests refuse to run against anything else. See [Run the servers locally](../how-to/run-the-servers-locally.md).

test application
  An IIS application beside a volume's own, named with `Test` appended (`/RC1Test`), whose OData, Annotation and
  Export run the Debug build against the same volume, so a fault can be reproduced with a stack trace. See
  [Add or remove a volume's test (Debug) IIS applications](../how-to/add-or-remove-a-volumes-test-iis-applications.md).

TLS passthrough
  The web host's proxy (`viking-proxy`) forwards an HTTPS connection to the server named in it without decrypting it,
  so each server holds its own certificate and sees the proxy's address as the caller's. See
  [Who calls a volume's OData](who-calls-a-volumes-odata.md).

  Also called: SNI passthrough, SSL passthrough.

upstream
  A server the web host's proxy forwards connections to, chosen by the host name in each connection; set by the
  `VIKING_UPSTREAM_*` keys and the segmentation models' map lines. A name in no map line goes to the
  {term}`default upstream`. See
  [Where a segmentation request goes](../explanation/where-a-segmentation-request-goes.md).

  Also called: backend, upstream server (nginx).

VikingAU
  Viking's command-line tool for bulk annotation maintenance, such as recomputing the stored volume positions
  (`update-positions`) after a registration improves, or moving a section's annotations to a rebuilt mosaic
  (`remap-to-tiles`, `remap-from-tiles`). Every verb and option:
  [VikingAU commands and options](vikingau-commands-and-options.md). Why the stored positions need refreshing:
  [Annotation data model](../explanation/annotation-data-model.md).

VLAN
  A virtual LAN: a separate network segment on shared switches. The proxy and Identity can take their own address on a
  public VLAN with {term}`macvlan`. See
  [Give the proxy and Identity their own address on the public VLAN](../how-to/give-the-proxy-and-identity-their-own-address-on-the-public-vlan.md).

WCF
  Windows Communication Foundation, the .NET Framework protocol used by the installed Viking client and the WCF
  annotation server, both in the Net4.8 branch. See {term}`Net4.8` and
  [Run the WCF annotation server locally](../how-to/run-the-wcf-annotation-server-locally.md).

WebApi
  Identity's Permissions API, served on its own port beside the sign-in (issuer) and management site, and reached
  through the proxy at `/webapi/`. See [How Viking sign-in tokens are checked](../explanation/how-viking-sign-in-tokens-are-checked.md).

web host
  The Linux server that runs `viking-proxy`, the one public entry on port 443, and the Viking services behind it,
  such as Identity. See [Ports and remote access](ports-and-remote-access.md).

WSL
  Windows Subsystem for Linux: the Linux environment inside Windows that the dev box uses for Docker Desktop and
  the training-set mirror scripts. See [Check and compact the WSL virtual disk](../how-to/check-and-compact-the-wsl-virtual-disk.md).
```

## The retina

Layer names as the RC1 pages use them. For the anatomy, see [Webvision](https://www.webvision.pitt.edu/).

```{glossary}
GCL
ganglion cell layer
  The innermost cell layer of the retina, holding the ganglion cells (whose axons form the optic nerve) and displaced
  amacrine cells. It lies below the {term}`IPL`.

ILM
inner limiting membrane
  The inner surface of the retina, facing the vitreous: the {term}`basal lamina` that the {term}`endfoot` of each
  {term}`Müller cell` rests on. It belongs to no cell. See
  [Recognise and trace a Müller cell through the layers](../how-to/recognise-and-trace-a-muller-cell-through-the-layers.md).

INL
inner nuclear layer
  The cell layer that holds the cell bodies of bipolar, amacrine, horizontal and Müller cells. It lies above the
  {term}`IPL`; a soma in the INL has a negative {term}`IPL depth`.

IPL
inner plexiform layer
  The synaptic layer between the {term}`INL` and the {term}`GCL`, where bipolar, amacrine and ganglion cells connect.

IPL depth
stratification
  Where in the {term}`IPL` a process or synapse lies: 0 at the INL/IPL border, 1 at the IPL/GCL border. Cells of one
  class branch at a typical depth (they stratify there); OFF cells stratify in the outer 40 % (below 0.4) and ON
  cells in the inner 60 % ([Lauritzen et al. 2013](https://doi.org/10.1002/cne.23244), PMID 23042441). In RC1 the borders are marked with the structure types `INL-IPL Boundary` and
  `IPL-GCL Boundary`. See [Place cells by depth in the retina](../how-to/place-cells-by-depth-in-the-retina.md).

  Also called: stratification depth, IPL percentage (0 to 100 %).

NFL
nerve fibre layer
  The innermost layer of the retina, inside the {term}`GCL`, where the {term}`ganglion cell` axons run along the
  retina towards the optic disc and leave the eye as the optic nerve. See
  [Trace a ganglion cell axon to the edge of the volume](../how-to/trace-a-ganglion-cell-axon-to-the-edge-of-the-volume.md).

  Also called: optic fibre layer, retinal nerve fibre layer (RNFL).

OPL
outer plexiform layer
  The synaptic layer between the outer nuclear layer (photoreceptor somata) and the {term}`INL`, where photoreceptors
  contact bipolar and horizontal cells. See [Trace a photoreceptor terminal](../how-to/trace-a-photoreceptor-terminal.md).

shared strata
  The {term}`IPL depth` bins where two cell classes both put at least 10 % of their IPL cable: where their processes
  run side by side and could contact each other. Not evidence of a connection. See
  [Measure a cell's stratification profile](../how-to/measure-a-cells-stratification-profile.md).

stratification profile
  The share of a cell's IPL {term}`cable length` in each {term}`IPL depth` bin. A class profile is the mean of its
  cells' profiles. See [Measure a cell's stratification profile](../how-to/measure-a-cells-stratification-profile.md).
```

## Cells and tissue

General anatomy of the central nervous system, as the tracing pages use it.

```{glossary}
AII amacrine cell
  A narrow-field, glycinergic {term}`amacrine cell` of the rod pathway: it receives the {term}`rod bipolar cell`s'
  ribbons and passes their signal on, by gap junctions with ON {term}`cone bipolar cell`s and by synapses from its
  {term}`lobular appendage`s onto OFF ones. See [Webvision](https://www.webvision.pitt.edu/) and
  [Count rod bipolar to AII convergence and divergence](../how-to/count-rod-bipolar-to-aii-convergence-and-divergence-per-aii-cell-matched-on-extent.md).

  Also called: AII, A2 amacrine cell; `GAC Aii` (an RC1 label).

amacrine cell
  An interneuron of the inner retina, with its soma at the inner edge of the {term}`INL` (or displaced to the
  {term}`GCL`) and processes in the {term}`IPL`. Most have no axon: the same processes receive and release, mostly
  GABA or glycine. See [Recognise and trace an amacrine cell](../how-to/recognise-and-trace-an-amacrine-cell.md).

annular gap junction
  A ring of gap junction membrane inside one cell: a junction plaque the cell has pulled in, with a piece of the
  other cell's membrane, as a closed double-membrane vesicle. It joins no cells and is not linked. See
  [Tell an annular gap junction from a gap junction at the membrane](../how-to/tell-an-annular-gap-junction-from-a-gap-junction-at-the-membrane.md).

  Also called: internalised gap junction, connexosome.

arboreal dendrite
  The fine, branching processes of an {term}`AII amacrine cell` in the inner (ON) part of the {term}`IPL`, where it
  receives rod bipolar ribbons and makes gap junctions with ON cone bipolar cells. See
  [Compare where AII cells get bipolar input with where they couple](../how-to/compare-where-aii-cells-get-bipolar-input-with-where-they-couple.md).

autapse
  A chemical synapse from a cell onto itself. In Viking it shows as a link whose presynaptic and postsynaptic halves
  have the same parent cell; such a link can also be an annotation error, so each is checked before it is counted. See
  [Audit same-cell chemical synapses](../how-to/audit-same-cell-chemical-synapses-autapse-or-merged-cells.md).

axon terminal
  The branched end of an axon, where the cell releases onto its partners: in the retina, for example, a bipolar
  cell's terminal in the {term}`IPL`, with its ribbons. It also receives synapses, so a postsynaptic site does not
  make it a dendrite. See
  [Recognise and trace a bipolar cell to its axon terminal](../how-to/recognise-and-trace-a-bipolar-cell-to-its-axon-terminal.md).

  Also called: axon arbor, terminal arbor, bouton (one swelling).

basal lamina
  A thin, even layer of extracellular matrix, with no membrane, round blood vessels and some other tissues; grey in
  TEM. See [Trace blood vessels](../how-to/trace-blood-vessels-and-the-cells-beside-them.md).

bipolar cell
  The neuron that carries signals from the photoreceptors to the inner retina: dendrites in the {term}`OPL`, soma in
  the {term}`INL`, and one axon down to an {term}`axon terminal` in the {term}`IPL` that releases from ribbons. Cone
  bipolar cells are ON or OFF by the depth of their terminal. See
  [Recognise and trace a bipolar cell to its axon terminal](../how-to/recognise-and-trace-a-bipolar-cell-to-its-axon-terminal.md).

bipolar cell conventional synapse
  A chemical synapse from a {term}`bipolar cell` with vesicles docked at the membrane but no {term}`synaptic ribbon`,
  facing a large {term}`postsynaptic density`; reported from cone bipolar cells. See
  [Tell a bipolar cell's ribbonless synapse from a ribbon synapse whose ribbon was missed](../how-to/tell-a-bipolar-cells-ribbonless-synapse-from-a-ribbon-synapse-whose-ribbon-was-missed.md).

  Also called: BC conventional synapse; BCC; ribbonless bipolar cell synapse.

central element
  A process deep in a photoreceptor terminal's invagination, below the ribbon and between the two
  {term}`lateral element`s; usually a rod or ON cone bipolar cell dendrite. See
  [Trace a photoreceptor terminal](../how-to/trace-a-photoreceptor-terminal.md).

  Also called: central process, invaginating dendrite.

cistern contact
  A contact with no vesicle cluster: one flat sac of smooth endoplasmic reticulum close under the sending cell's
  membrane, an even cleft, and a density like a {term}`postsynaptic density` on the other cell. Reported mostly on ON
  cone bipolar cell axons; what it signals is not known. See
  [Tell a cistern contact from a conventional synapse across sections](../how-to/tell-a-cistern-contact-from-a-conventional-synapse-across-sections.md).

  Also called: axonal cistern.

coated vesicle
  A round vesicle, larger than a {term}`synaptic vesicle`, with a fuzzy grey coat on the outside of its membrane; it
  forms from a coated pit when a cell takes membrane back in. An organelle, never a release site. See
  [Tell a coated vesicle or endosome from a synaptic vesicle near the membrane](../how-to/tell-a-coated-vesicle-or-endosome-from-a-synaptic-vesicle-near-the-membrane.md).

cone bipolar cell
ON cone bipolar cell
OFF cone bipolar cell
  A {term}`bipolar cell` that collects from cones. ON cells are excited by light and end in the inner part of the
  {term}`IPL` (sublamina b); OFF cells are excited by dark and end in the outer part (sublamina a). See
  [Webvision](https://www.webvision.pitt.edu/) and
  [Recognise and trace a bipolar cell to its axon terminal](../how-to/recognise-and-trace-a-bipolar-cell-to-its-axon-terminal.md).

  Also called: CBC. In RC1, for example, ON labels begin `CBb` and OFF labels `CBa`.

CBb6
  The RC1 label for one class of {term}`ON cone bipolar cell` in rabbit retina (`CBb` marks an ON class). It is a
  class name used in annotation {term}`labels <label>`, for example on cell 180 in the tutorials. The ON cone bipolar
  classes of RC1 and their gap-junction coupling are analysed in Sigulinsky et al. (2020) *J Neurosci* 40(23): 4483-4511,
  [doi:10.1523/JNEUROSCI.1810-19.2020](https://doi.org/10.1523/JNEUROSCI.1810-19.2020) (PMID 32332119).

dense-core vesicle
  A vesicle with a dark, solid core, larger than the clear synaptic vesicles, that carries peptides or other
  modulators. Usually alone or a few; an organelle child of its cell, never linked. See
  [Recognise organelles in the tissue](../explanation/recognise-organelles.md) and
  [Tell a dense-core vesicle or multivesicular body from a vesicle cluster at a release site](../how-to/tell-a-dense-core-vesicle-or-multivesicular-body-from-a-vesicle-cluster-at-a-release-site.md).

  Also called: DCV.

displaced amacrine cell
  An {term}`amacrine cell` whose soma lies in the {term}`GCL` among the ganglion cells instead of in the {term}`INL`.
  It has no axon into the {term}`NFL`, and its processes in the {term}`IPL` both receive and release. See
  [Tell a displaced amacrine cell from a ganglion cell in the GCL](../how-to/tell-a-displaced-amacrine-cell-from-a-ganglion-cell-in-the-gcl.md).

dyad
  One ribbon release site facing two postsynaptic processes; a triad faces three. See
  [Count ribbon synapse partners](../how-to/count-ribbon-synapse-partners-dyads-and-triads-per-class.md).

  Also called: triad (three partners).

endfoot
  The widened end of a glial process where it meets a blood vessel or the edge of the tissue; in the retina, mostly
  Müller cell and astrocyte endfeet. See [Trace blood vessels](../how-to/trace-blood-vessels-and-the-cells-beside-them.md).

  Also called: glial endfoot, end foot.

endosome
  A sac of membrane inside a cell, larger than a vesicle and often flattened or irregular, that holds membrane the
  cell has taken back in; common near release sites in busy terminals. No density on the cell opposite. See
  [Tell a coated vesicle or endosome from a synaptic vesicle near the membrane](../how-to/tell-a-coated-vesicle-or-endosome-from-a-synaptic-vesicle-near-the-membrane.md).

  Also called: endocytic cistern.

endothelial cell
  The thin cell that lines the inside of a blood vessel, facing the lumen, inside the {term}`basal lamina`. See
  [Trace blood vessels](../how-to/trace-blood-vessels-and-the-cells-beside-them.md).

fascicle
  A bundle of processes of similar size running side by side, as in the IPL and the nerve fibre layer. See
  [Trace a process through a bundle](../how-to/trace-a-process-through-a-bundle-of-same-size-neighbours.md).

ganglion cell
  The output neuron of the retina, with its soma in the {term}`GCL`, dendrites in the {term}`IPL` and one axon that
  runs in the {term}`NFL` to the optic nerve. See
  [Trace a ganglion cell axon to the edge of the volume](../how-to/trace-a-ganglion-cell-axon-to-the-edge-of-the-volume.md).

  Also called: retinal ganglion cell (RGC).

glycogen
  A store of sugar in the cytoplasm, seen in TEM as dark granules a little larger than ribosomes, lying free. Common
  in astrocytes and Müller cells, rare in neurons. See
  [Tell glial from neuronal profiles](../how-to/tell-glial-from-neuronal-profiles-by-their-contents.md).

heterochromatin
  Tightly packed DNA in the nucleus, seen in TEM as dark clumps, often just inside the nuclear envelope. Glial nuclei
  usually have more than neuronal ones. See [Recognise a soma's nucleus and organelles](../how-to/recognise-a-somas-nucleus-and-organelles.md).

horizontal cell
  An interneuron of the outer retina, with its soma at the outer edge of the {term}`INL` and processes running
  sideways in the {term}`OPL`. Its tips are the {term}`lateral element`s in photoreceptor terminals; in many mammals
  one type also has a thin axon ending in an axon terminal that contacts rods. See
  [Recognise and trace a horizontal cell](../how-to/recognise-and-trace-a-horizontal-cell.md).

internode
  The stretch of a myelinated axon covered by one {term}`myelin` sheath, between two {term}`node of Ranvier`s.

keyhole
  A loop of a cone {term}`bipolar cell` terminal closed by a gap junction with itself, round a fine
  {term}`amacrine cell` process that runs through it. See
  [Recognise a keyhole and trace the process through it](../how-to/recognise-a-keyhole-and-trace-the-process-through-it.md).

lateral element
  One of the two processes either side of the ribbon in a photoreceptor terminal's invagination, usually a
  {term}`horizontal cell` tip; the bipolar cell dendrites deeper in the pocket are the central elements. See
  [Trace a photoreceptor terminal](../how-to/trace-a-photoreceptor-terminal.md).

  Also called: lateral process.

lobular appendage
  A large swelling on an {term}`AII amacrine cell`'s processes in the outer (OFF) part of the {term}`IPL`, where it
  makes glycinergic synapses onto OFF cone bipolar cell terminals and receives some of their ribbons. See
  [Tell an amacrine varicosity from a bipolar cell terminal in the IPL](../how-to/tell-an-amacrine-varicosity-from-a-bipolar-cell-terminal-in-the-ipl.md).

  Also called: lobule.

microglia
  The resident immune cells of the central nervous system: small cells with a dark nucleus and thin, branching
  processes. See [Recognise microglia](../how-to/recognise-microglia-and-trace-their-processes.md).

microtubule
  A hollow tube of protein about 25 nm across that runs along a process; in TEM a small ring across the process, or
  a pair of thin lines along it. Many and loosely spaced in dendrites. See
  [Tell an axon from a dendrite on a section](../how-to/tell-an-axon-from-a-dendrite-on-a-section.md).

Müller cell
  The radial glial cell of the retina. Its soma lies in the {term}`INL`; its stalk runs across the layers, with thin
  sheets that wrap the neurons in each layer, and ends in an {term}`endfoot` at the {term}`inner limiting membrane`.
  See [Recognise and trace a Müller cell through the layers](../how-to/recognise-and-trace-a-muller-cell-through-the-layers.md).

  Also called: Müller glia, radial glia (of the retina).

multivesicular body
  A round body bounded by one membrane and holding many small vesicles, a few hundred nanometres across. An
  organelle child of its cell, never linked; not a release site, even where it touches the membrane. See
  [Recognise organelles in the tissue](../explanation/recognise-organelles.md) and
  [Tell a dense-core vesicle or multivesicular body from a vesicle cluster at a release site](../how-to/tell-a-dense-core-vesicle-or-multivesicular-body-from-a-vesicle-cluster-at-a-release-site.md).

  Also called: MVB.

myelin
  Glial membrane wrapped many times round an axon and pressed together; a ring of tightly packed dark lines in TEM.
  Made by oligodendrocytes in the central nervous system. See
  [Trace a myelinated axon](../how-to/trace-a-myelinated-axon-and-its-nodes.md).

neurofilament
  The intermediate filament of neurons, about 10 nm across, thinner than a {term}`microtubule`; common in larger
  axons, between their microtubules. See
  [Tell an axon from a dendrite on a section](../how-to/tell-an-axon-from-a-dendrite-on-a-section.md).

node of Ranvier
  A short gap, about 1 µm long, between two {term}`myelin` sheaths, where the axon's membrane is bare.

  Also called: node.

nucleolus
  A dense, round body inside the nucleus, about 1 to 2 µm across, with no membrane, where ribosomes are made. See
  [Recognise a soma's nucleus and organelles](../how-to/recognise-a-somas-nucleus-and-organelles.md).

oligodendrocyte
  The glial cell that makes {term}`myelin` in the central nervous system; a round, dark nucleus in dark cytoplasm. See
  [Trace a myelinated axon](../how-to/trace-a-myelinated-axon-and-its-nodes.md).

paranode
  Each end of a {term}`myelin` sheath, next to a {term}`node of Ranvier`, where the sheath opens into small
  cytoplasm-filled loops that sit on the axon.

pedicle
  The large, flat-based synaptic terminal of a cone photoreceptor, with many invaginations, each with a ribbon. See
  [Trace a photoreceptor terminal](../how-to/trace-a-photoreceptor-terminal.md).

  Also called: cone pedicle.

pericyte
  A contractile cell on a capillary, inside the vessel's basal lamina, whose thin processes wrap the endothelium. See
  [Trace blood vessels](../how-to/trace-blood-vessels-and-the-cells-beside-them.md).

postsynaptic density
  The dark, thickened stretch of the receiving cell's membrane across the cleft from a synapse's vesicles. In Viking
  it is the postsynaptic half, the target of the synapse's link. See
  [Recognise structures in the tissue](../explanation/recognise-structures.md).

  Also called: PSD; postsynaptic site.

reciprocal synapse
  A pair of synapses with opposite directions between the same two processes, close together; in the retina, an
  {term}`amacrine cell` process that receives a bipolar cell's ribbon and releases back onto the same terminal.
  Annotated as two synapses, each with its own halves and link. See
  [Recognise and trace an amacrine cell](../how-to/recognise-and-trace-an-amacrine-cell.md).

release site
  One ribbon's active zone. It may be drawn as more than one presynaptic half; each analysis page says how it merges
  them ([Count ribbon synapse partners](../how-to/count-ribbon-synapse-partners-dyads-and-triads-per-class.md)).

rod bipolar cell
  The ON {term}`bipolar cell` that collects from rods. Its {term}`axon terminal` lies deepest in the {term}`IPL`,
  near the {term}`GCL`, and its ribbons contact amacrine cells, mainly {term}`AII amacrine cell`s, not ganglion
  cells. See [Webvision](https://www.webvision.pitt.edu/) and
  [Count rod bipolar to AII convergence and divergence](../how-to/count-rod-bipolar-to-aii-convergence-and-divergence-per-aii-cell-matched-on-extent.md).

  Also called: RBC; `RodBC` in RC1 labels.

self gap junction
  A gap junction between two branches of the same cell. Both halves have the same parent; a coupling analysis counts
  them apart from links between cells. See [Recognise a keyhole and trace the process through it](../how-to/recognise-a-keyhole-and-trace-the-process-through-it.md).

sister branches
  Two branches of the same cell. A contact between them (a {term}`self gap junction`, for example) has both halves on
  that cell and is left out of counts between cells. See
  [Link a gap junction between sister branches of one cell](../how-to/link-a-gap-junction-between-sister-branches-of-one-cell.md).

soma
  The cell body: the part of a cell that holds the nucleus, from which its processes leave. A cell whose soma lies
  outside the volume is traced only as a fragment. See
  [Confirm a soma: nucleus, size and the sections it spans](../how-to/confirm-a-soma-nucleus-size-and-the-sections-it-spans.md).

  Also called: cell body, perikaryon.

spherule
  The small, round synaptic terminal of a rod photoreceptor, with one invagination holding its ribbon and partner
  processes. See [Trace a photoreceptor terminal](../how-to/trace-a-photoreceptor-terminal.md).

  Also called: rod spherule.

subsurface cistern
  A flat sac of endoplasmic reticulum close under a neuron's membrane, common in retinal neurons. With no density on
  the cell opposite it is not a contact; with one it may be a {term}`cistern contact`. See
  [Tell a cistern contact from a conventional synapse across sections](../how-to/tell-a-cistern-contact-from-a-conventional-synapse-across-sections.md).

synaptic ribbon
  A plate that stands up from the membrane at a ribbon synapse's release site and holds vesicles on its faces; on a
  section it shows as a dark bar ringed by vesicles. It is often longer than one section is thick, so one ribbon
  shows on several sections. See
  [Tell a ribbon synapse from a ribbon cut obliquely across sections](../how-to/tell-a-ribbon-synapse-from-a-ribbon-cut-obliquely-across-sections.md).

  Also called: ribbon.

synaptic vesicle
  A small, clear, round vesicle that holds transmitter; many of one size gather against the membrane at a
  {term}`release site`. See
  [Tell a coated vesicle or endosome from a synaptic vesicle near the membrane](../how-to/tell-a-coated-vesicle-or-endosome-from-a-synaptic-vesicle-near-the-membrane.md).

varicosity
  A swelling on a thin process, often holding vesicles and synapses; on an {term}`amacrine cell` a string of them
  runs along the {term}`IPL`, joined by stretches that can be under 100 nm across. See
  [Tell an amacrine varicosity from a bipolar cell terminal in the IPL](../how-to/tell-an-amacrine-varicosity-from-a-bipolar-cell-terminal-in-the-ipl.md).

  Also called: bouton en passant; swelling.

wide-field cell
  A neuron whose processes spread far from its soma, hundreds of micrometres or more, usually at one or two depths of
  the {term}`IPL`; in a volume most of its processes leave through the edge. A narrow-field cell's processes stay
  close to the soma. Used most of amacrine cells. See
  [Trace a wide-field process across many sections efficiently](../how-to/trace-a-wide-field-process-across-many-sections-efficiently.md).
```

## Measuring cells

Measures computed from a cell's {term}`skeleton`. Lengths are in µm in {term}`volume space`.

```{glossary}
branch order
  How many {term}`branch point`s lie between the soma and a point on the cell: 0 on a process leaving the soma, 1
  after the first branch point. See [Measure distance along the cable](../how-to/measure-distance-along-the-cable.md).

cable length
  The total length of a cell's traced processes: the sum of its {term}`location link` lengths. Hand-placed circles
  zig-zag a little, so it runs slightly long. See [Get a cell's skeleton in Python](../how-to/get-a-cell-skeleton.md).

  Also called: total neurite length, cable.

compartmental model
  A simulation of a neuron that cuts its traced tree into short cylinders (compartments), each with its membrane and
  internal resistance, and computes how voltage spreads between them. It inherits every gap and wrong radius in the
  tracing. See [Choose cells for a compartmental model](../how-to/choose-cells-for-a-compartmental-model.md).

convergence
  For a pathway from class A to class B, the number of different A cells with a linked synapse onto one B cell.
  {term}`divergence` is the reverse. Both run low where links are missing. See
  [Measure convergence and divergence of a pathway](../how-to/measure-convergence-and-divergence-of-a-pathway.md).

coverage factor
  For one cell class, the mean number of cells' fields (each the convex hull of a cell seen en face) over a point of
  the region. Near 1 means the class tiles the retina. See
  [Measure dendritic field coverage and tiling](../how-to/measure-dendritic-field-coverage-and-tiling.md).

d_lambda rule
  A common way to choose how finely {term}`NEURON` divides each section of a model: no piece longer than a tenth of
  the electrical length constant at 100 Hz, with an odd number of pieces per section. See
  [Open a cell's skeleton in a neuron simulator](../how-to/open-a-cells-skeleton-in-a-neuron-simulator.md).

divergence
  For a pathway from class A to class B, the number of different B cells one A cell makes a linked synapse onto. The
  reverse of {term}`convergence`.

generic label
  A label naming only a broad class (`AC`, `GAC`, `yAC`, `BC`, `CB`, `GC`) that could hide a subclass. Which broad
  labels matter depends on the pathway: an AII cell can hide behind `AC` or `GAC`, not the GABAergic `yAC`.

input resistance
  How much a cell's voltage changes at one point per unit of current injected there, in MΩ. Thin, distant processes
  have a higher input resistance than the soma, so the same synapse moves the voltage more there. See
  [Open a cell's skeleton in a neuron simulator](../how-to/open-a-cells-skeleton-in-a-neuron-simulator.md).

NeuroM
  A Python library that reads neuron skeletons such as {term}`SWC` files, finds faults that break a simulation (zero
  radii, zero-length segments, jumps) and measures them. See
  [Open a cell's skeleton in a neuron simulator](../how-to/open-a-cells-skeleton-in-a-neuron-simulator.md) and the
  [NeuroM documentation](https://neurom.readthedocs.io/).

NEURON
  A widely used simulator for {term}`compartmental models <compartmental model>` of neurons
  ([neuronsimulator.org](https://www.neuronsimulator.org/)), run here from Python; it reads SWC skeletons in micrometres. See
  [Open a cell's skeleton in a neuron simulator](../how-to/open-a-cells-skeleton-in-a-neuron-simulator.md) and
  [Place a cell's annotated synapses as inputs in a NEURON model](../how-to/place-a-cells-synapses-as-inputs-in-a-neuron-model.md).

path distance
  The distance from the soma to a point measured along the cell's processes, not in a straight line. See
  [Measure distance along the cable](../how-to/measure-distance-along-the-cable.md).

  Also called: path length, geodesic distance.

Sholl analysis
  Counting how many times a cell's cable crosses spheres centred on its root, every 5 µm out. The curve shows how far
  from the soma the cell puts its branches. See
  [Measure morphometrics across a class](../how-to/measure-morphometrics-across-a-class.md).
```
