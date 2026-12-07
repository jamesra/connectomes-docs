---
page-kind: how-to
sources:
  - "Viking:Servers/AnnotationDatabase/dbo/Stored Procedures/MergeStructures.sql (locations and child structures move to the kept structure; a structure link directly between the two is deleted; the merged structure's links are re-pointed; its notes are appended between BEGIN/END MERGE FROM only when not empty; the merged structure is deleted)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/MergeStructuresForm.cs (same type required; Cannot merge structure to itself; each box shows the structure's label; SharedLinkPartners: both linked to one partner, merge refused before it is sent; Merge error)"
  - "Viking-Net4.8:Clients/WebAnnotationModel/Store/StructureStore.cs (Merge: the merging client moves its cached locations and children and forgets the merged number)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationMenu.cs (Annotation > Merge Structures)"
  - "Viking-Net4.8:Servers/AnnotationService/AnnotationService/AnnotateService.cs (Merge demands Review)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Location_ViewModelBase.cs (Delete removes the location and its links; neighbours are not relinked)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/TemporarilyHiddenAnnotations.cs and UI/AnnotationOverlay.cs (Del hides the annotation under the mouse for a while, Insert brings it back; F12 and Ctrl+G clear the last edited location, Backspace keeps it)"
  - "Viking-Net4.8:Clients/Viking/NGVV/UI/Command/Command.cs (Plus and Minus step one section, Shift+Plus ten)"
  - "connectomes-docs:source/how-to/split-or-merge-a-cell.md, check-a-cell-after-someone-else-merged-or-split-it.md, link-the-pieces-a-merge-left-apart.md, find-fragments-that-carry-both-halves-of-one-synapse.md, find-two-cells-traced-through-one-profile.md, check-whether-unlabelled-partners-are-fragments.md (linked, not repeated)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Scale(); StructureTypes; Structures(114564), (108045), (62842), (62835) with Locations, LocationLinks, children and StructureLinks; Structures(5531) Label; script run 2026-12-07)"
---

(merge-fragment)=
# Merge a fragment into its cell

How to check that a {term}`fragment` is a piece of a traced cell, prepare it, merge it into the cell, and check the
cell afterwards.

A fragment is a short piece of a process traced as its own cell, often only far enough to hold one half of a
synapse ([Check whether unlabelled partners are fragments](check-whether-unlabelled-partners-are-fragments.md)).
Until it is merged, every partner analysis counts it as a cell of its own, and the real cell misses the fragment's
synapses and its stretch of {term}`skeleton`. A wrong merge is worse: it gives one cell another cell's synapses, and
it can't be undone with **Ctrl+Z**. So the checks come first.

How Viking's merge works, its window and its error messages are on
[Fix a cell traced into its neighbour, or join two pieces of one cell](split-or-merge-a-cell.md#merge-cells). This
page is the procedure around it for one fragment.

## What a merge does to the fragment

With the fragment as **Merge Structure ID:** and the cell as **Keep Structure ID:**:

| Part of the fragment | After the merge |
| --- | --- |
| Its number | Deleted, not reused. |
| Its {term}`location`s and {term}`location link`s | Move to the cell, unchanged. Nothing links them to the cell's own locations. |
| Its {term}`child structure`s (synapse and gap junction halves) | Move to the cell with their {term}`structure link`s. Their partners now link to the cell. |
| A structure link directly between fragment and cell | Deleted. |
| Its label and tags | Dropped. |
| Its notes | Added to the cell's notes between `*****BEGIN MERGE FROM {ID}*****` and `*****END MERGE FROM {ID}*****`; nothing is added when it has no notes. |

## 1. Find the fragment and its cell

Fragments turn up in many places: an unlabelled partner across a synapse, a cell of a few locations in the
[doubtful labels list](settle-a-doubtful-cell-and-relabel-it.md), a second number on a profile you trace
([Find two cells traced through one profile](find-two-cells-traced-through-one-profile.md)), or a
`Fragment` tag. Note two numbers: the fragment's, and the cell you think it belongs to.

The number to keep is the one other people use: the labelled cell, the one in a paper, the one with most of the
tracing. That is usually the cell, not the fragment.

## 2. Check before you merge

The script reads the volume's public {term}`OData` service. It needs no account and no Viking, and it changes
nothing. It prints the two records, where the fragment meets the cell, and every link that would change, and marks
each line that needs a look with `CHECK:`.

1. Install the one package it needs:

   % check: run
   ```console
   python -m pip install requests
   ```

2. Start `python` and paste the script. Set `fragment` and `cell`. For another volume, change `RC1` in `odata`.

   % check: run
   ```python
   import requests

   odata = "https://websvc.codepharm.net/RC1/OData"
   fragment = 114564  # the piece to merge
   cell = 108045      # the cell it belongs to: the number to keep
   near_um = 1.0      # the fragment should come this close to the cell, edge to edge

   def get(path, **params):
       r = requests.get(f"{odata}/{path}", params=params, timeout=300)
       return r.json() if r.status_code == 200 else None

   def get_all(path, **params):
       rows, url = [], f"{odata}/{path}"
       while url:
           page = requests.get(url, params=params, timeout=300).json()
           rows += page["value"]
           url, params = page.get("@odata.nextLink"), None
       return rows

   scale = get("Scale()")
   um = scale["X"]["Value"] / 1000            # µm per pixel
   section_um = scale["Z"]["Value"] / 1000    # µm per section
   types = {t["ID"]: t["Name"].strip() for t in get_all("StructureTypes", **{"$select": "ID,Name"})}

   def record(n):
       s = get(f"Structures({n})", **{"$select": "ID,TypeID,ParentID,Label,Notes,Tags"})
       if s is None:
           raise SystemExit(f"{n}: no such structure (deleted, or already merged)")
       return s

   def locations(n):
       return get_all("Locations", **{"$filter": f"ParentID eq {n}",
                                      "$select": "ID,X,Y,VolumeX,VolumeY,Z,Radius,Username"})

   f, c = record(fragment), record(cell)
   floc, cloc = locations(fragment), locations(cell)
   checks = 0

   def say(text, check=False):
       global checks
       checks += check
       print(("  CHECK: " if check else "  ") + text)

   def span(locs):
       return f"sections {min(l['Z'] for l in locs):g}-{max(l['Z'] for l in locs):g}" if locs else "no locations"

   print(f"fragment {fragment}: {types[f['TypeID']]}, label {(f['Label'] or '').strip()!r}, "
         f"{len(floc)} locations, {span(floc)}")
   print(f"cell     {cell}: {types[c['TypeID']]}, label {(c['Label'] or '').strip()!r}, "
         f"{len(cloc)} locations, {span(cloc)}")

   print("1. Records")
   if f["TypeID"] != c["TypeID"]:
       say("the two are of different types; Merge Structures refuses", True)
   if f["ParentID"] or c["ParentID"]:
       say("one of the two has a parent: this page is for cells", True)
   fl, cl = (f["Label"] or "").strip(), (c["Label"] or "").strip()
   if fl and cl and fl.lower() != cl.lower():
       say(f"labels differ ({fl!r}, {cl!r}): decide which the cell keeps; the merge keeps the cell's", True)
   if f["Tags"]:
       say("the fragment has tags; the merge drops them")
   if not (f["Notes"] or "").strip():
       say("the fragment has no notes, so the merge leaves no record in the cell's notes")
   editors = {l["Username"].strip() for l in floc} - {l["Username"].strip() for l in cloc}
   if editors:
       say(f"{len(editors)} user(s) saved locations of the fragment and none of the cell's: whose work is it?", True)

   print("2. Same process")
   by_z = {}
   for l in cloc:
       by_z.setdefault(l["Z"], []).append(l)

   def gap(a, b, volume):
       x, y = ("VolumeX", "VolumeY") if volume else ("X", "Y")
       return max(0.0, ((a[x] - b[x]) ** 2 + (a[y] - b[y]) ** 2) ** 0.5 - a["Radius"] - b["Radius"]) * um

   best = None
   for a in floc:
       for b in by_z.get(a["Z"], []):  # same section: mosaic positions
           if gap(a, b, False) == 0:
               say(f"section {a['Z']:g}: fragment location {a['ID']} overlaps cell location {b['ID']} "
                   "(traced twice?)", True)
       for dz in (-3, -2, -1, 1, 2, 3):  # other sections: volume positions
           for b in by_z.get(a["Z"] + dz, []):
               d = (gap(a, b, True) ** 2 + (dz * section_um) ** 2) ** 0.5
               if best is None or d < best[0]:
                   best = (d, a, b)
   if best is None or best[0] > near_um:
       say(f"no cell location within {near_um} µm and 3 sections of the fragment: a gap, or another process", True)
   if best is not None:
       d, a, b = best
       say(f"nearest pair: fragment location {a['ID']} (section {a['Z']:g}) and cell location {b['ID']} "
           f"(section {b['Z']:g}), {d:.2f} µm apart")

   print("3. Links")
   pairs = {}
   for k in get_all("StructureLinks", **{"$filter": f"SourceID in ({fragment},{cell}) or TargetID in ({fragment},{cell})"}):
       if {k["SourceID"], k["TargetID"]} == {fragment, cell}:
           say("a structure link joins the two directly; the merge deletes it")
           continue
       side = fragment if fragment in (k["SourceID"], k["TargetID"]) else cell
       other = k["TargetID"] if k["SourceID"] == side else k["SourceID"]
       pairs.setdefault(other, set()).add(side)
   for other, sides in pairs.items():
       if len(sides) == 2:
           say(f"both are linked to {other}; delete the fragment's link to it first", True)
   children = get_all("Structures", **{"$filter": f"ParentID eq {fragment}", "$select": "ID,TypeID",
                                        "$expand": "Locations($select=Z),SourceOfLinks($select=TargetID;"
                                                   "$expand=Target($select=ParentID)),TargetOfLinks($select=SourceID;"
                                                   "$expand=Source($select=ParentID))"})
   fz = {l["Z"] for l in floc}
   for ch in children:
       zs = sorted({l["Z"] for l in ch["Locations"]})
       partners = [(k["TargetID"], k["Target"]["ParentID"]) for k in ch["SourceOfLinks"]] + \
                  [(k["SourceID"], k["Source"]["ParentID"]) for k in ch["TargetOfLinks"]]
       where = f"sections {zs[0]:g}-{zs[-1]:g}" if zs else "no locations"
       say(f"child {types.get(ch['TypeID'], ch['TypeID'])} {ch['ID']}, {where}, linked to "
           + (", ".join(f"{p} on {q}" for p, q in partners) or "nothing"))
       for p, q in partners:
           if q == cell:
               say(f"  {ch['ID']} is linked to {p} on the cell: after the merge the cell contacts itself", True)
           elif q == fragment:
               say(f"  {ch['ID']} is linked to {p} on the fragment itself", True)
       if zs and not set(zs) & fz:
           say(f"  {ch['ID']} has no section in common with the fragment: is it on the right parent?", True)
   print(f"children that move with the fragment: {len(children)}; lines to check: {checks}")
   ```

Example on RC1, checked 2026-12-07, with the pair that
[Find two cells traced through one profile](find-two-cells-traced-through-one-profile.md) found:

```text
fragment 114564: Cell, label 'AC', 17 locations, sections 245-263
cell     108045: Cell, label 'AC', 74 locations, sections 213-248
1. Records
  the fragment has no notes, so the merge leaves no record in the cell's notes
  CHECK: 3 user(s) saved locations of the fragment and none of the cell's: whose work is it?
2. Same process
  CHECK: section 248: fragment location 1183240 overlaps cell location 1146144 (traced twice?)
  CHECK: section 247: fragment location 1183241 overlaps cell location 1146136 (traced twice?)
  CHECK: section 246: fragment location 1183242 overlaps cell location 1146149 (traced twice?)
  CHECK: section 245: fragment location 1183243 overlaps cell location 1146151 (traced twice?)
  nearest pair: fragment location 1183239 (section 249) and cell location 1146144 (section 248), 0.07 µm apart
3. Links
  child Conventional 114565, sections 254-257, linked to 114566 on 5531
  child Postsynapse 114580, sections 249-252, linked to 114579 on 5531
children that move with the fragment: 2; lines to check: 5
```

The type names and labels are RC1's; on another volume the script prints that volume's. The pair is shown as a
pattern to check, not as a decided merge.

### Read the output

**1. Records**

- **different types**: Merge Structures joins only structures of one type. A fragment traced with the wrong type
  needs its type changed first
  ({ref}`Trace a cell and its connections, "Change a structure's type" <change-a-structures-type>`).
- **labels differ**: the merge keeps the cell's label and drops the fragment's. Two firm, different classes mean one
  of them is wrong, or the fragment is not this cell's; settle that first
  ([Settle a doubtful cell and relabel it](settle-a-doubtful-cell-and-relabel-it.md)).
- **no notes**: write a note on the fragment before you merge (step 4); the merge copies it into the cell's notes.
- **user(s) saved locations of the fragment**: someone else traced it, and the merge drops any **In Progress** tag that
  claims it. Ask them first
  ([Move or delete an annotation another annotator made](move-or-delete-an-annotation-another-annotator-made.md)).

**2. Same process**

- **overlaps ... (traced twice?)**: on that section, a location of each covers the same spot. Two numbers traced
  the same stretch of process. After the merge the cell would have two locations on each such section; remove the
  fragment's copies first (step 4).
- **nearest pair**: the two locations, one of each, that lie nearest on different sections, edge to edge. This is
  where you link the two after the merge. It uses volume positions, which can be a few µm off on RC1
  ({ref}`RC1 volume positions <rc1-volume-positions-stale>`); look in Viking before you trust a small distance.
- **no cell location within ... µm**: the fragment doesn't reach the cell. Either a stretch between them is
  untraced, or the fragment is another process. In the RC1 list of doubtful labels, fragment 62842 (1 location,
  section 209) and cell 62835 share the label `GC DS?`, but their nearest locations are about 32 µm apart: the
  label alone doesn't make them one cell.

**3. Links**

- **both are linked to {ID}**: the database allows one link per pair of structures, so the merge would fail. Viking
  1.2.157 names the partners and refuses before it sends the merge; older Viking shows only **Merge error**.
  Delete the fragment's link to that partner first.
- **child ... linked to {ID} on {parent}**: each synapse and gap junction half that moves to the cell, and the cell
  across from it. These become the cell's contacts. Read them: a partner of a class the cell never contacts is a
  hint that the fragment is not this cell's.
- **linked to {ID} on the cell**: after the merge the cell makes a synapse onto itself. Usually one half is on the
  wrong parent ([Find fragments that carry both halves of one synapse](find-fragments-that-carry-both-halves-of-one-synapse.md));
  a real {term}`autapse` is rare ([Audit same-cell chemical synapses](audit-same-cell-chemical-synapses-autapse-or-merged-cells.md)).
- **linked to {ID} on the fragment itself**: fix this before the merge, or the cell inherits it
  ([Find fragments that carry both halves of one synapse](find-fragments-that-carry-both-halves-of-one-synapse.md#fragment-both-halves-move)).
- **no section in common with the fragment**: the half sits on sections the fragment doesn't reach. It may belong
  to another cell; look before you merge.

## 3. Look at the join in Viking

The script finds candidates. The tissue decides.

1. Press **F12**, type the fragment's location from the **nearest pair** line, and press **Enter**.
2. Step one section at a time with **+** and **-** from the fragment into the cell and two or three sections beyond.
   Don't use **Shift+Plus** here: it skips ten sections.
3. On each section, check that the fragment's profile and the cell's are one process: the same membrane, the same
   contents, no second profile alongside
   ([Tell a crossing or touching process from a branch](tell-a-crossing-or-touching-process-from-a-branch.md)).
   Where one location hides the other, point at it and press **Del** to hide it for a while; nothing is deleted,
   and **Insert** over the spot brings it back.
4. If there is a gap of untraced sections between them, trace it first on the cell, or the merge joins two pieces
   you can't show are one.
5. If you are not sure, don't merge. Write what you saw in both structures' notes, tag one location of the join
   **Questionable** (**Shift+Q**), and leave it for a reviewer
   ([Unknown, Questionable or a note](use-unknown-structure-the-questionable-tag-or-a-note.md)).

## 4. Prepare the fragment

These steps need Annotate rights.

1. **Fix the children first.** Move any half that sits on the wrong cell with **Change Parent...**
   ([Fix a synapse half on the wrong cell or of the wrong type](fix-a-synapse-half-on-the-wrong-cell-or-type.md)),
   and delete the fragment's link to any partner the cell already links to.
2. **Remove the copies traced twice.** On each section the script listed as an overlap, keep the location that
   follows the membrane better (usually the cell's), right double-click the other and choose **Delete**. Delete
   removes the location and its links and does not relink its neighbours. Keep at least one location of the
   fragment: deleting a structure's last location deletes the structure.
3. **Write a note on the fragment.** Right double-click a location of it, **Properties**, **Notes** tab: what it is
   and why it joins the cell, for example "Fragment of cell 108045: one process, checked on sections 245-250.
   2026-12-07, <your name>". The merge copies it into the cell's notes as a record.
4. **Copy what you want to keep** from the fragment's label and tags into that note. The merge drops them.

## 5. Merge

Merging needs Review rights on the volume. Without them, write the request in the cell's notes (both numbers, and
that the fragment's checks are done), tag the cell **Needs Work** with **F9**, and ask a reviewer
([Review a finished cell](review-a-finished-cell.md), "Fixes that need Review rights").

1. Choose **Annotation > Merge Structures**.
2. Enter the cell's number in **Keep Structure ID:** and the fragment's in **Merge Structure ID:**. Each box shows
   the structure's label beside it; check that they are the two you mean.
3. Click **Merge**.

The window, the order of the two boxes and every message it can show:
[Split or merge a cell](split-or-merge-a-cell.md#merge-cells).

## 6. Check the cell after the merge

1. **Link the two parts.** Go to the **nearest pair** (or, after step 4, the fragment's location next to the cell's
   end). Link the two locations on neighbouring sections
   ([Trace a cell and its connections](trace-a-cell-and-its-connections.md), "Link locations"). Don't press **Enter**
   after **Shift+Plus** to do it: that makes one link across ten sections.
2. **Count the pieces.** The review script's `pieces` line must read 1
   ([Review a finished cell](review-a-finished-cell.md)). For several cells at once:
   [Link the pieces a merge left apart](link-the-pieces-a-merge-left-apart.md).
3. **Run the check script again** with the same numbers. It now stops with `no such structure (deleted, or already
   merged)` for the fragment: the merge is saved.
4. **Read the cell's notes.** The fragment's note sits between the `MERGE FROM` lines. Add a line if you fixed
   anything in step 4.
5. **Check the label.** If the fragment's synapses settle a doubt about the cell's class, relabel it as in
   [Settle a doubtful cell and relabel it](settle-a-doubtful-cell-and-relabel-it.md).
6. **Tell others.** Anyone who had the volume open sees the old numbers until they open it again
   ([Check a cell after someone else merged or split it](check-a-cell-after-someone-else-merged-or-split-it.md),
   step 1). Tell whoever traced the fragment that its number is gone.

## RC1 example

Cell 108045 and the piece 114564 (both labelled `AC`, RC1's broad amacrine label) cover the same
small profile on sections 245 to 248; 114564 then goes on alone to section 263, and its two synapse halves both
face cell 5531 (labelled `CBb3`). If the tissue shows one process, the steps are: delete 114564's four locations on
245-248, note the fragment, merge 114564 into 108045, and link location 1183239 (section 249) to 1146144 (section
248, where 108045 now ends). Labels and types here are RC1's and show the pattern only
([Which labels to trust](../explanation/which-labels-to-trust.md)).

% check: odata Locations(1183239)?$select=ID,ParentID,Z
```json
{"ID": 1183239, "ParentID": 114564, "Z": 249}
```

% check: odata Locations(1146144)?$select=ID,ParentID,Z
```json
{"ID": 1146144, "ParentID": 108045, "Z": 248}
```

These were the data on 2026-12-07; someone may have merged or changed them since.

## Undo

A merge is not in Viking's undo history. Splitting the cell at the link you made in step 6 gives the fragment's part
a new number, not its old one, and the dropped label and tags don't come back
([Split or merge a cell](split-or-merge-a-cell.md), "Undo a split or a merge"). That is why the checks come first.

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| `{number}: no such structure (deleted, or already merged)` before you merged | A wrong number, or someone merged or deleted it already. | Look for `BEGIN MERGE FROM {number}` in nearby cells' notes ([Check a cell after someone else merged or split it](check-a-cell-after-someone-else-merged-or-split-it.md)). |
| The script stops with `KeyError: 'value'` or `TypeError: 'NoneType'` | The OData service answered with an error, for example a wrong volume name. | Open the `odata` URL with `/Structures?$top=1` in a browser and read the error. |
| `Structures #{KeepID} and #{MergeID} are both linked to #{ID}, ...` in **Merge Structures** | Both link to the same partner. | Delete the fragment's link to each partner named, then merge again. |
| **Merge error** right after you click | Most often no Review rights on this volume, or (before Viking 1.2.157) a shared partner. | Run the script and read its `3. Links` lines; otherwise ask a reviewer. |
| The **Merge** button stays grey, with `Merged structures must have the same type...` | The fragment is of another type. | Change its type first (see **different types** under "Read the output"). |
| After the merge the cell has two pieces | The merge links nothing. | Step 6, item 1. |
| After the merge the cell has a synapse onto itself | A child of the fragment was linked to a half on the cell. | [Find fragments that carry both halves of one synapse](find-fragments-that-carry-both-halves-of-one-synapse.md). |

<!-- media wanted: RC1 cells 108045 and 114564 on sections 247-250: the two numbers on one profile, then the merged
cell with the new link; needs a runner op menu (record mode saves nothing) and must not run against the live RC1
database. -->
