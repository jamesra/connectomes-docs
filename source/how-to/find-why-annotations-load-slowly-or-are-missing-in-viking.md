---
page-kind: how-to
sources:
  - Viking-Net4.8:Clients/WebAnnotationModel/Store/ServerLoadErrors.cs (status-bar message, reasons, once per 15 s)
  - Viking-Net4.8:Clients/WebAnnotationModel/Store/StoreBase.cs (LoadNoun annotations; ReportLoadFailure)
  - Viking-Net4.8:Clients/WebAnnotationModel/Store/LocationLinkStore.cs, StructureLinkStore.cs, StructureStore.cs (LoadNoun)
  - Viking-Net4.8:Clients/WebAnnotationModel/Store/LocationStore.cs (GetAnnotationsInMosaicRegion with MinRadius)
  - Viking-Net4.8:Clients/WebAnnotationModel/RegionLoader/RegionLoader.cs (2000 px grid, level from 8 screen pixels, RegionUpdateInterval 180 s)
  - Viking-Net4.8:Clients/WebAnnotationModel/RegionLoader/SectionLocationPollPolicy.cs (IntervalMilliseconds 30000)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs (OnServerLoadFailed 12 s; RunAnnotationLoadWorkerAsync nearest section first; FreeExcessSections; section poll of the current and reference sections; ScheduleSectionLoadCheck)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/View/SectionLoadCheck.cs (%TEMP%\viking-section-load-check.log)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/Global.cs (Viking could not load annotations dialog)
  - Viking-Net4.8:Clients/Viking/NGVV/UI/Controls/SectionViewerControl.cs (SetOverlayVisiblity: Space, Ctrl+Space)
  - Viking-Net4.8:VikingChangelog.md (1.2.151 status-bar reason; 1.2.119 check after a step; 1.2.157 links after stepping back)
  - "connectomes-docs:source/reference/vikings-local-files.md (no annotations on disk; Logs folder)"
---

# Find why annotations load slowly or are missing in Viking

What to check, in order, when the tissue shows but some or all annotations do not, or take long to appear.

Viking keeps no annotations on your computer. It asks the volume's {term}`annotation server` for the annotations of
the area on screen, section by section, and keeps them in memory while you work nearby. So a missing annotation is
one of four things: it is hidden, it is too small to load at this zoom, it has not arrived yet, or the server did not
send it. Why it matters: a synapse half you can't see is one you may place twice, and a cell that looks unfinished
may be traced again by someone else.

## 1. Rule out hidden annotations

| Check | How |
| --- | --- |
| You are holding **Space** | **Space** hides every annotation while held; **Ctrl+Space** shows only the annotations. Release both. |
| A structure type is hidden | **Structure Types** tab: a struck-through, grey eye beside a type. Click it ([Hide and show structure types](hide-and-show-structure-types.md)). Hidden types stay hidden until you show them or restart Viking. |
| One annotation is hidden for a while | **Del** (or, from Viking Test 1.2.156, its small eye) hid it. Press **Insert** over the spot, or wait: it comes back by itself. From 1.2.156 an open eye at the top left of the view shows while any is hidden; click it. |
| Annotations are drawn too small to see | **Edit → Annotation Preferences**, **Smallest Rendered Size**: annotations smaller on screen are not drawn ([Viewer and Annotation Preferences](../reference/viewer-and-annotation-preferences.md)). |

## 2. Zoom in

Zoomed out, Viking asks only for annotations that are big enough to see: roughly, ones whose radius on screen is a few
pixels or more. Synapse halves, organelles and thin processes appear only as you zoom in. Zoom in on the spot; they
load within a few seconds.

## 3. Read the status bar

From Viking 1.2.151, when the server fails to send a section's annotations, the status bar under the view shows for
12 seconds:

```text
Section {n}: {what} did not load. {reason}
```

`{what}` is `annotations`, `location links`, `structure links` or `structures`. The same line is shown at most once
every 15 seconds, so it may not repeat while the problem lasts.

| `{reason}` | Cause | What to do |
| --- | --- | --- |
| `The server did not answer in time.` | The server or the network is slow, or the section has very many annotations in view. | Zoom in to a smaller area, wait, and step off the section and back. If it repeats, report it (step 6). |
| `The annotation server could not be reached.` | No network path to the server: your network, a VPN the lab requires, or the server is down. | Check that other web sites load, and the volume's OData address (step 5). |
| `The server denied access: {detail}` | Your sign-in expired, or your account lacks access to this volume. | Restart Viking and sign in again. Still denied: ask for access, and quote the detail. |
| `Server error: {detail}` or `HTTP 500 Internal Server Error.` (or another number) | The server failed while answering. Nothing on your computer causes this. | Report it with the whole line (step 6). |

Before Viking 1.2.151 a failed load left the view empty with no message. The version you run is in the window title
([Viking versions](install-viking.md#viking-versions)).

Two dialogs at start-up mean annotations are off for the whole session, not one section:

- `Viking could not load annotations.` The viewer stays open with images only.
- `No annotation servers were listed for this volume.` The volume has no annotation server.

Both are in [Connect to a volume](connect-to-a-volume.md), "If it doesn't work".

## 4. Know what is normal

These are how loading works, not faults:

- **The section you look at loads first**, then the sections nearest it. After a jump of many sections, the new
  section's annotations come in area by area.
- **After you step to a section**, Viking checks about a quarter of a second later whether the view's annotations
  arrived and asks again if not (from Viking 1.2.119). Before that, a section could stay empty until you panned or
  zoomed.
- **Annotations stay in memory for nearby sections only**: **Sections in Memory** (default 10) in Annotation
  Preferences. Going back to a section further away loads it again. **Concurrent Section Loads** (default 5) sets how
  many sections load at once ([Viewer and Annotation Preferences](../reference/viewer-and-annotation-preferences.md)).
- **Other annotators' edits arrive by themselves.** Viking asks the server for changes on the section on screen and
  the sections above and below every 30 seconds. An area it has already loaded is asked for again after 3 minutes.
  An edit made a moment ago may take that long to show; step off the section and back to see it sooner.
- **Tiles and annotations load separately.** Slow images are a different problem: see
  [Viewer and Annotation Preferences](../reference/viewer-and-annotation-preferences.md), "Image Loading", and
  [Clear Viking's image cache](clear-vikings-image-cache.md). Clearing the image cache does not touch annotations.

## 5. Check the server from your browser

Open the volume's OData address with one cell in it, for RC1:

<https://websvc.codepharm.net/RC1/OData/Structures(180)>

- It shows a short text record (`"ID":180`, `"Label":"CBb6"`): your network reaches the volume's web server. If
  Viking still shows `could not be reached`, the problem is between Viking and the annotation server; report it.
- It does not load, and other web sites do: the volume's server is down or unreachable from your network. Report
  it; nothing on your computer needs changing.
- No web sites load: your network is down.

For another volume, change `RC1`.

## 6. Restart, then report

1. Close Viking and open the volume again. Annotations are kept in memory only, so a restart asks the server for
   everything afresh.
2. Still missing: report it in the lab's Slack, as [Connect to a volume](connect-to-a-volume.md) says under
   "Reporting a problem". Add:
   - the status-bar line from step 3, copied as text;
   - a position where annotations are missing (**Ctrl+C** over the spot; [Share a location](share-a-location.md));
   - the time, with your time zone;
   - the newest session log from `%LOCALAPPDATA%\Viking\Logs` ([Viking's local files](../reference/vikings-local-files.md)).
     Each failed load is written there as a line containing `for section {n} failed:`, with the full error.
   - if a section stayed empty after a step: `%TEMP%\viking-section-load-check.log`, one line per step.

## Troubleshooting

| Symptom | Cause | What to do |
| --- | --- | --- |
| A section is empty until you pan or zoom (before Viking 1.2.119) | The load after the step was cancelled or dropped. | Pan a little; update Viking. |
| A cell's neighbours draw as full outlines instead of up and down markers, and its label turns orange as if it ended, after you stepped away and came back | The links to the sections above and below were dropped from memory (fixed from Viking 1.2.157, [not yet released](install-viking.md#viking-versions)). | Close and reopen the volume. |
| Annotations show but some sections can't be saved, after a **Transforms Missing** warning | A section transform did not download. | [Connect to a volume](connect-to-a-volume.md), "If it doesn't work". |
| Annotations sit beside the tissue, not on it | The section's registration or mosaic changed after they were placed. | [Report a bad section or registration](report-a-bad-section.md). |
| Someone's new cell is not there after a few minutes | They saved it on another section, or the save failed on their side (their **Change not saved** dialog). | Ask them for the structure number and go to it (**F11**; [Find a cell](find-a-cell.md)). |
| Viking is slow everywhere, with annotations on | Very many annotations in view, or many sections in memory. | Zoom in; lower **Sections in Memory** (keep it at 3 or more for smooth stepping). |

More messages: [Viking error messages](../reference/viking-error-messages.md).
