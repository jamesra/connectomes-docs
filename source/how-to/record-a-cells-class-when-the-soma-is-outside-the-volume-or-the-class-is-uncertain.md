---
page-kind: how-to
sources:
  - "Viking:Servers/AnnotationDatabase/dbo/Tables/Structure.sql (Label: free text, no list behind it; Notes; Tags; Confidence; no label history)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/StructureGeneralPage.cs (Label: and Tags: on the General tab)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml (F2 Toggle Soma Tag: structure tag Soma, value 1.0; Shift+Q Toggle Questionable Tag: a location tag)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs (OnToggleStructureTag: F2 sets the tag on the cell, not the location; OnToggleLocationTag)"
  - "connectomes-docs:media/scripts/compare_cell_class.py (doubtful: the one rule, a label holding '?' is never a class; class_cells: Label eq, then exact text after trailing spaces are stripped; used by the class scripts that take --label)"
  - "connectomes-docs:media/scripts/class_completeness.py (spellings: a label that differs only by '?' is listed as 'doubtful (?)')"
  - "connectomes-docs:media/scripts/connectivity_matrix.py (cell_classes: a doubtful label is '(no label)'; used by motifs, convergence, gap_junction_network, class_pair_tests, partner_outliers, ribbon_partners, reciprocal_linking_scatter and others)"
  - "connectomes-docs:media/scripts/dyad_composition.py (group: no label or a doubtful one is unlabelled; also used by partner_fragments.py)"
  - "connectomes-docs:media/scripts/edge_effects.py and match_cell.py (a doubtful partner label is unlabelled)"
  - "connectomes-docs:media/scripts/intro_analysis_animation.py (partner_group: a doubtful label joins no group; used by cell_network_json.py)"
  - "connectomes-docs:media/scripts/soma_circle_agreement.py (cell_group: a doubtful label is unlabelled, neither neuron nor glia; used by soma_volume.py)"
  - "connectomes-docs:media/scripts/partner_classes.py and analyze_cell_network.py (partner labels listed as written)"
  - "connectomes-docs:media/scripts/label_evidence.py (Uncertain: doubtful)"
  - "connectomes-docs:source/how-to/confirm-a-soma-nucleus-size-and-the-sections-it-spans.md, tell-a-displaced-amacrine-cell-from-a-ganglion-cell-in-the-gcl.md, estimate-how-much-of-a-cell-lies-outside-the-volume-before-measuring-it.md, match-an-unlabelled-cell-to-a-class.md, explanation/which-labels-to-trust.md (linked, not repeated)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Structures of type 1 with endswith(Label,'?'), grouped by Label, with Notes and Tags; Structures(7446) Label CBb, tag CBb3/4; Structures(167348) Label CBa? and Notes; Label eq 'GC' returns no label with '?'; checked 2026-12-07)"
---

(record-uncertain-class)=
# Record a cell's class when the soma is outside the volume or the class is uncertain

How to write a cell's {term}`label` so that it says only what you know, mark the part you are unsure of, leave the
evidence in the notes, and what the analyses on this site do with such a label.

Why it matters: the label is the class every analysis groups cells by
([Label, tag and add notes](label-tag-and-note-a-structure.md)). A guess written as a firm class is counted as a
fact in every class statistic and partner table; a cell left blank loses what you saw. A marked doubt with its
evidence can be checked and settled later by anyone.

This page covers the label and the notes. Other pages cover the decisions before it:

- Whether the soma really is outside the volume, the **Off Edge** marks, and the **Soma** tag:
  [Confirm a soma](confirm-a-soma-nucleus-size-and-the-sections-it-spans.md#soma-outside-the-volume).
- How much of a cut cell is missing:
  [Estimate how much of a cell lies outside the volume](estimate-how-much-of-a-cell-lies-outside-the-volume-before-measuring-it.md).
- One common undecided case:
  [Tell a displaced amacrine cell from a ganglion cell in the GCL](tell-a-displaced-amacrine-cell-from-a-ganglion-cell-in-the-gcl.md).

## 1. Find your volume's conventions

The label is free text; Viking checks neither the class names nor the way doubt is written. Before you write one,
find out from the volume's lead or its papers:

- **The class names** in use, spelled exactly. The labels already used on the volume, with counts, are under
  "Find cells" in [Query annotations with OData](query-annotations-with-odata.md).
- **The broad names** for a family whose type is not known.
- **How doubt is written.** In the RC1 example a `?` at the end of the label, with no space: `GC?`, `GAC Aii?`,
  `CBa?`. The labels with a `?` on RC1:
  [`Structures?$filter=TypeID eq 1 and endswith(Label,'?')`](https://websvc.codepharm.net/RC1/OData/Structures?$filter=TypeID%20eq%201%20and%20endswith(Label,%27%3F%27)&$select=ID,Label,Notes).

The rest of this page uses RC1's form as the example. Use your volume's.

## 2. Choose what the label says

| What you know | Label (RC1 form as the example) |
| --- | --- |
| Nothing about the class yet | Leave it empty |
| The family, not the type (soma outside, only part of the field traced) | The broad name: `AC`, `GC`, `CB` |
| One type, but a feature that defines it is missing or unclear | The type with the doubt mark: `GC?` |
| Two or three types, and you can't choose | The broad name; the candidates in the notes. RC1 cell 7446 is labelled `CBb` and carries the tag `CBb3/4` |
| The type, with its defining features seen | The type, no mark |

Two rules hold on any volume:

1. **Never write a guess as a firm class.** If the feature that defines the class is outside the volume or not yet
   traced, the label carries the doubt mark or stays broad.
2. **Write the class exactly as the volume spells it, then the mark.** Analyses match the text exactly (step 4), so
   `Gc?` or `GC ?` is a different label from `GC?`.

A soma outside the volume is not itself a reason for doubt. Many classes are told by their processes alone: where a
bipolar cell's axon stratifies, or which cells it contacts
([Match an unlabelled cell to a class](match-an-unlabelled-cell-to-a-class.md)). Mark doubt only when the
deciding feature is missing.

## 3. Write the evidence in the notes

Open the cell's **Properties**, **Notes** tab ([Label, tag and add notes](label-tag-and-note-a-structure.md)) and
write one paragraph in this order:

1. **What points to the class**, each cue with a location number or a position: "ribbon output onto an AII amacrine
   cell at location `<number>`", "stratifies in the outer third of the IPL", "no output synapse in 40 sections of
   dendrite". To paste a position, put the mouse on the spot and press **Ctrl+C**.
2. **What is missing, and why**: "soma outside the volume, leaves the west edge at location `<number>`, section `<number>`", or
   "axon leaves through section 371 before the NFL".
3. **The candidates and what would decide between them**: "CBa1 or CBa2: partners in the IPL would decide".
4. **The date**, so the next reader knows how old the judgement is.

RC1 cell 167348, labelled `CBa?`, has a note in this spirit: a ribbon output onto an AII amacrine cell at a pasted
position, a reciprocal synapse back from it, and "presumptive CBa, but source unknown". Many RC1 cells with a `?`
label have no note at all
([`...endswith(Label,'?') and (Notes eq null or Notes eq '')`](https://websvc.codepharm.net/RC1/OData/Structures?$filter=TypeID%20eq%201%20and%20endswith(Label,%27%3F%27)%20and%20(Notes%20eq%20null%20or%20Notes%20eq%20%27%27)&$select=ID,Label)):
nobody can tell what the doubt was about.

Tags and other fields:

- **Questionable** (**Shift+Q**) is a tag on one location, not on the cell. Use it where one place carries the doubt,
  for example a link you are not sure joins this process to the cell
  ([Unknown, Questionable or a note](use-unknown-structure-the-questionable-tag-or-a-note.md)). The class doubt
  itself goes in the label and the notes.
- **Soma** (**F2** toggles it on the whole cell): leave it off when the soma is outside the volume, as in
  [Confirm a soma](confirm-a-soma-nucleus-size-and-the-sections-it-spans.md#soma-outside-the-volume).
- **Confidence** on the **Misc** tab: no analysis on this site reads it, and RC1 cells rarely have anything but the
  default ([Which labels to trust](../explanation/which-labels-to-trust.md)). Follow your lab's practice.

## 4. What the analyses do with a `?` label

Every script on this site follows one rule (`doubtful` in `compare_cell_class.py`): **a label with a `?` is never a
class.** Where an analysis groups cells by class or broad group, a doubtful cell counts as unlabelled. Where it lists
labels as written, the doubtful label appears under its own text, apart from the firm class. With `GC?` as the
example:

| Analysis | What happens to `GC?` |
| --- | --- |
| Every class script that takes `--label` (stratification, morphometrics, soma size, partner classes, ...; they share `class_cells` in `compare_cell_class.py`) | Not in class `GC`: the label must match exactly. `--label "GC?"` selects only the doubtful cells; their output files are named `rc1_GC-_...`, as a Windows file name can't hold `?`. The server's own `Label eq 'GC'` does not return them either. |
| [Connectivity matrix](../tutorials/build-a-connectivity-matrix.md), and the analyses built on its classes (class pair tests, partner outliers, motifs, convergence, gap-junction network, ribbon partners) | Unlabelled: in `(no label)`, never a row of its own. |
| [Dyad composition](which-partner-classes-share-a-ribbon-dyad-composition-per-bipolar-class.md), [unlabelled partners](check-whether-unlabelled-partners-are-fragments.md) | Unlabelled. |
| [ON and OFF reciprocal share](compare-on-and-off-bipolar-classes-on-the-reciprocal-share.md) | Unlabelled, so in neither the OFF (`CBa…`) nor the ON (`CBb…`) group. |
| [Edge effects](check-for-edge-effects-by-distance-from-the-volume-edge.md), [Match an unlabelled cell to a class](match-an-unlabelled-cell-to-a-class.md) | An unlabelled partner. |
| [Partner explorer](../tutorials/analyze-a-cell-network.md) and the intro movie | In **Other or no class**, not in a class group: `GAC Aii?` is not an AII amacrine cell. |
| [Soma circle agreement](measure-how-consistently-annotators-draw-soma-circles.md), [soma volume](measure-soma-volume-and-how-much-circles-inflate-it.md) | Unlabelled: neither neuron nor glia. RC1's `uG?` is not counted with the microglia `uG`. |
| [Check that a class is complete](check-that-a-class-is-complete-before-population-statistics.md) | Listed under **Spellings** as `doubtful (?)`, so you decide whether to include them. |
| [Partner classes](find-the-partner-classes-of-a-cell-class.md), the cell-network tutorial's class counts | Listed as written, `GC?`, a label of its own, never pooled with `GC`. |
| [Which labels to trust](../explanation/which-labels-to-trust.md) | `Uncertain` is true. |

That is the intent: a doubtful cell should not shift a class's numbers. A scientist who wants to include doubtful
cells can, because the mark is there to select on: run the analysis on `GC?` as well and report the two apart.

## 5. When the doubt is settled

1. Change the label to the firm class, or to another class.
2. Keep the old label in the notes, for example `Original label: GC?`, with the date and the cue that settled it.
   The database keeps no label history; only the notes remember
   ([Which labels to trust](../explanation/which-labels-to-trust.md)).
3. Remove any **Questionable** tag that the settled question was about.

To find your own open doubts, open the first query in step 1 and look for your cells, or filter it further by
number.

## Troubleshooting

| What you see | Cause | What to do |
| --- | --- | --- |
| A cell labelled `GC?` is missing from a `GC` analysis | The label must match exactly (step 4). | Intended. To include it, settle the label, or run the analysis on `GC?` as well and report the two apart. |
| Two spellings of one doubtful class (`GC?` and `GC ?`) | Free text; nothing checks it. | Change the odd one to the volume's form. |
| A cell has a `?` label and no note | The doubt was not explained. | If it is your cell, add the note (step 3). If not, ask its tracer, or write what you see in the notes and tell them. |
| A tag holds a class name (`CBb3/4`) | An annotator's candidate list kept as a tag. | Read it as a hypothesis, not a label. Write new candidates in the notes. |
| **F2** seems to do nothing | The mouse was not on a location of the cell, or the tag was set and is now removed. | Put the mouse on a location of the cell and press **F2** again; check the tags in **Properties**. |
