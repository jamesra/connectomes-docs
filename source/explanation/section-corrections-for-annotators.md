---
page-kind: explanation
sources:
  - Viking-Net4.8:Clients/Viking/NGVV/UI/Controls/SectionViewerControl.CorrectionShim.cs (UpdateCorrectionStatus, ToggleCorrectionShim, OnCorrectionStatusClicked, UpdateCorrectionShim)
  - Viking-Net4.8:Clients/Viking/NGVV/UI/ServiceErrorTracker.cs (ErrorText)
  - Viking-Net4.8:Clients/Viking.SectionCorrectionClient/SectionShimService.cs (SceneChanged, Reduce, ApplyFaded, CheckVersionAsync, DownloadAsync)
  - Viking-Net4.8:Clients/Viking.SectionCorrectionClient/SectionShimSettings.cs (Enabled, ShowOffset, FadeStartDownsample, FadeEndDownsample, Weight)
  - Viking-Net4.8:Clients/Viking.SectionCorrectionClient/SectionLatticeField.cs (Sample, trusted samples)
  - Viking-Net4.8:Clients/Viking.SectionCorrectionClient/GrpcSectionShimSource.cs (NotFound means no correction)
  - Viking:Servers/GrpcSectionCorrectionService/CorrectionRebuildRunner.cs (one set per annotation database and StosGroup)
  - Viking:Documentation/source/deployment/corrections.rst
  - Viking:Documentation/source/developerdocs/grpc/annotate-section-corrections.rst
  - Viking:docs/publication_notes.md (2026-10-22 joint registration fit; 2026-10-27 CurveFit dropped)
---

# Section corrections for annotators

What the **Corrections:** item in Viking's status bar means, what a correction map does to the picture you trace
on, and when to turn it off.

## The problem corrections solve

Nornir registers each section to its neighbours from the images alone, with the automated slice-to-slice registration
described in Anderson et al. 2009 ([PMID 19855814](https://pubmed.ncbi.nlm.nih.gov/19855814/),
[doi:10.1371/journal.pbio.1000074](https://doi.org/10.1371/journal.pbio.1000074);
[Alignment theory](alignment-theory.md)). After registration a neurite can still sit a little to one side on one
section and swing back on the next. Followed through many sections, a straight process looks like it jogs. While you
trace, that jog makes it harder to tell which profile on the next section is the same neurite.

The traced cells themselves measure that leftover error. A process runs smoothly through the tissue, so when many
traced processes all jump the same way on one section, the section is off, not the cells. The section-correction
service fits a shift for each place on each section that makes all the traced processes run as smoothly as it can, across
the whole volume at once. The result, for one volume and one {term}`StosGroup`, is a {term}`correction set`: a sparse
grid of offsets in nanometres for each section.

Because the map is built from annotations, it exists only where cells have been traced. Away from traced cells there
is no offset, and nothing moves.

## What Viking does with the map

When the open {term}`annotated volume` has a correction service, Viking downloads the map for the section on screen
(and the sections next to it, so stepping is instant) and shifts the view:

- **One shift for the whole view.** Viking samples the map at the centre and four corners of the window and moves the
  image by their mean. It is a translation of the screen, not a warp: it does not bend, rotate or stretch the
  tissue. Pan to another area and the shift follows that area's offsets.
- **Fades in as you zoom in.** Zoomed out, a single shift for the view is not accurate enough to trust. At
  {term}`downsample` 8 and above no shift is applied, at 4 and below the full shift is applied, and in between it
  grows smoothly. The two limits are preferences
  ([Viewer and Annotation Preferences](../reference/viewer-and-annotation-preferences.md), "Section Corrections").
- **Annotations move with the image.** Tiles and annotations are drawn through the same shifted view, so a circle
  stays on its profile. The pointer is mapped back through the shift, so whatever you draw is saved at its true
  position. Corrections never change stored annotations, the images or the registration.
- **It follows the transform you are viewing.** A correction set belongs to one StosGroup. Viking asks for the set of
  the transform ticked under **Volume → Transform** ([Choose the volume transform](../how-to/choose-the-volume-transform.md)).
  If the service has no set for that transform, or you choose **None**, nothing is shifted.
- **It slides, it doesn't jump.** When you toggle corrections, or an offset arrives after the section is drawn, the
  view glides to the new position in a quarter of a second.

## The status bar item

Click the item to switch corrections on or off; the choice is saved with your annotation preferences.

| Status bar shows | Meaning |
|---|---|
| **Corrections: On** (green) | The view is shifted by the correction map. With **Show the correction offset (nm) in the status bar** on, the shift follows, e.g. **Corrections: On - 2.4x, 16.8y nm**. `0.0x, 0.0y` means no offset here: zoomed out past the fade, no traced cells nearby, or no set for this transform. |
| **Corrections: Off** (red) | The service is there, but you turned corrections off. You see the registration alone. |
| **Corrections: None** (grey) | The annotated volume has no correction service. Clicking does nothing. |
| **Corrections: Error** (red) | The service could not be reached or failed. The view is not shifted by anything new. Click for the full message, service URL and database (with a **Copy** button); Viking retries every 30 seconds while corrections are on and the item returns to **On** once a request succeeds. |

## When to turn corrections off

Leave them on for tracing: they make a process easier to follow from section to section.

Turn them off, look, then turn them back on, when:

- **You are judging the registration.** Corrections hide part of the registration error. Before reporting a
  misaligned section, look with corrections off too, and say in the report whether the problem shows with
  corrections on, off or both ([Report a bad section](../how-to/report-a-bad-section.md)).
- **A section moves when nothing else does.** A shift can be wrong where few cells are traced or where a cell really
  bends. If a neurite lines up better with corrections off, trust the image without them and report the spot.
- **You compare with a screenshot or someone else's view.** Two people with different settings see the image
  shifted differently by up to the size of the offset. Share positions with **Ctrl+C**
  ([Share a location](../how-to/share-a-location.md)) rather than by pointing at a picture.

## What a correction means for the tissue, and what it cannot show

A correction moves the picture so that a process you follow keeps its place from section to section. It is an
estimate of leftover registration error pooled over many traced cells, applied as one shift per view. It does not
measure the tissue: it assumes processes run smoothly, so a neurite that really bends sharply on one section can pull
the estimate, and where few cells are traced the map is empty. A torn or folded section is fitted separately and a
smooth map still cannot follow the edge of a tear, so such a section stays rougher than its neighbours. Because
corrections change only the view, saved and exported positions stay in the registered volume. Judge any suspect
alignment with corrections off.

## How fresh the map is

The service checks daily and rebuilds a volume's maps on its own after annotations or registrations change, once
editing has paused for a while, and once a week in full. A cell you traced this morning usually has no effect on the map until the next
rebuild. Operators can check build times and rebuild by hand:
[Operate the section-correction service](https://github.com/jamesra/Viking/blob/dev/guides/how-to/operate-the-section-correction-service.md).
