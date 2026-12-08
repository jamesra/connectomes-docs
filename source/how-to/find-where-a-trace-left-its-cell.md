---
page-kind: how-to
sources:
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs (GoToLocation clears LastEditedAnnotationID unless kept for Backspace)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/View/LocationLink_ContextMenuView.cs (Delete Link, Split structure)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Location_ViewModelBase.cs (Delete)"
  - "Viking:Servers/AnnotationDatabase/dbo/Tables/Location.sql (Location_update trigger sets LastModified on every update)"
  - "connectomes-docs:source/how-to/split-or-merge-a-cell.md (find the first wrong location; split; linked, not repeated)"
  - "connectomes-docs:source/how-to/trace-across-a-branch-point-and-a-tangential-process.md (tangential processes step sideways on purpose; linked)"
  - "connectomes-docs:source/how-to/review-a-finished-cell.md (jumps across skipped sections, checklist item 4; linked)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Scale(); Structures(410) Locations and LocationLinks; Locations filtered by Z, Parent/TypeID, VolumeX and VolumeY with VolumeShape; script run 2026-12-07)"
  - "RC1 VikingXML:https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML (Section Number list)"
---

# Find where a trace left its cell

A read-only script that lists, on every cell you traced, the {term}`location link`s between neighbouring sections
whose two locations lie far apart sideways, names the other cell a location sits in, and how to check and fix each
one in Viking.

Sections are thin compared with a process, so from one section to the next a process moves sideways by less than
its own radius, unless it runs nearly along the section. A link whose two locations lie several radii apart is
where the tracing most often went wrong: the next location was placed in a neighbouring process, and the trace
went on in the neighbour. From that link on, the cell takes the neighbour's shape and synapses as its own
([Fix a cell traced into its neighbour](split-or-merge-a-cell.md)).

[Review a finished cell](review-a-finished-cell.md) lists links that skip sections. This page looks at links
between neighbouring sections, on all your cells at once. [Find two cells traced through one
profile](find-two-cells-traced-through-one-profile.md) finds the other sign of the same mistake: two cells on one
profile of one section.

## What the script measures

For each link of a cell whose two locations are on neighbouring sections of the volume (sections the volume does
not have are skipped over), the sideways distance between the two centres. A link is listed as a jump when that
distance is more than `factor` (2) times:

- the larger radius of the two locations, and
- the usual step of the cell there: the median sideways distance of the other links at its two ends.

The second test leaves out a process that runs along the section, where every step is long
([Trace across a branch point and a tangential process](trace-across-a-branch-point-and-a-tangential-process.md)).

For each jump the script then looks at both locations on their own sections, and names any other cell of the same
type whose outline or circle holds the location's centre. Those jumps are listed first: the trace landed inside
another traced cell.

If many of a cell's jumps fall between the same two sections, the script names those sections too: there the
sections are more likely out of line than the trace wrong.

## Run the script

It reads the volume's public {term}`OData` service and the volume's section list. It needs no account and no
Viking, and it changes nothing.

1. Install the two packages it needs (`shapely` tests whether a point lies inside an outline):

   % check: run
   ```console
   python -m pip install requests shapely
   ```

2. Start `python` and paste the script. Set `cells` to your cells, or set it to `[]` and `me` to your user name
   exactly as Viking shows it under **Last Editor**. For another volume, change `RC1` in `odata`, and `volume_xml` to
   the address under **Selected URL:** when you open the volume.

   % check: run
   ```python
   import re
   import requests
   from collections import Counter
   from shapely import wkt
   from shapely.geometry import Point

   volume_xml = "https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML"
   odata = "https://websvc.codepharm.net/RC1/OData"
   me = "your user name"
   cells = [410]  # your cells; or [] to find them by `me`
   min_mine = 5   # a cell counts as yours when you last saved at least this many of its locations
   factor = 2.0   # list a link whose sideways step is more than this many times the larger radius
                  # and this many times the usual step of the links on either side
   many = 5       # name two sections between which the cell has at least this many jumps

   def fetch(url, params=None):
       """One GET. On an error, say so without the URL: the query can hold your user name."""
       try:
           r = requests.get(url, params=params, timeout=300)
           r.raise_for_status()
           return r.json()
       except requests.RequestException as e:
           why = f"HTTP {e.response.status_code}" if e.response is not None else type(e).__name__
           raise RuntimeError(f"OData query failed ({why}); check odata and me, or try again later") from None

   def get_all(path, **params):
       rows, url = [], f"{odata}/{path}"
       while url:
           page = fetch(url, params)
           rows += page["value"]
           url, params = page.get("@odata.nextLink"), None
       return rows

   um = requests.get(f"{odata}/Scale()", timeout=60).json()["X"]["Value"] / 1000  # µm per volume pixel
   present = sorted({int(n) for n in re.findall(r'<Section Number="(\d+)"', requests.get(volume_xml, timeout=120).text)})
   above = dict(zip(present, present[1:]))  # each section's neighbour above in the volume
   FIELDS = "ID,ParentID,Z,VolumeX,VolumeY,Radius,VolumeShape"

   def area(loc):
       """A location's area on its section: its outline, or its circle; None for a line."""
       text = loc["VolumeShape"]["Geometry"]["WellKnownText"]
       if text.startswith(("CURVEPOLYGON", "POINT")):
           return Point(loc["VolumeX"], loc["VolumeY"]).buffer(loc["Radius"])
       shape = wkt.loads(text)
       return shape.buffer(0) if shape.geom_type.endswith("Polygon") else None

   def inside(loc, cell_type, cell):
       """The other cells of the same type whose outline or circle holds this location's centre."""
       x, y, reach = loc["VolumeX"], loc["VolumeY"], 10 / um  # centres up to 10 µm away: large outlines and somata
       others = get_all("Locations", **{  # whole pixels: OData refuses numbers with more than 15 digits
           "$filter": f"Z eq {loc['Z']} and ParentID ne {cell} and Parent/TypeID eq {cell_type}"
                      f" and VolumeX gt {x - reach:.0f} and VolumeX lt {x + reach:.0f}"
                      f" and VolumeY gt {y - reach:.0f} and VolumeY lt {y + reach:.0f}",
           "$select": FIELDS})
       return sorted({o["ParentID"] for o in others if area(o) and area(o).contains(Point(x, y))})

   def step(a, b):
       """Sideways distance between two locations' centres, in volume pixels."""
       return ((a["VolumeX"] - b["VolumeX"]) ** 2 + (a["VolumeY"] - b["VolumeY"]) ** 2) ** 0.5

   if not cells:
       mine = get_all("Locations", **{"$filter": f"Username eq '{me}'",
                                     "$select": "ID", "$expand": "Parent($select=ID,ParentID)"})
       per_cell = Counter(l["Parent"]["ParentID"] or l["Parent"]["ID"] for l in mine)
       cells = sorted(c for c, n in per_cell.items() if n >= min_mine)
   print(f"cells: {len(cells)}")

   for cell in cells:
       cell_type = get_all("Structures", **{"$filter": f"ID eq {cell}", "$select": "TypeID"})[0]["TypeID"]
       locs = {l["ID"]: l for l in get_all(f"Structures({cell})/Locations",
                                           **{"$select": "ID,Z,VolumeX,VolumeY,Radius"})}
       links = [(locs[e["A"]], locs[e["B"]]) for e in get_all(f"Structures({cell})/LocationLinks", **{"$select": "A,B"})
                if e["A"] in locs and e["B"] in locs]
       steps = {}  # location -> [(linked location, sideways step)]
       for a, b in links:
           steps.setdefault(a["ID"], []).append((b["ID"], step(a, b)))
           steps.setdefault(b["ID"], []).append((a["ID"], step(a, b)))

       jumps, checked = [], 0
       for a, b in links:
           a, b = sorted((a, b), key=lambda l: l["Z"])
           if above.get(int(a["Z"])) != int(b["Z"]):
               continue  # only links between neighbouring sections of the volume
           checked += 1
           d, r = step(a, b), max(a["Radius"], b["Radius"])
           around = sorted(s for end, other in ((a, b), (b, a)) for o, s in steps[end["ID"]] if o != other["ID"])
           usual = around[len(around) // 2] if around else 0  # the median step of the links on either side
           if d > factor * r and d > factor * usual:
               jumps.append((d, r, usual, a, b))

       per_pair = Counter((a["Z"], b["Z"]) for d, r, usual, a, b in jumps)
       found = []
       for d, r, usual, a, b in jumps:
           on = [f"{l['ID']} is inside cell {', '.join(map(str, cs))}" for l in (a, b)
                 for cs in [inside(l, cell_type, cell)] if cs]
           found.append((not on, -d / r, a["ID"], a, b, d, r, usual, on))
       print(f"\ncell {cell}: {checked} links between neighbouring sections, {len(jumps)} jumps, "
             f"{sum(1 for f in found if f[-1])} of them into another cell")
       for *_, a, b, d, r, usual, on in sorted(found, key=lambda f: f[:3]):
           print(f"  location {a['ID']} (section {a['Z']:g}) to {b['ID']} (section {b['Z']:g}): {d * um:.1f} µm "
                 f"sideways, {d / r:.1f} x the radius, usual step {usual * um:.1f} µm"
                 + (f"; {'; '.join(on)}" if on else ""))
       crowded = [f"{z1:g} to {z2:g} ({n})" for (z1, z2), n in per_pair.most_common() if n >= many]
       if crowded:
           print(f"  sections with {many} or more jumps: {', '.join(crowded)}")
   ```

It reads the volume once more for each jump, so a large cell with many jumps takes a few minutes (cell 410 below:
about two).

Example on RC1 with `cells = [410]`, checked 2026-12-07 (shortened):

```text
cells: 1

cell 410: 2978 links between neighbouring sections, 126 jumps, 5 of them into another cell
  location 1416949 (section 132) to 199782 (section 133): 9.1 µm sideways, 3.5 x the radius, usual step 0.7 µm; 199782 is inside cell 65658
  location 197959 (section 143) to 197958 (section 144): 5.9 µm sideways, 2.7 x the radius, usual step 0.8 µm; 197958 is inside cell 169043
  location 197996 (section 147) to 198000 (section 148): 5.6 µm sideways, 2.7 x the radius, usual step 0.7 µm; 197996 is inside cell 168670
  location 315623 (section 186) to 1423313 (section 188): 3.0 µm sideways, 2.4 x the radius, usual step 1.0 µm; 315623 is inside cell 6617
  location 198616 (section 245) to 198619 (section 246): 2.0 µm sideways, 2.4 x the radius, usual step 0.2 µm; 198616 is inside cell 16446
  location 1425934 (section 56) to 360983 (section 57): 3.8 µm sideways, 55.7 x the radius, usual step 0.1 µm
  location 316164 (section 249) to 316165 (section 250): 1.0 µm sideways, 9.8 x the radius, usual step 0.1 µm
  ...
  sections with 5 or more jumps: 249 to 250 (15)
```

### Read the output

- **links between neighbouring sections, jumps**: how many links the script compared, and how many it lists.
  `into another cell` counts the jumps listed first.
- **One line per jump**: the two locations, lower section first, how far apart they are sideways, that distance in
  radii of the larger location, and the cell's usual step there.
- **`is inside cell`**: that location's centre lies inside a location of another cell on the same section. Either
  the trace went into that cell, or the two cells overlap there
  ([Find two cells traced through one profile](find-two-cells-traced-through-one-profile.md)).
- **sections with ... or more jumps**: the cell jumps many times between these two sections. In the example, 15 of
  cell 410's jumps are between sections 249 and 250. When the jumps there all point roughly the same way, the two
  sections are out of line, not the trace.

The list is of places to look at, not of mistakes. A very small circle (a thin process drawn as a dot) gives a
large ratio for a short step; the µm value says how far the trace really moved.

## Check and fix each one

1. In Viking, press **F12**, type the first location number and press **Enter**. Viking centres on it.
2. Step to the other section with **+** or **-**, and back, watching the process. Look at the membranes: does the
   process at the second location continue the one at the first?
3. Fix it:

   | What you see in Viking | Fix |
   | --- | --- |
   | The second location is in another process, and the trace goes on in it | The trace left the cell here. Follow it on to see how far it went: a few locations, with nobody else's work on them, you delete (right double-click, **Delete**); a longer stretch, a branch, or one with synapses, you split off at this link ([Fix a cell traced into its neighbour](split-or-merge-a-cell.md)). Then trace the cell on from the first location along its own process. |
   | The second location is in another process, and the trace comes back to the cell a few sections on | Delete the locations in the other process; deleting does not relink. Trace the cell's own process across those sections and link it to the first right location after them ([Trace a cell and its connections](trace-a-cell-and-its-connections.md), "Link locations"; across damaged sections, [Link the pieces a merge left apart](link-the-pieces-a-merge-left-apart.md)). |
   | The process really moves that far: it runs along the section, or turns sharply | Nothing. If the step is long because locations are missing, add them ([Trace across a branch point and a tangential process](trace-across-a-branch-point-and-a-tangential-process.md)). |
   | The location is on the right process but placed off its centre, or its circle is far too small | Move the location to the process's centre, or resize its circle ([Trace a varicosity and a rapidly narrowing process](trace-a-varicosity-and-a-rapidly-narrowing-process.md)). |
   | Many jumps between the same two sections, all the same way, and the tissue in Viking lines up there | The stored volume positions of one side are out of date (on RC1, sections from 250 on were not refreshed after 2026-11-17: the 249 to 250 jumps above). The tracing is right. Don't move the annotations; ask a reviewer to check ([What to do when many traces jump between two sections](what-to-do-when-many-traces-jump-between-two-sections.md)). |
   | Many jumps between the same two sections, all the same way, and the tissue itself shifts there | The sections are out of line. Don't move the annotations: report it ([Report a bad section or registration](report-a-bad-section.md), [Check a registration with the mesh views](check-a-registration-with-the-mesh-views.md)). |
   | You can't tell | Tag the location `Questionable`, or write the location numbers and your doubt in the cell's notes ([Unknown, Questionable or a note](use-unknown-structure-the-questionable-tag-or-a-note.md)). |

4. Run the script again. A jump you fixed is gone from the list.

After the jump with **F12**, **Enter** places nothing until you click a location: the jump clears the location Viking
continues from. Splitting needs Review rights; without them, write the link's two location numbers in the cell's
notes and ask a reviewer. Locations another annotator traced are theirs to change unless you are sure
([Move or delete an annotation another annotator made](move-or-delete-an-annotation-another-annotator-made.md)).
When the trace went into a cell someone else traces, write in that cell's notes what you removed.

## Limits

- **Only links between neighbouring sections.** A jump across skipped sections is checked in
  [Review a finished cell](review-a-finished-cell.md).
- **A trace that drifts into its neighbour a little at a time** has no single long step. Look for it as an overlap
  ([Find two cells traced through one profile](find-two-cells-traced-through-one-profile.md)) or by the cell gaining
  partners its class should not have.
- **`is inside cell` needs the other cell traced** on that section, and of the same type as yours.
- **The thresholds are choices.** Raise `factor` to see fewer, larger jumps; lower it to see more.

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| `cells: 0` | `me` is not your user name as stored, or every location of yours was saved since by someone else (a reviewer, or an operator's remap, which makes the operator the **Last Editor**). | Copy the name from **Last Editor**, or set `cells` by hand. |
| `ModuleNotFoundError: No module named 'shapely'` | Step 1 was skipped, or ran in another Python. | Run step 1 with the same `python` you start in step 2. |
| The script stops with `RuntimeError: OData query failed (HTTP <code>)`, `KeyError: 'value'` or `IndexError: list index out of range` | The OData service answered with an error or nothing, for example a wrong volume name or cell number, or a user name with a `'` in it. | Open the `odata` URL with `/Structures(<cell>)` in a browser and read the error; write a `'` in `me` as `''`. |
| `0 links between neighbouring sections` on a traced cell | `volume_xml` is another volume's, or the cell's locations are on alternate sections only. | Set `volume_xml` to the address under **Selected URL:** for this volume. Links that skip a section are checked in [Review a finished cell](review-a-finished-cell.md). |
| A jump you fixed is still listed | Viking saved the change after the script read the volume, or it did not save. | Run the script again; if it stays, see [Find which of your edits did not save](find-which-of-your-edits-did-not-save.md). |
| You want to know when the trace went wrong | `LastModified` is rewritten by every volume position refresh, not only by edits. | Read the history as in [Read a cell's history](read-a-cells-history-who-changed-what-and-when.md). |
