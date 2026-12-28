---
page-kind: how-to
sources:
  - Viking-Net4.8:Clients/WebAnnotationModel/Extensions.cs (ToggleAttribute: one tag per name, a key removes any tag of that name)
  - Viking-Net4.8:Clients/WebAnnotationModel/Objects/StructureObj.cs (ToggleAttribute)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs (OnContinueLastTrace links to LastEditedAnnotationID; GoToLocation clears it)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/Global.cs (LastEditedAnnotationID, per Viking session)
  - Viking-Net4.8:Servers/AnnotationService/AnnotationService/AnnotateService.cs (last save wins; Merge needs Review)
  - "connectomes-docs:source/how-to/work-alongside-other-annotators.md (refresh intervals, what two saves do, Review rights; linked)"
  - "connectomes-docs:source/how-to/trace-across-a-branch-point-and-a-tangential-process.md (starting a branch from the branch point's arrow; linked)"
  - "connectomes-docs:source/how-to/review-a-finished-cell.md (pieces check; linked)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Structures(180|476|5600|6115)/Locations X, Y, Z, Radius and /LocationLinks: overlapping same-section locations, 2 pairs on 476, none on the others; 2026-12-07)"
  - viking-net48:Clients/Viking/WebAnnotation/UI/AnnotationMenu.cs at 1a5191e21
  - "viking-net48:Clients/Viking/WebAnnotation/ViewModel/LocationLinksMenu.cs at 6f2b4887a"
---

# Split one cell's tracing between two annotators by branch

How two annotators trace one large cell at the same time, each on their own branches, without tracing a branch
twice, and how to check the cell is one clean piece when both are done.

Why it matters: a cell is one structure number. Everything both of you place goes into it, and the server keeps
whatever is saved last. Two people on one branch give it a second, overlapping trace: the skeleton gets a false
fork, path lengths and branch counts go up, and synapses can be counted twice. A branch traced under a new number
instead counts as a separate cell until someone merges it.

What happens when two people edit one cell, and how quickly you see each other's locations, is in
[Work alongside other annotators](work-alongside-other-annotators.md). This page is the procedure for dividing the
work.

## 1. Agree the split in the cell's notes

One annotator (the cell's owner) writes the plan; the other reads it before starting.

1. The owner closes and reopens the volume, so the notes are the server's latest copy, then adds one dated block at
   the end of the cell's **Notes**:

   ```text
   2026-12-07 split by branch:
   Branch point: location 6050 (section 266).
   <owner>: the soma, and the branch through location 6049.
   <second annotator>: the branch through location 784047 (section 267)
     and everything beyond it.
   Each of us marks the ends of our own branches.
   Notes: reopen the volume, add a dated line, save at once.
   ```

   Name each branch by a location number on it, just past the branch point (right double-click a location: the menu
   shows **Copy Location ID: {ID}**). Positions alone are ambiguous where branches lie close together.
2. The owner sets `In Progress` (**F4**; on RC1 no key works, see [RC1's keys](https://github.com/jamesra/Viking/blob/dev/guides/explanation/how-a-volumes-usersettings-xml-is-served-and-updated.md#rc1s-keys-that-differ-from-the-repo-file)). A cell carries
   only **one** `In Progress` tag: a second press by the other annotator removes the owner's tag instead of adding
   another. The second annotator's claim is the notes block.
3. The second annotator reads the server's copy of the notes (close and reopen the volume, or the script in
   [Hand a half-traced cell to another annotator](hand-a-half-traced-cell-to-another-annotator.md)) and confirms by
   adding a dated line under the block.

Divide at branch points, not at section numbers. A split "you trace above section 300" leaves both of you on the
same process where it crosses section 300.

## 2. Trace your own branches

1. Go to the location that names your branch (**Annotation → Go to Location ID**, **F12**).
2. Start on the next section with a **drag from that location's arrow circle** to the process. **Enter** after a
   jump has nothing to link from; and once you have placed a location, **Enter** links to the location *you* placed
   last, never to the other annotator's
   ([Trace across a branch point](trace-across-a-branch-point-and-a-tangential-process.md)).
3. Continue with **Enter**. Stay inside your branches. A new fork on your branch is yours.
4. When your branch meets the other annotator's area (a fork back into theirs, a process you can't place), stop,
   leave the end unmarked, and write it in the notes with its location number. Don't extend their branch.
5. Mark the ends of your own branches as you reach them ([Mark the ends of a cell](mark-the-ends-of-a-cell.md)).
6. Synapse and gap junction halves go on the branch where they lie, placed by whoever traces that branch.

Notes during the work: two saves of the notes replace each other. Before you add a line, close and reopen the
volume (or check the server's copy), add the line, and save at once. Keep one line per event, dated.

Viking shows the other annotator's new locations only on the section you view and the sections next to it, about
every 30 seconds ([Work alongside other annotators](work-alongside-other-annotators.md)). Their branch may be
further along than your screen shows.

## 3. Check the cell when both are done

Do these together, after both of you have written "done" in the notes.

1. **Open ends.** Right double-click any location, **Unmarked process terminals**
   ({ref}`find-unfinished-branches`). Each open end is either marked now, or named in the notes as left on purpose.
2. **One piece.** Run the review script and read `pieces`: it must be 1
   ([Review a finished cell](review-a-finished-cell.md), check 3). A second piece is a branch one of you started
   without linking it to the cell: link it from its nearest location to the cell on the neighbouring section.
3. **No branch traced twice.** Run the script below. Each pair it lists is two locations of the cell on the same
   section, one centred inside the other: usually the same process traced by both of you.
4. **No branch under its own number.** If one of you traced a branch as a new structure (a new cell number on
   the same process), it has to be merged into the cell; merging needs Review rights
   ([Split or merge a cell](split-or-merge-a-cell.md), "Merge two structures that are one cell").
5. **Each child once.** Run the duplicate-halves check for the cell
   ([Find and clean up duplicate synapse halves](find-and-clean-up-duplicate-synapse-halves.md)).
6. The owner removes `In Progress` and sets `Check` or `Needs Work`
   ([Pick a cell to trace and hand it on](pick-a-cell-and-hand-it-on.md), "Hand it on").

### A read-only check for branches traced twice

It reads the cell from the volume's public {term}`OData` service, needs no account and no Viking, and changes
nothing.

1. Install the one package it needs:

   % check: run
   ```console
   python -m pip install requests
   ```

2. Start `python` and paste the script. Set `cell` to the cell number; for another volume, change `RC1` in `odata`.

   % check: run
   ```python
   import math
   import requests
   from collections import defaultdict

   odata = "https://websvc.codepharm.net/RC1/OData"
   cell = 476

   def get(path):
       return requests.get(f"{odata}/{path}", timeout=120).json()

   locations = get(f"Structures({cell})/Locations?$select=ID,X,Y,Z,Radius,Username")["value"]
   by_section = defaultdict(list)
   for l in locations:
       by_section[l["Z"]].append(l)

   # Two locations of one cell on one section, one centre inside the other's circle
   pairs = []
   for z, here in by_section.items():
       for i, a in enumerate(here):
           for b in here[i + 1:]:
               if math.dist((a["X"], a["Y"]), (b["X"], b["Y"])) < max(a["Radius"], b["Radius"]):
                   pairs.append((z, a, b))

   print(f"cell {cell}: {len(locations)} locations, {len(pairs)} overlapping pairs on one section")
   for z, a, b in sorted(pairs, key=lambda p: p[0])[:30]:
       print(f"  section {z:g}: locations {a['ID']} and {b['ID']}, last editors "
             f"{a['Username'].strip() or '(none)'} / {b['Username'].strip() or '(none)'}")
   ```

For each pair, go to one of the locations (**F12**) and look. If both trace the same process, keep the trace that
continues furthest, and delete the other one's locations back to the branch point. Synapse halves are child
structures of the cell, not of its locations, so they stay; step 5 finds a synapse that both of you placed. If the two are different processes that touch, leave them. The check compares centres and sizes only, so it can
miss a duplicate drawn small and off-centre; stepping through the branch points with **=** and **-** finds those.

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| **F4** removed the owner's `In Progress` tag | A cell has one `In Progress` tag; the key toggles it, whoever set it. | Press **F4** again only if the owner agrees; the second annotator's claim lives in the notes. |
| The plan in the notes disappeared | Someone saved the notes from an older copy. | Reopen the volume, paste the plan back, and agree that each person reopens before editing the notes. |
| A new location links to a location on the other annotator's branch | You dragged from their location's arrow. | Delete the link (right double-click your new location, **Links**, the other annotator's row, **Delete Link**) and the location; start again from your branch. |
| `pieces` is 2 or more after both finished | A branch was started without a link to the cell. | Link it to the cell on the neighbouring section ([Review a finished cell](review-a-finished-cell.md), check 3). |
| The same process has two numbers | One branch was traced as a new structure. | Ask a reviewer to merge it ([Split or merge a cell](split-or-merge-a-cell.md)). |
| The script stops with `KeyError: 'value'` | The OData service answered with an error (a wrong volume name or cell number). | Open the `odata` URL with `/Structures(<cell>)` in a browser and read the error. |
