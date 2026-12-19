---
page-kind: how-to
sources:
  - "James Anderson, 2026-12-07 (annotation pages explain general concepts; a project's cells and types appear only as examples)"
  - "nornir:.cursor/skills/rescue-damaged-section/SKILL.md (folded sections; large dark folds; a constant-width fold can match a wrong tile pair)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs (OnContinueLastTrace: Enter links to the location placed last, on any section; OnToggleLocationTag)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/View/LocationLinkView.cs (IsValidLocationLinkTarget: a location link joins two sections of the same structure)"
  - "Viking-Net4.8:Clients/Viking/NGVV/UI/Controls/SectionViewerControl.Designer.cs (Section menu: Colorize Tiles)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml (Toggle Questionable Tag, Shift+Q; Toggle Untraceable Tag, Shift+U)"
  - "connectomes-docs:media/scripts/damaged_section_figures.py (the fold on RC1 section 253, between 252 and 254)"
  - "connectomes-docs:media/scripts/synapse_or_artifact_figures.py (the narrow fold on RC1 section 205, between 204 and 207)"
  - "connectomes-docs:source/how-to/trace-a-cell-across-a-torn-section.md (the script that lists locations sitting aside from their neighbours; linked, not repeated)"
  - "connectomes-docs:source/how-to/recognise-damaged-and-missing-sections-while-tracing.md, tell-a-conventional-synapse-from-an-oblique-membrane-cut-or-a-fold.md, use-unknown-structure-the-questionable-tag-or-a-note.md, choose-off-edge-or-untraceable.md, draw-outlines-pen-and-segmentation.md, report-a-bad-section.md (linked, not repeated)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (locations on section 253 linked once to 252 and once to 254, with VolumeX, VolumeY; their distance from a straight line along the fold's edge; 2026-12-07)"
---

# Trace a cell across a fold

How to recognise a fold in Viking, tell which tissue belongs to which side of it, follow a process past it, and decide
when to tag a location **Questionable**.

Why it matters: inside a fold the section lies doubled over itself, so two or more layers of tissue show at once. An
outline drawn there can take in a profile from the wrong layer, and a link drawn straight across it joins two
places that were never neighbours in the tissue. Either error gives the cell a wrong branch or a wrong partner, and
every skeleton, contact and synapse count built from it inherits the error.

What a fold looks like next to a tear and missing tiles, and how to carry a cell over a section you skip, are in
[Recognise damaged and missing sections while tracing](recognise-damaged-and-missing-sections-while-tracing.md).
How to tell a narrow fold from a synapse is in
[Tell a conventional synapse from an oblique membrane cut or a fold](tell-a-conventional-synapse-from-an-oblique-membrane-cut-or-a-fold.md).
This page is about the layers inside the fold and the tissue on either side of it.

## What a fold does to the section

A section can fold while it is cut or picked up. Where it folds, the section turns over on itself along a crease and
lies flat again in two or more layers. The beam passes through all of them, so the fold shows as a band darker than
any membrane, with straight edges. A thin dark line may run on from it across the tissue: a crease too.

- **Each edge of the band is a crease.** At each edge the section turns under or over. The layer that starts at an
  edge is the tissue of that side, carried on under the band. When the band has three layers, the middle one is turned
  over: its profiles are mirror images and belong to neither side's surface.
- **You can't tell the layers apart on one section.** Profiles in the band lie on top of each other. Even where you
  can make out membranes, you can't tell from this section which layer, and so which side, a profile is in.
- **The band hides a strip of tissue at least as wide as itself.** The two edges of the band were not neighbours in
  the tissue. A process that meets one edge does not come out at the other just because the two line up.
- **The tissue beside the band sits aside, on this section only.** The registration bends each section smoothly onto
  its neighbours; it does not follow the step at a fold. So near the fold, processes sit a little aside from where they
  are on the sections above and below, all by about the same amount, at right angles to the fold. The shift fades
  within some micrometres (the RC1 example below).

The tissue outside the band is in place and whole. Only the band itself, and the shift beside it, need care.

<!-- media wanted: one RC1 view of section 253 between 252 and 254, wider than the existing fold figure (about
25 µm across), with the band's two edges marked "crease" and an arrow on a few traced locations beside the fold
showing their shift against the neighbours; data from the script below. -->

## Follow a process past the fold

Work with outlines ([Draw outlines](draw-outlines-pen-and-segmentation.md)). Before you place anything on the folded
section, step to it and back (**-**, **=**) a few times and find the band and both of its edges.

1. On the last section before the fold, place the cell's outline as usual.
2. On the section above or below, look at your process and its neighbours on both sides of where the band lies on the
   folded section. Remember a group you can recognise: a large dendrite, a cluster of small profiles, a soma edge.
3. Step onto the folded section. Find your process by that group, not by position: the group is there, on the same
   side of the band, shifted together.
4. Decide where your process is:

   | Where the process is on the folded section | What to do |
   | --- | --- |
   | Clear of the band, shifted with its neighbours | Outline it where it is now. The link will jump sideways by about the shift; that is right. |
   | Under the band, or cut by its edge | Place nothing on this section. Step on to the next good section and press **Enter** to link across ([Recognise damaged and missing sections while tracing](recognise-damaged-and-missing-sections-while-tracing.md), "Carry a cell across a damaged section"). |
   | A profile at each edge of the band that might be one process | Place nothing on this section, as above. Decide whether they are one process on the sections above and below, where there is no band. |

5. Never outline inside the band, even where you can see membranes there. The profile may be in another layer, or in
   the turned-over strip, so the outline would put the cell where it is not.
6. Never link a location at one edge of the band to one at the other edge on the same folded section.
7. Say in the cell's notes which section is folded and which sections you linked across
   ([Label, tag and add notes](label-tag-and-note-a-structure.md)).

A synapse or gap junction under the band is not on this section: mark it on the sections where it shows
([Trace a synapse that spans several sections](trace-a-synapse-that-spans-several-sections.md)).

## When to tag Questionable

Tag the location you doubt **Questionable** (**Shift+Q**) and write a note
([Unknown, Questionable or a note](use-unknown-structure-the-questionable-tag-or-a-note.md)) when:

- several processes of the same size meet the band on the far side and you can't tell which one is yours;
- the process you linked to past the fold doesn't match yours in size or contents, but nothing else fits;
- the same fold, or folds on neighbouring sections, cover your process for several sections in a row, so you can't
  see where it goes or whether it branches.

The note says which sections are folded, what you compared, and the candidates (paste their positions, **Ctrl+C**). If
you can't pick up the process on any section past the fold, tag its last location **Untraceable** (**Shift+U**)
instead ([Choose Off Edge or Untraceable](choose-off-edge-or-untraceable.md)).

Don't tag a link Questionable only because it jumps sideways beside a fold: that jump is the fold.

## Find the locations beside a fold

The read-only script in [Trace a cell across a torn section](trace-a-cell-across-a-torn-section.md), "Find the
locations a tear pushed aside", works on a folded section too. Set `section` to the folded section. It lists the
locations that sit aside from their linked neighbours above and below, where those neighbours agree with each other.
Beside a fold they lie in a strip along it, neighbouring ones shifted the same way.

### Example: RC1 section 253

RC1 section 253 has a fold several micrometres wide that crosses the section; the first picture in
[Recognise damaged and missing sections while tracing](recognise-damaged-and-missing-sections-while-tracing.md),
"See a damaged section", shows it. Checked 2026-12-07, with the script's defaults:

- 24 locations on the section sit 0.5 µm or more aside. 21 of them lie within about 6 µm of the fold's edge, each
  0.4 to 0.8 µm aside, mostly at right angles to the fold.
- Counting every location linked once to 252 and once to 254, the typical shift is about 0.3 µm within 4 µm of
  the fold's edge, about 0.1 µm at 8 to 12 µm, and nothing measurable beyond about 16 µm.

Press **F12** and enter `946959` to see one of them: a location 0.8 µm aside, right at the edge of the fold.

% check: odata Locations(946959)?$select=ID,ParentID
```json
{"ID": 946959, "ParentID": 61886}
```

```{note}
Older cells drawn with circles may show Hopscotch: circles that step back and forth between two neighbouring
sections along a process that runs in the section plane
([Annotation conventions](../explanation/annotation-conventions.md)). Near a fold such a run can look like a
sideways jump. Redraw it with outlines rather than reading the jump as the fold.
```

## Troubleshooting

| What you see | Cause | What to do |
| --- | --- | --- |
| A dark band with straight edges crosses many processes on one section only | A fold | Trace as above. |
| Faint membranes inside the band, crossing each other | Two or more layers of the fold, seen at once | Place nothing in the band; trace across it. |
| A block of tissue sits far from where its neighbours are, with a straight edge along tile borders | A mosaic error, not the fold itself (**Section → Colorize Tiles** shows tile borders) | Report it with a position ([Report a bad section or registration](report-a-bad-section.md)); trace across the section meanwhile. |
| The whole field beside the fold is shifted by several micrometres, not a fraction of one | The registration did not follow the section there | Report it with a position ([Report a bad section or registration](report-a-bad-section.md)). |
| **Enter** places nothing after you step over the folded section | You went to a location by a jump, or placed nothing yet | Place the location on the last good section first, then step on. |
| The script prints `0 locations` on a folded section | The fold is narrow, or nobody traced near it | Lower `shift_um`; look in Viking. |
