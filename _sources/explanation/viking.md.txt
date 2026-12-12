---
page-kind: explanation
sources:
  - "Viking-Net4.8:Clients/Viking/NGVV/UI/Controls/SectionViewerControl.cs (CalculateDownsamplesToRender)"
  - "Viking-Net4.8:Clients/VolumeModel/MappingBase.cs (NearestAvailableLevel)"
  - "Viking-Net4.8:Clients/VolumeModel/FixedTileCountMapping.cs"
  - "Viking-Net4.8:Clients/WebAnnotationModel/Objects/LocationObj.cs"
  - "Viking-Net4.8:Clients/Common/AccessibleVolumeSession.cs (SetAnnotationEndpointFromIdentity)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/Segmentation/SegmentationCommand.cs"
  - "Viking:Documentation/source/server/architecture.rst"
  - "Viking:Servers/AnnotationDatabase/dbo/Tables/Location.sql"
  - "Papers:19855814.pdf (Anderson et al. 2009, PLoS Biology: Viking viewer, section-space storage)"
  - "Papers:21118201.pdf (Anderson et al. 2011, J Microsc: one slice at a time like a book, triangles for adjacent-slice annotations, circles, many concurrent users)"
  - "Papers:21311605.pdf (Anderson et al. 2011, Molecular Vision: RC1; point and radius of the largest circle that fits inside a cell)"
---

# Viking: how annotators trace circuits

What Viking is for, the ideas behind it, and which pages show each action.

Viking is the program annotators use to trace cells, and the {term}`synapse`s and {term}`gap junction`s between
them, through the sections of an electron microscope {term}`volume`. The traced cells and their connections are the
circuit. Where Viking sits between the microscope and the analysis is
[From tissue to circuit](tissue-to-circuit.md).

## The volume it shows

Viking opens a volume that Nornir built ([Nornir](nornir.md)): one {term}`mosaic` per {term}`section`, and the
transforms that register the sections to each other. It reads one {term}`VikingXML` file that lists where the images
and transforms are, and draws each section in register with the volume.

A section is far larger than a screen: an RC1 section, about 250 µm across at 2.18 nm per pixel, is over 100,000
pixels wide.
Nornir stores each section at several {term}`downsample` levels. Viking loads only the tiles on screen, at the level
that matches the zoom, and draws coarser levels first while the finer tiles arrive. So the memory and network a
session needs depend on the screen, not on the size of the volume, and Viking works over an ordinary internet
connection.

Annotators work one section at a time and page up and down through the stack, like the pages of a book. Annotations
on the sections just above and below are drawn as guides (triangles in the original viewer), so a tracer sees where
each process continues (Anderson et al. 2011, *J Microsc*).

## What an annotator records

Everything traced is stored as four kinds of record (details in
[How annotations are stored](annotation-data-model.md)):

- A **{term}`structure`** is one object: a cell, a synapse, a gap junction, an organelle. Each has a
  {term}`structure type`; each volume has its own list of types.
- A **{term}`location`** marks where a structure is on one section: usually a circle, the largest that fits inside
  the process (Anderson et al. 2011, *Mol Vis*), or an outline, a line or a point.
- A **{term}`location link`** joins two locations of the same structure on different sections: the process
  continues across the cut. A cell's locations and links form its skeleton.
- A synapse or gap junction is a **child structure** of the cell it sits on. A **{term}`structure link`** joins the
  child structures of two cells: one-way for a chemical synapse (pre to post), both ways for a gap junction. These
  links are the edges of the circuit.

The [first Viking session](../tutorials/first-viking-session.md) walks through each of these on RC1 cell 180.

## Annotations follow the mosaic

Each location is stored in its section's own {term}`mosaic space`. The position in {term}`volume space` is a cache
computed through the section's {term}`slice-to-volume transform`. Viking maps every edit back to mosaic space before
it saves.

The reason: registration keeps improving. When a section's registration is corrected, the annotations stay on the
tissue they were drawn on, and only the cache is recomputed (Anderson et al. 2009). Had they been stored in volume
space, every correction would leave them pointing at the wrong place. For measurements across sections, use the
volume coordinates; see
[Mosaic space and volume space](annotation-data-model.md#mosaic-space-and-volume-space).

## Who does what

```{mermaid}
flowchart TB
    accTitle: Who does what in Viking
    accDescr: Identity signs the annotator in, lists volumes and gives the Viking client a token. The client reads VikingXML and tiles from the volume images, reads and writes annotations through the annotation service, and sends tiles and prompts to SAM2 segmentation. The annotation database behind the service is exported read-only over OData to Python, R or Excel.
    I["Identity:<br/>sign-in,<br/>volume list"] -->|"token"| V["Viking client<br/>(annotator's PC)"]
    T["Volume<br/>images"] -->|"VikingXML,<br/>tiles"| V
    V -->|"read, write"| A["Annotation<br/>service"]
    V -->|"tiles, prompt"| S["Segmentation<br/>(SAM2)"]
    A --> D[("Annotation<br/>database")]
    D --> O["OData:<br/>read-only export"]
    O --> R["Python, R,<br/>Excel"]
```

Summary: the client signs in at Identity, loads images from the volume, reads and writes annotations through the
annotation service, and asks the segmentation service for outlines; anyone can query the annotations through OData.

- **Identity** signs you in and lists the volumes you may open, with each volume's annotation service. Anonymous
  sessions can view but not annotate.
- **The annotation service** reads and writes one database per volume. Many annotators trace the same volume at
  once and see each other's work (Anderson et al. 2011, *J Microsc*).
- **{term}`OData`** serves the same database read-only, without an account, for export and analysis.

Which server runs where, and the gRPC annotation server used by VikingAU, is on
[Containers](architecture/containers.md).

## Segmentation proposes, the annotator decides

Drawing an exact outline by hand is slow. A segmentation service running {term}`SAM2` proposes one: Viking sends the
tiles under a circle or a painted brush mark, and the service returns an outline. The annotator accepts, corrects or
rejects it; nothing is saved until they accept. The proposal covers one structure on one section. It does not decide
which cell a process belongs to or where a synapse is. How to use it:
[Get and accept a segmentation proposal](../how-to/get-and-accept-a-segmentation-proposal.md).

## What Viking is not

- **Not an automatic connectome.** Every location link, every synapse and every structure link is placed or
  accepted by a person. The circuit is as good as the tracing and its review.
- **Not an image editor.** Viking draws the images Nornir built; it never changes them. A bad registration is fixed
  in Nornir or Pyre ([Correct a registration in Pyre](../how-to/correct-a-registration-in-pyre.md)), and the
  annotations follow.
- **Not the analysis tool.** Morphology, network and modelling analyses run on the exported data
  ([Export annotations](../how-to/export-annotations.md)).

## Where to go next

| To | Page |
|---|---|
| Install Viking | [Install Viking](../how-to/install-viking.md) |
| Learn the basics on RC1 | [Your first Viking session](../tutorials/first-viking-session.md) |
| Open a volume and log in | [Connect to a volume](../how-to/connect-to-a-volume.md) |
| Go to a cell by its number | [Find a cell](../how-to/find-a-cell.md) |
| Send someone a position | [Share a location](../how-to/share-a-location.md) |
| See the molecular (CMP) channels | [View molecular channels](../how-to/view-molecular-channels.md) |
| Draw outlines, use segmentation | [Draw and correct cell outlines](../how-to/draw-outlines-pen-and-segmentation.md), [Get and accept a segmentation proposal](../how-to/get-and-accept-a-segmentation-proposal.md) |
| Link locations and structures | [Structure types and links](../reference/structure-types-and-links.md) ("How a link is made") |
| Make figures | [Make figures from a volume](../how-to/capture-images-and-frames.md) |
| Export cells and connections | [Export annotations](../how-to/export-annotations.md) |
| Follow a cell's network | [Analyse a cell's network](../tutorials/analyze-a-cell-network.md) |
| Look up a key | [Keyboard shortcuts](../reference/viking/client/shortcuts.md) |
| Understand an error | [Viking error messages](../reference/viking-error-messages.md) |
| Read the record fields | [Annotation records](../reference/annotation-records.md) |

The words are in the [Glossary](../reference/glossary.md).

## Citation

Viking's design is described in Anderson JR et al. (2011) The Viking viewer for connectomics: scalable multi-user
annotation and summarization of large volume data sets. *Journal of Microscopy* 241: 13-28 (PMID 21118201). The
RC1 volume, and the largest-circle annotation convention, are in Anderson JR et al. (2011) Exploring the retinal
connectome. *Molecular Vision* 17: 355-379 (PMID 21311605). Section-space storage is in Anderson JR et al. (2009)
*PLoS Biology* 7(3): e1000074 (PMID 19855814).
