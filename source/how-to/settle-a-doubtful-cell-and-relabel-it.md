---
page-kind: how-to
sources:
  - "Viking:Servers/AnnotationDatabase/dbo/Tables/Structure.sql (Label: free text; Notes; Tags; no label history)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/StructureGeneralPage.cs (Label: and Tags: on the General tab)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml (Shift+Q Toggle Questionable Tag: a location tag; F2 Toggle Soma Tag: a structure tag; Ctrl+R Annotate Ribbon Post-Synaptic Density with Tags Bipolar;Ribbon;Glutamate)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs (OnToggleStructureTag, OnToggleLocationTag)"
  - "connectomes-docs:source/how-to/record-a-cells-class-when-the-soma-is-outside-the-volume-or-the-class-is-uncertain.md (how doubt is written, the evidence note, what analyses do with a doubtful label; linked, not repeated)"
  - "connectomes-docs:source/how-to/use-unknown-structure-the-questionable-tag-or-a-note.md (tagged locations: contains(Tags,...) fails, so read every tagged location)"
  - "connectomes-docs:source/how-to/query-annotations-with-odata.md (the server compares text without regard to case or trailing spaces)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Structures of type 1 with contains(Label,'?'), with Notes, Tags, LastModified; every cell's Label; Locations grouped by ParentID with count, min and max Z; Locations with Tags ne null; script run 2026-12-07)"
---

(settle-doubtful-cell)=
# Settle a doubtful cell and relabel it

How to list the cells on a volume whose label carries a doubt mark, decide each one from the tissue, change the
label, and keep the old label and the evidence in the notes.

A {term}`label` with a doubt mark (on RC1 a trailing `?`, as in `GC?`) keeps the cell out of its class in every
analysis on this site, and most partner analyses show it as unlabelled
([Record a cell's class when the class is uncertain](record-a-cells-class-when-the-soma-is-outside-the-volume-or-the-class-is-uncertain.md),
step 4). That is right while the doubt is real. A doubt that could be settled, and isn't, leaves a cell out of the
statistics for nothing; a doubt settled in someone's head but not in the label is still a doubt to every analysis.

This page is for whoever reviews a volume's labels: a lead, a reviewer, or an annotator going through their own
cells. How to write a doubtful label in the first place, and the evidence note it should carry, is on the
[record page](record-a-cells-class-when-the-soma-is-outside-the-volume-or-the-class-is-uncertain.md).

## 1. Know your volume's conventions

Viking checks neither class names nor how doubt is written. Find out from the volume's lead or its papers:

- the class names in use, spelled exactly;
- how doubt is written (a mark, a word, a broad name);
- who may change another annotator's label, and whether a change needs a second opinion.

RC1 writes doubt as a `?` after the class, with no space. The rest of this page uses that as the example; use your
volume's form.

## 2. List the doubtful cells

The script reads the volume's public {term}`OData` service. It needs no account and no Viking, and it changes
nothing. For each cell whose label contains the mark, it prints how much of the cell is traced, whether it has a
note, how many of its own locations carry the **Questionable** tag, whether it has the **Soma** tag, and how many
cells carry the firm label. Cells with the most tracing come first: they hold the most evidence.

1. Install the one package it needs:

   % check: run
   ```console
   python -m pip install requests
   ```

2. Start `python` and paste the script. Set `mark` to the way your volume writes doubt. For another volume, change
   `RC1` in `odata`.

   % check: run
   ```python
   import requests
   from collections import Counter
   from xml.etree import ElementTree

   odata = "https://websvc.codepharm.net/RC1/OData"
   mark = "?"  # how your volume writes doubt in a label

   def get(path, **params):
       rows, url = [], f"{odata}/{path}"
       while url:
           page = requests.get(url, params=params, timeout=300).json()
           rows += page["value"]
           url, params = page.get("@odata.nextLink"), None
       return rows

   def tag_names(xml):
       try:
           return {a.get("Name") for a in ElementTree.fromstring(xml).iter("Attrib")}
       except (ElementTree.ParseError, TypeError):  # no tags, or a broken tag field
           return set()

   # Cells whose label carries the mark, and how many cells carry each label as written
   doubtful = get("Structures", **{"$filter": f"TypeID eq 1 and contains(Label,'{mark}')",
                                   "$select": "ID,Label,Notes,Tags,LastModified"})
   labels = Counter((s["Label"] or "").strip()
                    for s in get("Structures", **{"$filter": "TypeID eq 1", "$select": "Label"}))

   # How much of each doubtful cell is traced, and its Questionable locations
   size, questionable = {}, Counter()
   ids = [s["ID"] for s in doubtful]
   for i in range(0, len(ids), 40):
       which = " or ".join(f"ParentID eq {c}" for c in ids[i:i + 40])
       for row in get("Locations", **{"$apply": f"filter({which})/groupby((ParentID),"
                                                "aggregate($count as N, Z with min as First, Z with max as Last))"}):
           size[row["ParentID"]] = row
   for row in get("Locations", **{"$filter": "Tags ne null", "$select": "ParentID,Tags"}):
       if row["ParentID"] in size and "Questionable" in tag_names(row["Tags"]):
           questionable[row["ParentID"]] += 1

   for cell in sorted(doubtful, key=lambda c: (-size.get(c["ID"], {}).get("N", 0), c["ID"])):
       label = cell["Label"].strip()
       firm = label.replace(mark, "").strip()
       s = size.get(cell["ID"])
       notes = (cell["Notes"] or "").strip()
       print(f"{cell['ID']}  {label!r}  "
             + (f"{s['N']} locations, sections {s['First']}-{s['Last']}" if s else "no locations")
             + (f"  note, {len(notes)} characters" if notes else "  no note")
             + (f"  {questionable[cell['ID']]} Questionable" if questionable[cell["ID"]] else "")
             + ("  Soma" if "Soma" in tag_names(cell["Tags"]) else "")
             + (f"  ({labels[firm]} cells labelled {firm!r})" if firm else "  (no class named)")
             + f"  last saved {cell['LastModified'][:10]}")
   print(f"cells with {mark!r} in the label: {len(doubtful)}")
   ```

It takes a few seconds on RC1. It reads no volume positions, so RC1's stale positions don't affect it
({ref}`RC1 volume positions <rc1-volume-positions-stale>`).

Example on RC1, checked 2026-12-07 (shortened):

```text
90217  'GC?'  1127 locations, sections 7-324  no note  Soma  (124 cells labelled 'GC')  last saved 2026-09-09
7145  'GAC Aii?'  457 locations, sections 25-225  no note  Soma  (74 cells labelled 'GAC Aii')  last saved 2026-09-04
101369  'GC?'  372 locations, sections 193-248  no note  (124 cells labelled 'GC')  last saved 2020-10-13
25440  'GC?'  353 locations, sections 224-314  note, 41 characters  (124 cells labelled 'GC')  last saved 2022-08-05
...
167348  'CBa?'  42 locations, sections 112-147  note, 144 characters  (242 cells labelled 'CBa')  last saved 2022-01-03
...
62835  'GC DS?'  11 locations, sections 207-215  no note  (1 cells labelled 'GC DS')  last saved 2020-10-13
...
62842  'GC DS?'  1 locations, sections 209-209  no note  (1 cells labelled 'GC DS')  last saved 2020-10-13
cells with '?' in the label: 43
```

### Read the output

- **locations, sections**: the cell's own shapes, not its synapses. A cell traced through many sections, with a
  soma, can usually be decided; a cell of a few locations is a {term}`fragment` and may be a piece of another cell.
- **no note**: nobody wrote down what the doubt was about. Start from the tissue (step 3).
- **Questionable**: locations of the cell itself tagged with **Shift+Q**. The doubt may be about one link, not the
  class ([Unknown, Questionable or a note](use-unknown-structure-the-questionable-tag-or-a-note.md)).
- **cells labelled**: how many cells carry the label without the mark, spelled exactly. `0` means the firm label is
  not in use as written: check the spelling against the volume's names before you remove the mark.
- **last saved**: the last change to the cell's record (label, tags, notes). An old date is a doubt nobody has
  returned to.

The script finds the mark anywhere in the label. If your volume writes doubt as a word, set `mark` to that word.

## 3. Decide each cell

Take one cell at a time. You decide from the tissue and the tracing, not from the list.

1. Read the cell's **Notes** and tags: right double-click one of its locations, **Properties**
   ([Label, tag and add notes](label-tag-and-note-a-structure.md)). The note should say what pointed to the class,
   what was missing, and which candidates were open.
2. Go to the cell with **F11** and its number ([Find a cell](find-a-cell.md)).
3. Look for the feature that decides the class. Which feature that is depends on the family and on your volume's
   criteria; these pages cover the common ones:
   - the soma, and whether it is in the volume:
     [Confirm a soma](confirm-a-soma-nucleus-size-and-the-sections-it-spans.md);
   - an axon:
     [Trace a ganglion cell axon to the edge of the volume](trace-a-ganglion-cell-axon-to-the-edge-of-the-volume.md),
     [Tell a displaced amacrine cell from a ganglion cell in the GCL](tell-a-displaced-amacrine-cell-from-a-ganglion-cell-in-the-gcl.md);
   - stratification, field size and partners:
     [Match an unlabelled cell to a class](match-an-unlabelled-cell-to-a-class.md);
   - the molecular signal: [View molecular channels](view-molecular-channels.md).
4. If the deciding feature lies in a part nobody has traced, the doubt can't be settled by reading. Trace it, or
   leave the cell for someone who will ([Pick a cell to trace and hand it on](pick-a-cell-and-hand-it-on.md)).
5. Choose the outcome:

   | What you found | What to do |
   | --- | --- |
   | The deciding feature is there and fits the class | Remove the mark (step 4) |
   | It fits another class | Write that class (step 4) |
   | Only the family is clear | Write the broad name your volume uses (step 4) |
   | The feature is outside the volume, or still untraced | Keep the mark; add to the notes what you checked and the date |
   | The cell is a short piece of another traced cell | Merge it into that cell ([Merge a fragment into its cell](merge-a-fragment-into-its-cell.md)); the kept cell's label stands |
   | The cell is two cells traced as one | Split it first ([Find cells merged from two cells](find-cells-merged-from-two-cells.md)), then decide each part |

A doubt you can't settle is still worth a line in the notes: the next reviewer then knows what was already
checked. In the RC1 example above, cells 62835 and 62842 carry the same doubtful label and lie on overlapping
sections; whether they are one cell is a question for the tissue, and the merge page shows how to check it.

## 4. Relabel and keep the old label

1. Right double-click a location of the cell, **Properties**, **General** tab. Type the new label in **Label:**,
   spelled exactly as the volume spells the class.
2. On the **Notes** tab, add a line to the end; don't replace what is there. Write the old label, the date, your
   name, and the cue that settled it, with a location number or a pasted position (**Ctrl+C** over the spot):

   ```text
   Original label: GC? (2026-12-07, <your name>): axon leaves the soma at location <number> and runs into
   the NFL; no output synapses on 40 sections of dendrite.
   ```

   The database keeps no label history; only the notes remember
   ([Which labels to trust](../explanation/which-labels-to-trust.md)). `Original label:` is the form RC1 notes
   already use; use your volume's form if it has one.
3. Click **OK**.
4. Remove each **Questionable** tag that the settled question was about: put the mouse on that location and press
   **Shift+Q**. Leave tags about other doubts.
5. Check the tags that describe the class. **F2** toggles the **Soma** tag on the whole cell; set it only if the
   soma is in the volume. If the family changed (for example from a bipolar class to another family), look at the
   partner halves across the cell's synapses: **Ctrl+R** places a postsynaptic half with the preset tags `Bipolar`,
   `Ribbon` and `Glutamate`. Check them against your volume's convention.
6. If someone else traced the cell, tell them, or leave the request in the notes if your volume asks for a second
   opinion ([Move or delete an annotation another annotator made](move-or-delete-an-annotation-another-annotator-made.md)).

Changing a label, the notes or a tag needs Annotate rights on the volume.

## 5. Check the change

Run the script again. A relabelled cell is gone from the list; a cell you kept doubtful shows a longer note.

Analyses that read labels pick up the new class at their next run. A figure or table made before the change used
the old label; say so if you compare them.

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| The script stops with `KeyError: 'value'` | The OData service answered with an error, for example a wrong volume name in `odata`. | Open the `odata` URL with `/Structures?$top=1` in a browser and read the error. |
| `cells with '?' in the label: 0` | Your volume writes doubt another way. | Set `mark` to your volume's form (step 1). |
| `(0 cells labelled ...)` for a class you know | The firm label is spelled differently, or carries extra spaces. | Copy the spelling from the label list in [Query annotations with OData](query-annotations-with-odata.md), "Find cells". |
| A relabelled cell is still listed | The change did not save, or Viking saved after the script read the volume. | Run the script again; if it stays, see [Find which of your edits did not save](find-which-of-your-edits-did-not-save.md). |
| **Shift+Q** seems to do nothing | The mouse was not on a location, or the tag was not set there. | Put the mouse on the tagged location and press **Shift+Q** again. |
| Notes from a merge appear in the cell (`*****BEGIN MERGE FROM ...`) | The cell was merged with another; the merged number's notes were appended. | Read that block too: it may hold the doubt or its answer ([Check a cell after someone else merged or split it](check-a-cell-after-someone-else-merged-or-split-it.md)). |
