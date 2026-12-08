---
page-kind: how-to
sources:
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/StructureChildStructuresPage.cs (Child Structures tab, Num Links)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/StructureLocations/StructureRow.cs (NumLinks, Last Editor)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs (GoToLocation clears LastEditedAnnotationID; Enter continues only from it)"
  - "Viking:Servers/GrpcAnnotationService/Services/LocationService.cs (Username set to the user who saves a location; LastModified set on every save)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/$metadata (Structure: ParentID, TypeID, Created, SourceOfLinks, TargetOfLinks, Locations; Location: Username)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (ParentID in (...) filter, SourceOfLinks/any() with $count, Locations by Username with Parent expanded; script run on cell 180, 2026-12-07 and 2026-12-08)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (cell 180 children linked only to each other: 132865 and 132866; partner halves with no locations; 2026-12-08)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/StructureLocations/StructureListODataQuery.cs (Num Links counts link ends, not partners; at 50235bfb6)"
  - viking-net48:Clients/Viking/WebAnnotation/UI/AnnotationMenu.cs at 1a5191e21
---

# Find your cells' unlinked synapse halves across the volume

A read-only script that lists, for every cell you traced or for the cells you name, the synapse and gap junction
halves that have no {term}`structure link`, and what to do with each.

A synapse or gap junction is two {term}`child structure`s, one on each cell, joined by a structure link
([Annotation conventions](../explanation/annotation-conventions.md#links)). A half with no link says "this cell has
a contact here" without saying with what. Network exports, partner counts and motif searches only follow links, so
every unlinked half is a contact missing from the circuit
([Find the partner classes of a cell class](find-the-partner-classes-of-a-cell-class.md)).

For one cell, Viking shows the same thing: **Properties**, **Child Structures** tab, sort by **Num Links**
([Review a finished cell](review-a-finished-cell.md), check 5). This page is for all your cells at once, or for the cells you list in `cells`.

## Run the script

The script reads the volume's public {term}`OData` service. It needs no account and no Viking, and it changes
nothing.

1. Install the one package it needs:

   % check: run
   ```console
   python -m pip install requests
   ```

2. Start `python` and paste the script. Set `me` to your user name exactly as Viking shows it under
   **Last Editor**. For another volume, change `RC1` in `odata`.

   % check: run
   ```python
   import requests
   from collections import Counter

   odata = "https://websvc.codepharm.net/RC1/OData"
   me = "your user name"
   cells = []        # or list cell numbers, e.g. [180, 476], to skip the search by your name
   min_mine = 5      # a cell counts as yours when you last saved at least this many of its locations
   min_share = 0.10  # skip child types that are linked this rarely across the volume

   def fetch(url):
       """One GET. On an error, say so without the URL: the query can hold your user name."""
       try:
           r = requests.get(url, timeout=300)
           r.raise_for_status()
           return r.json()
       except requests.RequestException as e:
           why = f"HTTP {e.response.status_code}" if e.response is not None else type(e).__name__
           raise RuntimeError(f"OData query failed ({why}); check odata and me, or try again later") from None

   def get_all(url):
       rows = []
       while url:
           page = fetch(url)
           rows += page["value"]
           url = page.get("@odata.nextLink")
       return rows

   def count(filter_):
       return fetch(f"{odata}/Structures?$filter={filter_}&$count=true&$top=0")["@odata.count"]

   # 1. Your cells: those where you are Last Editor of enough locations
   if not cells:
       mine = get_all(f"{odata}/Locations?$filter=Username eq '{me}'"
                      "&$select=ID&$expand=Parent($select=ID,ParentID)")
       per_cell = Counter(l["Parent"]["ParentID"] or l["Parent"]["ID"] for l in mine)
       cells = sorted(c for c, n in per_cell.items() if n >= min_mine)
   print(f"cells: {len(cells)}")

   # 2. Their child structures, with their links and locations
   children = []
   for i in range(0, len(cells), 50):
       ids = ",".join(str(c) for c in cells[i:i + 50])
       children += get_all(f"{odata}/Structures?$filter=ParentID in ({ids})"
                           "&$select=ID,ParentID,TypeID,Created"
                           "&$expand=SourceOfLinks($select=SourceID),TargetOfLinks($select=TargetID),"
                           "Locations($select=ID,Z)")
   unlinked = [c for c in children if not c["SourceOfLinks"] and not c["TargetOfLinks"]]

   # 3. How often each child type is linked across the whole volume
   types = {t["ID"]: t["Name"].strip() for t in get_all(f"{odata}/StructureTypes?$select=ID,Name")}
   linking = set()
   print("\ntype                       unlinked here   linked in the volume")
   for t in sorted({c["TypeID"] for c in unlinked}):
       total = count(f"TypeID eq {t}")
       linked = count(f"TypeID eq {t} and (SourceOfLinks/any() or TargetOfLinks/any())")
       if total and linked / total >= min_share:
           linking.add(t)
       n = sum(c["TypeID"] == t for c in unlinked)
       print(f"{types.get(t, str(t))[:26]:<26} {n:>13}   {linked:>7} of {total:<7}"
             f"{'' if t in linking else '  (rarely or never linked: skipped)'}")

   # 4. Unlinked halves of the types that link, by cell, oldest first
   todo = sorted((c for c in unlinked if c["TypeID"] in linking and c["Locations"]),
                 key=lambda c: (c["ParentID"], c["Created"]))
   print(f"\nunlinked halves to look at: {len(todo)}")
   print("cell      type                  half      sections   go to      created")
   for c in todo:
       z = sorted(l["Z"] for l in c["Locations"])
       sections = f"{z[0]:g}" if z[0] == z[-1] else f"{z[0]:g}-{z[-1]:g}"
       first = min(c["Locations"], key=lambda l: l["Z"])["ID"]
       print(f"{c['ParentID']:<9} {types.get(c['TypeID'], str(c['TypeID']))[:20]:<20}  {c['ID']:<9} "
             f"{sections:<10} {first:<10} {c['Created'][:10]}")
   ```

It takes seconds for a few dozen cells.

Example: on RC1, with `cells = [180]` (checked 2026-12-08), the start of the output:

```text
cells: 1

type                       unlinked here   linked in the volume
Postsynapse                           30     22251 of 46675
Ribbon Synapse                         9      7381 of 21027
Endocytosis                           13         0 of 843      (rarely or never linked: skipped)
Ribbon cluster                        12         5 of 229      (rarely or never linked: skipped)
...

unlinked halves to look at: 72
cell      type                  half      sections   go to      created
180       Postsynapse           4929      303-305    1317984    2009-08-05
...
180       Ribbon Synapse        31273     277-278    469673     2011-10-28
```

The type names are RC1's; your volume's list decides what each type is and which types link
([Read a volume's structure types before you start](read-a-volumes-structure-types-before-you-start.md)).

### Read the output

- **cells**: the cells the script found. A cell counts as yours when you are the {term}`Last Editor` of at least
  `min_mine` of its locations, its child structures' locations included. Last Editor is only the last person to save
  each location, so a cell a reviewer or an operator saved after you may be missing, and a cell you only touched
  may be listed ([Read a cell's history](read-a-cells-history-who-changed-what-and-when.md)). Set `cells` by hand
  when the list is wrong.
- **The type table**: every child type with unlinked children on your cells, and how many structures of that type
  carry a link across the whole volume. Organelles, markers and boundaries never link, and some contact types link
  only rarely; the script skips a type linked in less than `min_share` of its structures. Lower `min_share` to `0`
  to see them all.
- **The halves**: one row per unlinked half. **go to** is its location on the lowest section; type it into
  **Annotation → Go to Location ID** (**F12**). **created** is when the half was made: an old half on a cell you
  finished long ago was probably forgotten; a new one may be waiting for a partner someone is tracing now.

## Decide what each half is

Go to the half and look across the membrane, on its section and the sections above and below (**+**, **-**).

| What you find | What to do |
|---|---|
| The partner profile carries another cell's number | The partner is traced: add its half and the link ([Start a partner cell from an unlinked synapse half](start-a-partner-cell-from-an-unlinked-synapse-half.md), "Is the partner already traced?"). |
| The partner profile is not traced | Start the partner cell and link it (same page), or leave it and write in the cell's notes that the partner is untraced. |
| Another half of the same type on the same cell sits on the same density, and it is linked | One synapse annotated twice: [Find and clean up duplicate synapse halves](find-and-clean-up-duplicate-synapse-halves.md). |
| The half is on the wrong cell, or of the wrong type | [Fix a synapse half on the wrong cell or of the wrong type](fix-a-synapse-half-on-the-wrong-cell-or-type.md). |
| The partner process leaves the volume, or can't be followed to a cell | Leave the half unlinked and say why in a note on it, so the next person doesn't search again ([Label, tag and add notes](label-tag-and-note-a-structure.md)). |
| No contact after all: an oblique membrane cut or a fold | Delete the half ([Tell a conventional synapse from an oblique membrane cut or a fold](tell-a-conventional-synapse-from-an-oblique-membrane-cut-or-a-fold.md)). |
| You can't tell | Tag it `Questionable` or write a note, so a reviewer finds it ([Unknown, Questionable or a note](use-unknown-structure-the-questionable-tag-or-a-note.md)). |

Before you add a partner half or start a partner cell on a cell someone else traces or has claimed, check its tags
and notes ([Pick a cell to trace and hand it on](pick-a-cell-and-hand-it-on.md)).

After a jump to the half (**F12**), [Where Enter and F3 continue from](../reference/viking/client/shortcuts.md#where-enter-and-f3-continue-from) says what **Enter**, **F3**, a click on empty tissue and **Backspace** do. Place
the partner half with its key, or start a cell with a drag from an arrow circle, then go on with **Enter**
([Resume your own cell after weeks away](resume-your-own-cell-after-weeks-away.md), step 5).

Run the script again when you are done: the rows you linked are gone; the ones left should each have a note.

## Halves that are linked but still lack a partner

The script, like **Num Links**, counts links, not partners. A half can carry a link and still have no partner on
another cell. These pages find each case:

| The half's link goes to | What it means | Where to fix it |
|---|---|---|
| A half on the same cell | The cell is connected to itself: a real {term}`keyhole` or {term}`autapse`, or one half on the wrong parent | [Find synapse halves linked to their own cell](find-synapse-halves-linked-to-their-own-cell.md); for gap junctions, [Audit a cell's self gap junctions](audit-a-cells-self-gap-junctions-keyhole-or-annotation-error.md) |
| A half with no locations | Viking draws nothing for the partner, but exports keep the connection | [Find structures with no locations or with locations on a missing section](find-structures-with-no-locations-or-with-locations-on-a-missing-section.md) |
| A half on a {term}`fragment` | The partner process is traced for a few sections only, under its own number | [Merge a fragment into its cell](merge-a-fragment-into-its-cell.md) |

Example: on RC1, cell 180 has two gap junction halves, 132865 and 132866, linked only to each other (checked
2026-12-08). Both rows show `1` under **Num Links**, and the script does not list them. One of them, in the volume's
OData service:

% check: odata Structures(132865)
```json
{"ID": 132865, "ParentID": 180, "TypeID": 28}
```

## Troubleshooting

| Message or symptom | Cause | What to do |
|---|---|---|
| `cells: 0` | `me` is not your user name as stored (spelling), or every location of yours was saved since by someone else (a reviewer, an operator's remap) | Copy the name from **Last Editor** on one of your locations, or set `cells` by hand. |
| A cell you traced is not listed | Fewer than `min_mine` of its locations show you as Last Editor | Lower `min_mine`, or add the cell to `cells`. |
| A half you linked today is still listed | The link was saved after the query, or did not save | Run the script again; if it stays, see [Find which of your edits did not save](find-which-of-your-edits-did-not-save.md). |
| A type you expect to link is marked `skipped` | Few structures of that type are linked in this volume | Set `min_share = 0`, and read the type's link rules ({ref}`Structure types and links <which-types-may-link>`). |
| The script stops with `RuntimeError: OData query failed (HTTP <code>)` | The OData service answered with an error (wrong volume name, or a user name with a `'` in it) | Open the `odata` URL with `/Structures?$top=1` in a browser and read the error; write a `'` in `me` as `''`. |
