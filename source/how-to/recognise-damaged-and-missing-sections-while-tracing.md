---
page-kind: how-to
sources:
  - Viking-Net4.8:Clients/MonogameXNAGraphicsShared/Views/SectionNumberOverlayView.cs (GetColorForSection, MissingColor)
  - Viking-Net4.8:Clients/Viking/NGVV/UI/Controls/SectionViewerControl.cs (StepNSections, SectionExistsInVolume, VolumeHasTransforms, HandleSectionNumberOverlayPen, Clear to black)
  - Viking-Net4.8:Clients/Viking/NGVV/Util/SectionStepper.cs
  - Viking-Net4.8:Clients/VolumeModel/Volume.cs (GetReferenceSectionAbove, GetReferenceSectionBelow)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/View/SectionAnnotationsView.cs (adjacent section views)
  - Viking-Net4.8:Clients/Viking/NGVV/UI/VolumeControls/SectionList.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs (OnContinueLastTrace, ReturnToLastEditedLocation)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/View/LocationLinkView.cs (IsValidLocationLinkTarget)
  - Viking-Net4.8:Clients/Viking.UI.WPF/Forms/ViewerPreferencesDialog.xaml (Section Number Overlay)
  - "RC1 VikingXML:https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML (section numbers; 2026-12-06)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (LocationLinks of cell 180: 5689-5690 sections 100-103, 5821-5825 sections 204-207; 2026-12-06)"
  - "connectomes-docs:media/scripts/damaged_section_figures.py (fold on 253, tear on 257, dirt on 261, no image on 86: views fitted from OData circles, Viking's Auto contrast)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Structure 92521 Notes: section 261 blown, cannot recapture; 2026-12-06)"
  - "viking-net48:Clients/Viking/WebAnnotation/ViewModel/LocationLinksMenu.cs at 6f2b4887a"
---

# Recognise damaged and missing sections while tracing

How to tell, while tracing in Viking, whether a section is missing or damaged, how to carry a cell across it, and how
to judge a link that jumps several sections.

A **missing** section is a section number the volume does not have: it was never imaged or was lost. A
{term}`damaged section` is in the volume, but torn, folded, holed, warped, stained or partly without image in places.
Damage comes in degrees, from a few specks to a hole across the cell you trace, so judge each place, not the section
as a whole. Neither damage nor a missing number is a reason to stop a cell, but a jump across readable sections is:
the cell may branch or touch a partner there. Operators decide what to do with a bad section; their page is
[Handle damaged and missing sections](handle-damaged-and-missing-sections.md).

Badly damaged sections are sometimes a {term}`leaf section` of the registration chain: registered onto one
neighbour, with nothing registered onto them, so the next section is registered past them. Viking shows no sign of
it, and a leaf can still be readable over most of its area. Across a leaf, and across any stretch of damage, traces
may need more care: a process can sit a little off its place on the neighbours, or move further than usual between
the two readable sections on either side. To list the cells whose tracing stops at such a place, see
[Find open ends next to a missing or damaged section](find-open-ends-next-to-a-missing-or-damaged-section.md).

## See a missing section

1. Look at the column of section numbers on the left edge of the view. A number the volume does not have is drawn in
   **red** with a fine checkerboard fill (in a registered volume such as RC1).
2. Press **=** or **-**. Viking steps over missing numbers: in RC1, **=** on section 100 goes to 103, because 101 and
   102 are missing.
3. To see every section the volume has, open the **Sections** tab in the panel on the left. Missing numbers are not
   listed.

Across a missing section, Viking shows the annotations of the nearest section that exists as the adjacent ones
(the circles with arrows). Continue the cell as on any other section
([Trace a cell and its connections](trace-a-cell-and-its-connections.md), "Continue onto the next section"). A link
from 100 to 103 joins neighbouring sections; nothing was skipped.

If the section number column is hidden, turn it on in **Edit → Viewer Preferences → Section Number Overlay**. With a
pen you can tap a number in the column to go to that section ([Set up a pen tablet](set-up-a-pen-tablet.md)).

## See damage on a section

Viking does not mark damage; you see it in the image. Step back and forth (**-**, **=**) and compare with the
neighbours. The same section can be unreadable in one place and fine a few micrometres away:

| What you see | What it is | Can you trace through it? |
| --- | --- | --- |
| A dark band where the tissue looks doubled or smeared | A fold: two layers of the section lie on top of each other. | Not inside the band; the rest of the section is usable. |
| A bright gap with torn tissue edges | A tear: no tissue there, so the beam passes freely. | Not across the gap. |
| A black area with straight edges | No image there (tiles missing). Black is also what you see while tiles still load. | Wait a few seconds; if it stays black, no. |
| Dark spots or a haze over the membranes | Stain precipitate or dirt. | Often yes, with care at membranes and synapses. One speck alone: [Tell a stain-precipitate speck from a dense-core vesicle or glycogen](tell-a-stain-precipitate-speck-from-a-dense-core-vesicle-or-glycogen.md). |
| The whole field shifts or turns against the sections above and below | A registration error, not damage to the tissue. | Don't trace across it: links would join different cells. Tell the volume's administrator, with the position (**Ctrl+C**, [Share a location](share-a-location.md)). |

The four examples below are RC1, each section shown between its neighbours at the same place and the same zoom,
drawn in the registered volume's orientation as Viking shows them. The yellow ticks point at the same place on every
section. The fold and the tear run much further than the view: each crosses the whole section. Each picture shows
one kind of damage at one place; it does not say the whole section is unreadable.

```{image} ../_static/figures/damaged-sections/fold.jpg
:alt: Three electron micrographs of the same place on RC1 sections 252, 253 and 254, side by side, yellow ticks pointing at the centre. On 253, labelled fold, a black area with straight edges covers the lower left of the view, with fainter overlapping layers inside it, and a thin dark crease runs from it to the right edge; neurites show in the rest of the view. On 252 and 254 the same place shows neurites and their membranes, with no black area.
:target: ../_static/figures/damaged-sections/fold.jpg
```

**Fold**, section 253, between 252 and 254. Where the section folded over, the beam passes through two or more
layers, so the fold is darker than any membrane and its edges are straight. Beside it a thin crease crosses the
neurites. The neurites under the fold are on 252 and 254: trace them there. A narrower fold, on section 205, is in
[Tell a conventional synapse from an oblique membrane cut or a fold](tell-a-conventional-synapse-from-an-oblique-membrane-cut-or-a-fold.md), "A fold".

```{image} ../_static/figures/damaged-sections/tear.jpg
:alt: Three electron micrographs of the same place on RC1 sections 256, 257 and 258, side by side, yellow ticks pointing at the centre. On 257, labelled tear, a white band with ragged edges runs from top to bottom through the centre: there is no tissue in it. On 256 and 258 the same place shows neurites with no gap.
:target: ../_static/figures/damaged-sections/tear.jpg
```

**Tear**, section 257, between 256 and 258. The gap holds no tissue, so it is white. The tissue on either side of a
tear has moved apart, so the two edges don't fit together, and on one side the neurites may sit a little off their
places on the neighbouring sections. Don't link across the gap on this section; carry the cell from 256 to 258.

```{image} ../_static/figures/damaged-sections/dirt.jpg
:alt: Three electron micrographs of the same place on RC1 sections 259, 261 and 262, side by side, yellow ticks pointing at the centre. On 261, labelled dirt, the tissue is hazy and low in contrast, membranes are blurred, and black specks of different sizes lie over it. On 259 and 262 the same neurites show with sharp membranes and no specks.
:target: ../_static/figures/damaged-sections/dirt.jpg
```

**Dirt and haze**, section 261, between 259 and 262 (RC1 has no section 260, so **-** steps from 261 to 259).
Black specks lie over the tissue and the membranes are blurred, but the neurites are the same ones as on 259 and 262.
You can follow large processes across it. Don't judge a synapse or gap junction from this section alone: check the
neighbours. The notes of gap junction 92521 call this section "blown": it could not be imaged again at higher
magnification.

```{image} ../_static/figures/damaged-sections/black.jpg
:alt: Three electron micrographs of the same place on RC1 sections 85, 86 and 88, side by side, yellow ticks pointing at the centre. On 86, labelled no image, a black square with straight edges, turned at an angle, covers the centre of the view; cell bodies with large round nuclei show around it. On 85 and 88 the same place shows the cell bodies and the cytoplasm and small processes between them, with no black area.
:target: ../_static/figures/damaged-sections/black.jpg
```

**No image**, section 86, between 85 and 88 (RC1 has no section 87). A square about 6 µm across has no image: it
stays black however long you wait, and its edges are straight. The square is turned because Viking draws the section
in the registered volume's orientation. This view is zoomed out further than the three above (see the scale bar).
Whatever lies under the square is on 85 and 88: trace across it from there, as in "Carry a cell across a damaged
section" below. Don't end a cell or a process at the square's edge.

## Carry a cell across a damaged section

1. Place the cell's location on the last good section (as on any section). It is now the location you placed last.
2. Press **=** (or **-**) until you reach the next good section.
3. Put the mouse on the cell and press **Enter** (or **F3**). A circle follows the mouse; click to place it.
   Viking links it to the location you placed last, on any section.
4. To go back to that location, press **Backspace**.
5. Say in the cell's notes which sections you skipped and why
   ([Label, tag and add notes](label-tag-and-note-a-structure.md)).

The arrows of the adjacent section show only the nearest section that exists, so across a damaged section you won't
see the last good location's arrow; **Enter** does not need it. A link may join any two sections of the same
structure.

## Judge a jump of several sections

Use this when you review a cell ([Review a finished cell](review-a-finished-cell.md), check 4) or meet a long link
while tracing.

1. Note the section numbers at the two ends of the link, for example 204 and 207 (cell 180 in RC1).
2. List the sections between them: here 205 and 206.
3. Drop the missing ones (red in the number column; not in the **Sections** tab). In RC1, 206 is missing, so only 205
   was skipped.
4. Go to each skipped section that exists and look where the cell should be:

   | You see | The jump is | Do this |
   | --- | --- | --- |
   | Damage over the cell (fold, tear, black) | Justified. | Leave it; make sure the notes say why. |
   | The cell, clearly | A gap in the tracing. | Fill it: [Review a finished cell](review-a-finished-cell.md), "Pieces and jumps between sections". |
   | The cell, and it branches or meets another cell there | A gap that hides a branch or a contact. | Fill it, then trace the branch or mark the contact. |
   | Another cell where yours should be, on every skipped section | Possibly a wrong link (a merge of two cells). | Check the cell on both sides; split it if needed ([Trace a cell](trace-a-cell-and-its-connections.md), "Fix mistakes"). |

To list the long jumps of a cell without stepping through them, run this script. It reads the volume's section list
and the cell's links, and prints each link that skips two or more sections the volume has. Links that skip one
section are common, because circle tracing often placed locations on alternating sections
([Annotation conventions](../explanation/annotation-conventions.md)). It changes nothing and needs no account.

% check: run
```console
python -m pip install requests
```

% check: run
```python
import re
import requests

volume_xml = "https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML"
odata = "https://websvc.codepharm.net/RC1/OData"
cell = 180

present = {int(n) for n in re.findall(r'<Section Number="(\d+)"', requests.get(volume_xml, timeout=120).text)}

def get(path):
    return requests.get(f"{odata}/{path}", timeout=120).json()["value"]

z = {loc["ID"]: int(loc["Z"]) for loc in get(f"Structures({cell})/Locations?$select=ID,Z")}
for link in get(f"Structures({cell})/LocationLinks"):
    a, b = link["A"], link["B"]
    if a not in z or b not in z:
        continue
    low, high = sorted((z[a], z[b]))
    between = range(low + 1, high)
    skipped = [s for s in between if s in present]
    missing = [s for s in between if s not in present]
    if len(skipped) >= 2:
        print(f"{a} (section {z[a]}) - {b} (section {z[b]}): skips {skipped}, missing {missing}")
```

Each line is one link to look at, with the existing sections it skips and the missing ones it crosses. For another
volume, change `volume_xml` to the address under **Selected URL:** when you open it, and `RC1` in `odata`.

## Troubleshooting

| Symptom | Cause | What to do |
| --- | --- | --- |
| **=** jumps more than one section number | The numbers in between are missing. | Nothing; they are red in the number column. |
| **Shift** with **=** lands fewer than ten sections on | It moves ten section numbers, and some are missing. | Nothing. |
| **Enter** places nothing | You have placed no location in this session, or you are on the section of the one you placed last. | Place the cell's location on the last good section first, then step on. |
| **Enter** links to the wrong location | It links to the location you *placed* last; moving or reshaping one does not count. | Delete the wrong link (right or middle double-click a location it joins, **Links**, the partner's row, **Delete Link**). If the cell's location on the last good section was placed earlier, there is no direct way to link across; tell your lab lead. |
| No numbers are red although **=** skips numbers | The volume has no registration (a plain image stack), so Viking does not colour missing numbers. | Use the **Sections** tab. |
| The cell's last location shows no arrow on the next good section | A damaged section that exists lies between them; arrows show only the adjacent section. | Use **Enter** (step 3 above). |

## How these images were made

[`media/scripts/damaged_section_figures.py`](https://github.com/jamesra/connectomes-docs/blob/main/media/scripts/damaged_section_figures.py)
reads circles near each view from RC1's public OData service, fits each section's map from volume to section
coordinates from them, and samples the section's tiles from RC1's public tile server in Viking's default contrast. It
only reads annotations.

Tissue images on this page: RC1 ([Anderson et al. 2011](https://pmc.ncbi.nlm.nih.gov/articles/PMC3036568/)).
