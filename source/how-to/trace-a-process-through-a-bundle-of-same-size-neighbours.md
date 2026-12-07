---
page-kind: how-to
sources:
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/View/AnnotationViewFactory.cs and View/LocationCircleView.cs (AdjacentLocationCircleView: a location on the section above or below is drawn as a circle with an up or down arrow, in its cell's colour at half opacity, scaled by AdjacentLocationRadiusScalar)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/Properties/Settings.Designer.cs (AdjacentLocationRadiusScalar default 0.5)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs (OnKeyUp: releasing Space reloads the annotations hidden while it was held; GoToLocation: F12 and Ctrl+G clear the last edited location; Backspace returns to it and keeps it; Del hides the annotation under the mouse for a while, Insert restores)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Location_ViewModelBase.cs (Delete on the right double-click menu removes the location's links and does not relink its neighbours)"
  - "Viking-Net4.8:Clients/Viking/NGVV/UI/Command/Command.cs (Plus and Minus step one section, Shift+Plus and Shift+Minus ten)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml (Toggle Untraceable Tag, Shift+U)"
  - "connectomes-docs:source/reference/viewer-and-annotation-preferences.md (Adjacent Section Radius)"
  - "connectomes-docs:source/how-to/trace-a-wide-field-process-across-many-sections-efficiently.md, trace-a-ganglion-cell-axon-to-the-edge-of-the-volume.md, judge-a-small-structure-zoom-contrast-and-adjacent-sections.md, trace-across-a-branch-point-and-a-tangential-process.md, choose-off-edge-or-untraceable.md, find-where-a-trace-left-its-cell.md, find-two-cells-traced-through-one-profile.md, split-or-merge-a-cell.md (linked, not repeated)"
---

# Trace a process through a bundle of same-size neighbours

How to keep a trace on the right process where it runs among many processes of the same size and look: by its
position among its neighbours, checked on the adjacent sections, and what to do when you lose it.

Why it matters: in a bundle, the next section offers several profiles that each look right. A trace that slips onto
a neighbour joins another cell's process to yours: from that link on, your cell takes the neighbour's branches and
synapses, and every connection counted from them is wrong. Shape doesn't tell the profiles apart here; position does.

Where you meet bundles, in the mammalian retina ([Webvision](https://www.webvision.pitt.edu/) has the anatomy):

- **In the {term}`IPL`:** processes of one class running side by side, for example bipolar cell axons on their way to
  their stratum, or amacrine cell processes running together within a stratum.
- **In the {term}`NFL`:** ganglion cell axons of similar width, in bundles separated by glial processes
  ([Trace a ganglion cell axon to the edge of the volume](trace-a-ganglion-cell-axon-to-the-edge-of-the-volume.md)).

The method is the same for both. Which way a bundle runs relative to the sections depends on how the volume was cut.

## 1. Read the bundle before you enter it

1. On the last section before the bundle, where your process is still clear, zoom out one or two steps (**PgDn**) so
   you see the whole bundle.
2. Note where your process sits: at the bundle's edge or inside, which row from the edge, and what lies on each side.
3. Pick **landmarks** next to it that differ from the bundle: a glial process, a larger or darker profile, a profile
   with a mitochondrion or vesicle cloud, a blood vessel, or a neighbour someone has already traced (its colour). A
   landmark that runs alongside for many sections is worth more than one that is gone after two.
4. Hold **Ctrl+Space** to see only the annotations: traced neighbours show the bundle's direction.

## 2. Step through one section at a time

1. Zoom to full resolution (**PgUp**) and step one section (**+** or **-**). Never **Shift+Plus** inside a bundle:
   **Enter** after it makes one link across all ten sections, past every place the trace could have changed process.
2. Find your last location's arrow circle: Viking draws the location from the adjacent section as a circle with an
   arrow, in the cell's colour, at half its size by default (**Adjacent Section Radius**,
   [Viewer and Annotation Preferences](../reference/viewer-and-annotation-preferences.md)).
3. Before you place the new location, check three things on this section:
   - the arrow circle lies inside the profile you are about to mark, not on its membrane or across two profiles;
   - the profile has the same neighbours on each side as on the last section;
   - the landmarks are where they were, relative to it.
4. Hold **Space** to hide the annotations and see the membranes under them. Let go to bring them back.
5. Place the location with **Enter** (or drag from the arrow circle). Size the circle to the membrane: a circle that
   reaches into a neighbour makes the overlap checks report two cells in one profile
   ([Find circles larger than their membrane](find-circles-larger-than-their-membrane.md)).

A whole bundle moves together from one section to the next, so all its profiles shift by about the same amount. If
your process seems to move further than its neighbours, you have likely changed process.

Where the bundle runs along the section rather than through it, each profile is a long strip: trace it as a tangential
process ([Trace a tangential process](trace-across-a-branch-point-and-a-tangential-process.md)), and keep the order of
the strips from the bundle's edge as your check.

## 3. Use the adjacent sections when one is unclear

A fold, a knife mark, a thin or a dark section can blur a bundle on one section and leave it clear on the next.

1. Step ahead two or three sections, one at a time, without placing anything, to where the bundle is clear again or
   a landmark shows.
2. Find your process there by its position and landmarks.
3. Step back one section at a time to the last section you traced, following the same profile all the way. If you
   arrive at your last location, it is the same process.
4. Trace it forwards again, one location on each section. Skip only a section that is damaged or missing
   ([Recognise damaged and missing sections while tracing](recognise-damaged-and-missing-sections-while-tracing.md)).

The general way to use neighbouring sections is in
[Judge a small structure](judge-a-small-structure-zoom-contrast-and-adjacent-sections.md).

## 4. When you lose it

You have lost it when two or more profiles fit and the adjacent sections don't decide between them.

1. **Stop at the last location you are sure of.** Don't place a location on a guess: one wrong link takes the rest of
   another cell with it.
2. **Try the other direction.** If the process can be reached from its far end (a branch of the same cell, a partner
   cell, the next part of the bundle), trace towards the bundle from there. Where the two traces meet on the same
   profile, link them.
3. **If neither works**, mark the last sure location **Untraceable** (mouse on it, **Shift+U**) and write in the
   cell's notes which location, on which section, and why, for example "location <number>: lost in an IPL bundle of
   six same-size processes on section <n>"
   ([Choose Off Edge or Untraceable](choose-off-edge-or-untraceable.md)).

## 5. Check and fix

1. Run [Find where a trace left its cell](find-where-a-trace-left-its-cell.md) (sideways jumps) and
   [Find two cells traced through one profile](find-two-cells-traced-through-one-profile.md) (your cell and a
   neighbour on the same profile). Bundles are where both mistakes are most common.
2. **A wrong location:** right double-click it, **Delete**. Delete removes its links and doesn't link its neighbours to
   each other; link the right locations by hand.
3. **A trace that went on in a neighbour for many sections:** split the cell at the first wrong link
   ([Split or merge a cell](split-or-merge-a-cell.md)).
4. **A large outline hides the profile you need:** point at it and press **Del**. It hides for a while and nothing
   is deleted; **Insert** over the spot brings it back sooner.

After a jump with **F12** or **Ctrl+G**, **Enter** places nothing until you place or drag a location: the jump
clears the location Viking continues from. **Backspace** returns to the location you edited last and keeps it, so
**Enter** carries on from there.

## Troubleshooting

| What you see | Cause | What to do |
| --- | --- | --- |
| The arrow circle sits across two profiles | The previous location was placed on the membrane, or the registration shifts slightly between the sections | Choose by neighbours and landmarks (step 2); if the whole view shifts, [check the registration](check-a-registration-with-the-mesh-views.md). |
| Your process moves further than its neighbours between two sections | The trace changed process on this or the previous section | Go back to the last section where the neighbours matched; check the next one with step 3. |
| A long link line crosses the bundle | **Enter** after **Shift+Plus**, or after tracing another branch | Delete the link and trace each section (step 5). |
| Your trace and another cell's mark the same profile | One of the two traces changed process | Find the section where they meet and follow both back to decide which is right ([Find two cells traced through one profile](find-two-cells-traced-through-one-profile.md)). |
| **Enter** places nothing | You jumped (**F12**, **Ctrl+G**), or the last location is on this section | Drag from the arrow circle, or press **Backspace**. |

<!-- media wanted: three adjacent sections of one IPL bundle at full resolution, from a volume listed in
reference/example-volumes.md, with one process outlined and its two landmark neighbours marked on each section;
caption names the order of the profiles from the bundle's edge. -->
