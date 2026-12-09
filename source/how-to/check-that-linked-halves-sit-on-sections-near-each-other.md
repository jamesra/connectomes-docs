---
page-kind: how-to
sources:
  - "James Anderson, 2026-12-07 (annotation pages explain general concepts; a project's types appear only as examples)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/View/SectionAnnotationsView.cs (structure links are added for the locations on the section shown)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/SectionStructureLinksAnnotationsViewModel.cs (a link line is drawn between the nearest locations of the two halves on the section shown; none when a half has no location there)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/LinkAnnotationsCommand.cs (a link snaps to a structure on the section shown, then on the adjacent sections)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/View/StructureLink_ContextMenuView.cs (Delete on a link line removes only the link)"
  - "connectomes-docs:source/how-to/trace-a-synapse-that-spans-several-sections.md (continue a half; put the partner half on the same sections; linked)"
  - "connectomes-docs:source/how-to/find-and-clean-up-duplicate-synapse-halves.md (one synapse split into two structures; linked)"
  - "connectomes-docs:source/how-to/find-structures-with-no-locations-or-with-locations-on-a-missing-section.md (halves with no locations; linked)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Scale(); StructureTypes; Locations grouped by ParentID with min and max Z; StructureLinks; Structures with ID in a list, Locations expanded; Structures(23231); script run 2026-12-07)"
  - "RC1 VikingXML:https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML (Section Number list)"
---

# Check that linked halves sit on sections near each other

A read-only script that lists the {term}`structure link`s of a volume whose two halves share no section and lie more
than a set number of sections apart, and what to do with each in Viking.

The two halves of a synapse or gap junction face each other across one cleft, so each is drawn on the sections where
its own density shows, and they usually share at least one section
([Trace a synapse that spans several sections](trace-a-synapse-that-spans-several-sections.md), "Put the partner half
on the same sections"). Halves several sections apart are either one contact drawn on different sections, which
makes the synapse look smaller or split in measurements and 3D views, or two different contacts linked by mistake,
which adds a connection that is not in the tissue.

A link whose halves share no section is also hard to fix in Viking: Viking draws a link line only on a section where
both halves have a line, so there is no line to click.

This page is for reviewers and leads checking a whole volume, and for annotators who set `cells` to their own cells.
[Find synapse halves whose link points the wrong way](find-synapse-halves-whose-link-points-the-wrong-way.md) checks
the direction of the same links; this page checks only where the halves are.

## 1. List the links

The script reads the volume's public {term}`OData` service and its section list. It needs no account and no Viking,
and it changes nothing.

1. Install the one package it needs:

   % check: run
   ```console
   python -m pip install requests
   ```

2. Start `python` in the folder where you want the list, and paste the script. For another volume, change `RC1` in
   `odata`, and `volume_xml` to the address under **Selected URL:** when you open the volume. Set `max_apart` to the
   largest number of sections between two halves you accept (`1`: halves on neighbouring sections are not listed;
   `0`: every link whose halves share no section is listed).

   % check: run
   ```python
   import bisect
   import csv
   import re
   import requests

   volume_xml = "https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML"
   odata = "https://websvc.codepharm.net/RC1/OData"
   max_apart = 1  # list links whose halves are more than this many sections apart
   cells = []     # only links with a half on these cells; [] for the whole volume
   show = 10      # lines to print; every line goes to the file

   def get_all(path, **params):
       rows, url = [], f"{odata}/{path}"
       while url:
           page = requests.get(url, params=params, timeout=300).json()
           rows += page["value"]
           url, params = page.get("@odata.nextLink"), None
       return rows

   present = sorted({int(n) for n in re.findall(r'<Section Number="(\d+)"', requests.get(volume_xml, timeout=120).text)})
   um = requests.get(f"{odata}/Scale()", timeout=60).json()["X"]["Value"] / 1000  # µm per volume pixel
   name = {t["ID"]: t["Name"].strip() for t in get_all("StructureTypes", **{"$select": "ID,Name"})}

   def steps(a, b):
       """Sections from a to b, counting only the sections the volume has."""
       return bisect.bisect_left(present, b) - bisect.bisect_left(present, a)

   # 1. The first and last section of every structure, and every structure link
   span = {g["ParentID"]: (g["Lo"], g["Hi"]) for g in get_all("Locations", **{
       "$apply": "groupby((ParentID),aggregate(Z with min as Lo,Z with max as Hi))"})}
   links = get_all("StructureLinks", **{"$select": "SourceID,TargetID,Bidirectional"})
   print(f"structure links: {len(links)}")

   # 2. Links whose halves have no section in common, and how many sections apart they are
   apart, no_locations = [], 0
   for k in links:
       a, b = span.get(k["SourceID"]), span.get(k["TargetID"])
       if a is None or b is None:
           no_locations += 1
       elif a[1] < b[0] or b[1] < a[0]:
           apart.append((steps(a[1], b[0]) if a[1] < b[0] else steps(b[1], a[0]), k))
   by_n = {}
   for n, k in apart:
       by_n[n] = by_n.get(n, 0) + 1
   print("halves with no section in common, by sections apart: "
         + (", ".join(f"{n}: {c}" for n, c in sorted(by_n.items())) or "none"))
   if no_locations:
       print(f"links with a half that has no locations: {no_locations}")

   # 3. Each link listed: types, cells, sections, and the sideways gap between the nearest locations
   far = [(n, k) for n, k in apart if n > max_apart]
   ids = sorted({k[e] for _, k in far for e in ("SourceID", "TargetID")})
   half = {}
   for i in range(0, len(ids), 100):
       for h in get_all("Structures", **{"$filter": f"ID in ({','.join(map(str, ids[i:i + 100]))})",
                                         "$select": "ID,TypeID,ParentID",
                                         "$expand": "Locations($select=ID,Z,VolumeX,VolumeY,Radius)"}):
           half[h["ID"]] = h
   rng = lambda z: f"{z[0]:g}" if z[0] == z[-1] else f"{z[0]:g}-{z[-1]:g}"
   rows = []
   for n, k in far:
       s, t = half[k["SourceID"]], half[k["TargetID"]]
       if cells and s["ParentID"] not in cells and t["ParentID"] not in cells:
           continue
       # the closest pair of locations, nearest sections first; edge to edge, with circles as drawn,
       # points with radius 0, outlines and lines by their bounding circle
       ls, lt = min(((p, q) for p in s["Locations"] for q in t["Locations"]),
                    key=lambda pq: (abs(pq[0]["Z"] - pq[1]["Z"]),
                                    (pq[0]["VolumeX"] - pq[1]["VolumeX"]) ** 2 + (pq[0]["VolumeY"] - pq[1]["VolumeY"]) ** 2))
       d = ((ls["VolumeX"] - lt["VolumeX"]) ** 2 + (ls["VolumeY"] - lt["VolumeY"]) ** 2) ** 0.5
       side = max(0.0, d - (ls["Radius"] or 0) - (lt["Radius"] or 0)) * um
       rows.append({"apart": n, "source": s["ID"], "source_type": name.get(s["TypeID"], s["TypeID"]),
                    "source_cell": s["ParentID"], "source_sections": rng(sorted({l["Z"] for l in s["Locations"]})),
                    "target": t["ID"], "target_type": name.get(t["TypeID"], t["TypeID"]),
                    "target_cell": t["ParentID"], "target_sections": rng(sorted({l["Z"] for l in t["Locations"]})),
                    "sideways_um": f"{side:.1f}", "link": "two-way" if k["Bidirectional"] else "one-way",
                    "location": ls["ID"], "partner_location": lt["ID"], "outcome": ""})

   # 4. Print the farthest first, and write the work list
   rows.sort(key=lambda r: (-r["apart"], -float(r["sideways_um"])))
   print(f"\nlisted (more than {max_apart} sections apart): {len(rows)}")
   for r in rows[:show]:
       print(f"  {r['apart']} apart: {r['source_type']} {r['source']} (cell {r['source_cell']}, sections {r['source_sections']})"
             f" -> {r['target_type']} {r['target']} (cell {r['target_cell']}, sections {r['target_sections']});"
             f" {r['sideways_um']} µm sideways; location {r['location']}, partner {r['partner_location']}")
   if len(rows) > show:
       print(f"  ... {len(rows) - show} more in far-links.csv")
   with open("far-links.csv", "w", newline="", encoding="utf-8") as out:
       w = csv.DictWriter(out, fieldnames=list(rows[0]) if rows else ["apart"])
       w.writeheader()
       w.writerows(rows)
   print("\nwork list: far-links.csv")
   ```

It takes about 30 seconds on RC1.

Example on RC1, checked 2026-12-07 (shortened):

```text
structure links: 33359
halves with no section in common, by sections apart: 1: 1317, 2: 183, 3: 9, 4: 1, 5: 1
links with a half that has no locations: 5

listed (more than 1 sections apart): 194
  5 apart: Ribbon Synapse 23231 (cell 6156, sections 265-266) -> Postsynapse 23233 (cell 5117, sections 271-272); 0.3 µm sideways; location 1319395, partner 384426
  4 apart: Ribbon Synapse 102812 (cell 483, sections 250) -> Postsynapse 102818 (cell 70610, sections 254-255); 0.0 µm sideways; location 1114135, partner 1114153
  3 apart: Conventional 22740 (cell 5377, sections 181-182) -> Postsynapse 22741 (cell 161, sections 177-178); 0.4 µm sideways; location 376186, partner 988028
  ...

work list: far-links.csv
```

The type names are RC1's; your volume prints its own.

% check: odata Structures(23231)
```json
{"ID": 23231, "TypeID": 73, "ParentID": 6156}
```

### Read the output

| Part of the output | What it tells you |
| --- | --- |
| `by sections apart` | Every link whose halves share no section, counted by the gap: `1` is neighbouring sections, `2` one section between them. Only the sections the volume has are counted, so a missing section number does not add to the gap. |
| `links with a half that has no locations` | Halves with nothing to measure: [Find structures with no locations or with locations on a missing section](find-structures-with-no-locations-or-with-locations-on-a-missing-section.md). |
| `5 apart` | The nearest sections of the two halves are five sections apart. |
| `Ribbon Synapse 23231 (cell 6156, sections 265-266) -> Postsynapse 23233 ...` | The link's source half, its cell and sections, then the target half. |
| `0.3 µm sideways` | The gap, seen from above, between the two nearest locations: edge to edge, circles and points as drawn, outlines and lines by their bounding circle. |
| `location`, `partner` | The nearest location of each half, for **F12**. |

The `sideways_um`, `link` and an empty `outcome` column are in `far-links.csv`, with every line.

What it usually means: on RC1 most listed pairs are a fraction of a micrometre apart sideways, so they are one
contact whose halves were drawn on different sections. A pair micrometres apart sideways is more often a link to
the wrong half. Sort `far-links.csv` by `sideways_um` to look at those first.

## 2. Look at each link in Viking

1. Press **F12**, type `location` and press **Enter**. Viking centres on the source half.
2. Step with **+** and **-** to the partner's sections, through every section between. On each one, look for the
   density of each half and the cleft between them
   ([Recognise structures in the tissue](../explanation/recognise-structures.md)). To see the tissue under a line,
   point at it and press **Del**: that hides the annotation for a while and deletes nothing; **Insert** over the spot
   brings it back.
3. Decide and fix:

   | What you see | Fix |
   | --- | --- |
   | One contact, and each half's density shows on sections where it has no line | Continue each half onto the sections where its density shows ([Trace a synapse that spans several sections](trace-a-synapse-that-spans-several-sections.md), "Continue a half onto the next section"). Once the halves share a section, the link line shows there. |
   | One contact, and the densities really sit on different sections (a contact cut at a slant, a damaged section between) | Leave it. Write the two numbers and what you saw in a note on one half, so the next reviewer does not look again. |
   | One half is a second structure for a contact that already has a half on that cell | [Find and clean up duplicate synapse halves](find-and-clean-up-duplicate-synapse-halves.md): remove or merge the extra half. Its links go with it. |
   | Two different contacts: the partner half belongs to another release site | Link each half to the partner half of its own contact. To remove the wrong link, see below. |
   | You can't tell | Leave it. Tag a location of the half **Questionable** (**Shift+Q**) and write the two numbers and your doubt in a note ([Unknown, Questionable or a note](use-unknown-structure-the-questionable-tag-or-a-note.md)). |

4. Write the outcome in the `outcome` column if you share the list.

### Remove a wrong link

A link line, and its **Delete**, appear only on a section where both halves have a line. When the two halves belong
to different contacts, neither should get a line on the other's sections just to reach the link. Tag the cell
**Needs Work**, write the two numbers and "wrong link" in its notes, and ask whoever leads the annotation of the
volume ([Work alongside other annotators](work-alongside-other-annotators.md)). If one half is wrong as a whole,
deleting it removes its link too ([Fix a synapse half on the wrong cell or of the wrong type](fix-a-synapse-half-on-the-wrong-cell-or-type.md),
"Delete the old half").

Halves and links another annotator made are theirs to change unless you are sure
([Move or delete an annotation another annotator made](move-or-delete-an-annotation-another-annotator-made.md)).

## 3. Check the volume

On RC1 the stored volume positions are stale on some sections ({ref}`RC1 volume positions <rc1-volume-positions-stale>`); check the sections this depends on before trusting distances across sections.

Run the script again. A pair whose halves now share a section is gone from the list; a pair you decided to keep
stays, with your note on it.

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| `halves with no section in common, by sections apart: none` | Every linked pair shares a section. | Nothing. |
| No link line between the two halves on any section | The halves share no section. | Expected: see "Remove a wrong link", or continue the halves (step 3). |
| A pair shows `0.0 µm sideways` but the halves look far apart in Viking | One half is an outline or a line, measured by its bounding circle, which can reach past the other half. | Judge from the tissue. |
| Many pairs are listed with `2 apart` around the same section | That section may be damaged, so nobody drew on it. | [Recognise damaged and missing sections while tracing](recognise-damaged-and-missing-sections-while-tracing.md); leave them. |
| The script stops with `KeyError: 'value'` | The OData service answered with an error, for example a wrong volume name in `odata`. | Open the `odata` URL with `/StructureTypes?$top=1` in a browser and read the error. |
| The script stops with a `requests` error on `volume_xml` | The volume address is wrong or not public. | Open the volume in Viking and copy the address under **Selected URL:**. |
| A link you fixed is still listed | The change did not save, or the script read the volume first. | Run it again; if it stays, see [Find which of your edits did not save](find-which-of-your-edits-did-not-save.md). |

<!-- media wanted: RC1 location 1319395 (Ribbon Synapse 23231, sections 265-266) and its partner 23233 on sections
271-272, the sections between shown in a row, annotated and plain; lets the reader judge one contact or two. -->
