---
page-kind: how-to
sources:
  - "Viking:Servers/ConnectomeODataV4/Controllers/StructuresController.cs (Children, Locations, SourceOfLinks, TargetOfLinks; nested $expand)"
  - "Viking-Net4.8:Servers/SQL/DatabaseCreateUpdate/CreateUpdateDatabase.sql (StructureLink source_target_unique: one link per source and target; MergeStructures, DBVersion 66: moves locations and links, deletes links between the two)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/MergeStructuresForm.cs (Merge error dialog, same-type check, SharedLinkPartners message from commit 4296fc666, 1.2.157)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/ServerErrorText.cs (Server's reason line)"
  - "Viking-Net4.8:Servers/AnnotationService/AnnotationService/AnnotateService.cs (Merge demands Review)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Location_ViewModelBase.cs (Delete on a line; a half with no line left is removed)"
  - "Viking-Net4.8:Clients/WebAnnotationModel/Store/StructureStore.cs (CheckForOrphan)"
  - "Viking:AnnotationVizLibODataClient/ODataNeuronFactory.cs (one edge per source cell, target cell and source child type; a link per entry)"
  - "connectomes-docs:source/reference/viking/client/VikingUsage_MarshakLab2014.pdf (page 16: discs on alternating sections)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Children of cells 595, 180 and 471 with Locations and links; Structures 40654, 125090, 125188, 125190, 18380, 3171, 3172; 2026-12-06)"
  - viking-net48:Clients/Viking/WebAnnotation/UI/AnnotationMenu.cs at 1a5191e21
---

# Find and clean up duplicate synapse halves

How to list the places where one synapse may be annotated twice on a cell, decide in Viking which ones are real, and
remove or merge the extra half.

A synapse should have one presynaptic half, one postsynaptic half on each partner, and one {term}`structure link`
from the presynaptic half to each partner half; each half is one {term}`structure` with one line per section
([Trace a synapse that spans several sections](trace-a-synapse-that-spans-several-sections.md)). A duplicate breaks
that in one of these ways:

- **Two presynaptic halves on one release site.** Both are linked to the same partners, so each partner gets two
  connections from one ribbon.
- **Two postsynaptic halves on one partner**, both linked from the same presynaptic half: the partner's density drawn
  twice, or drawn as two structures on different sections.
- **A half drawn twice and linked once.** The extra half sits on the same density with no link.

Why it matters: a network export makes one entry per structure link
([Network export fields](../reference/network-export-fields.md)), so a duplicate counts a connection twice. A
synapse's size is the sum of its lines over its sections
([Measure synapse size and position](measure-synapse-size-and-position.md)), so a half drawn twice is counted twice,
and a half split into two structures is measured as two small synapses.

Not every pair the script lists is a mistake. A bipolar cell terminal can hold several ribbons a few hundred
nanometres apart, all facing one long postsynaptic density; each ribbon is its own release site. Decide in the tissue.

## List the candidates for one cell

The script reads one cell's synapse halves, their partners and their sections from the volume's public OData service.
It needs no account and changes nothing.

1. Install the one package it needs:

   % check: run
   ```console
   python -m pip install requests
   ```

2. Start `python` and paste the script. Set `cell` to your cell; for another volume, change `RC1` in `odata`.

   % check: run
   ```python
   import requests
   from collections import defaultdict

   odata = "https://websvc.codepharm.net/RC1/OData"
   cell = 595
   near_nm = 300  # an unlinked half this close to another of its type is listed

   def get(path, **params):
       return requests.get(f"{odata}/{path}", params=params, timeout=300).json()["value"]

   nm_per_px = requests.get(f"{odata}/Scale()", timeout=60).json()["X"]["Value"]
   types = {t["ID"]: t["Name"].strip() for t in get("StructureTypes", **{"$select": "ID,Name"})}
   # RC1's synapse-half type names; list your volume's own
   presynaptic = {"Ribbon Synapse", "Conventional", "BC Conventional Synapse", "Cistern Pre", "Plaque-like Pre"}
   postsynaptic = {"Postsynapse", "Cistern Post", "Plaque-like Post"}
   locations = "Locations($select=ID,Z,VolumeX,VolumeY)"

   half = {}                                       # structure -> (type, cell)
   lines = defaultdict(lambda: defaultdict(list))  # structure -> section -> [(location, x, y)]
   links = set()                                   # (source, target)

   def add_lines(structure):
       for l in structure["Locations"]:
           lines[structure["ID"]][int(l["Z"])].append((l["ID"], l["VolumeX"], l["VolumeY"]))

   for c in get(f"Structures({cell})/Children", **{"$select": "ID,TypeID", "$expand": locations + ","
                "SourceOfLinks($select=TargetID;$expand=Target($select=TypeID,ParentID)),"
                "TargetOfLinks($select=SourceID;$expand=Source($select=TypeID,ParentID))"}):
       half[c["ID"]] = (types[c["TypeID"]], cell)
       add_lines(c)
       for l in c["SourceOfLinks"]:
           half[l["TargetID"]] = (types[l["Target"]["TypeID"]], l["Target"]["ParentID"])
           links.add((c["ID"], l["TargetID"]))
       for l in c["TargetOfLinks"]:
           half[l["SourceID"]] = (types[l["Source"]["TypeID"]], l["Source"]["ParentID"])
           links.add((l["SourceID"], c["ID"]))

   others = sorted(set(half) - set(lines))  # partner halves on other cells
   for i in range(0, len(others), 100):
       ids = ",".join(map(str, others[i:i + 100]))
       for s in get("Structures", **{"$filter": f"ID in ({ids})", "$select": "ID", "$expand": locations}):
           add_lines(s)

   def compare(a, b):
       """Sections in common, closest distance in nm on them, and a location to go to."""
       shared = sorted(set(lines[a]) & set(lines[b]))
       pairs = [(((xa - xb) ** 2 + (ya - yb) ** 2) ** 0.5 * nm_per_px, la)
                for z in shared for la, xa, ya in lines[a][z] for lb, xb, yb in lines[b][z]]
       first = [l[0][0] for z, l in sorted(lines[a].items())]
       gap, go = min(pairs) if pairs else (None, first[0] if first else None)
       return shared, gap, go

   seen = defaultdict(list)  # (half, half) -> the partner halves both are linked to
   to_cell, from_cell = defaultdict(set), defaultdict(set)
   for s, t in links:
       if half[s][0] in presynaptic and half[t][0] in postsynaptic:
           to_cell[s, half[t][1]].add(t)    # one presynaptic half -> halves on one partner cell
           from_cell[t, half[s][1]].add(s)  # one postsynaptic half <- halves of one presynaptic cell
   for groups in (to_cell, from_cell):
       for (partner, _), members in groups.items():
           members = sorted(members)
           for i, a in enumerate(members):
               for b in members[i + 1:]:
                   seen[a, b].append(partner)

   linked = {s for s, _ in links} | {t for _, t in links}
   mine = sorted(s for s in lines if half[s][1] == cell and half[s][0] in presynaptic | postsynaptic)
   for i, a in enumerate(mine):
       for b in mine[i + 1:]:
           if half[a][0] == half[b][0] and (a, b) not in seen and not (a in linked and b in linked):
               shared, gap, _ = compare(a, b)
               if shared and gap <= near_nm:
                   seen[a, b] = []

   for (a, b), partners in sorted(seen.items()):
       shared, gap, go = compare(a, b)
       why = f"both linked to {', '.join(map(str, sorted(partners)))}" if partners else "close, one has no link"
       print(f"{half[a][0]} {a} and {b}: {why}")
       for s in (a, b):
           print(f"    {s} on cell {half[s][1]}: sections {sorted(lines[s])}")
       where = f"both on {shared}, {gap:.0f} nm apart" if shared else "no section in common"
       print(f"    {where}; go to location {go}")
   print(f"{len(mine)} synapse halves of cell {cell} checked")
   ```

Each candidate is a pair of halves of one type, why it is listed, the sections of each, and either the sections they
share with the distance between their lines' centres or `no section in common`. Press **F12** (**Go to Location ID**)
and enter the location number to look at it.

For RC1 cell 595 (`CBb4`) it prints, among others (checked 2026-12-06):

```text
Ribbon Synapse 40654 and 125090: both linked to 167259, 167260, 167262
    40654 on cell 595: sections [248]
    125090 on cell 595: sections [248]
    both on [248], 133 nm apart; go to location 603491
...
Ribbon Synapse 125188 and 125190: both linked to 167789, 168133
    125188 on cell 595: sections [248, 249]
    125190 on cell 595: sections [250, 251]
    no section in common; go to location 1267256
```

% check: odata Locations(603491)
```json
{"ID": 603491, "ParentID": 40654, "Z": 248}
```

To check the cell on the other side, run the script again with the partner cell's number. For RC1 rod bipolar cell
471 (`RodBC`) it prints one pair on the partner's side, two postsynaptic halves on AII amacrine cell 476 from one
ribbon:

```text
Postsynapse 3171 and 3172: both linked to 18380
    3171 on cell 476: sections [272]
    3172 on cell 476: sections [274]
    no section in common; go to location 41737
```

Older RC1 tracing placed a circle on every other section
([Annotation conventions](../explanation/annotation-conventions.md)), so
one density may be two structures two sections apart, as 3171 and 3172 may be.

## Decide what each pair is

Go to the location and step through every section the two halves cover with **+** and **-**. What each half marks
is in [Recognise structures in the tissue](../explanation/recognise-structures.md).

| What you see | What it is | What to do |
| --- | --- | --- |
| One ribbon (or one vesicle cluster), and both presynaptic lines lie on it | One release site drawn twice | [Remove the extra half](#remove-an-extra-half), or [merge](#merge-two-halves-of-one-synapse) if it covers sections the other lacks |
| One ribbon that runs on from one half's sections into the other's (`no section in common`) | One synapse split into two structures | [Merge](#merge-two-halves-of-one-synapse) |
| Two ribbons, each with its own ring of vesicles | Two release sites | Keep both |
| One continuous density on the partner, under two postsynaptic halves | The partner's half drawn twice or split | Remove or merge the extra postsynaptic half |
| Two separate processes of the partner cell, each facing the release site | Two contacts with one cell | Keep both |
| A half with no link on the same density as a linked half of its type (`close, one has no link`) | Drawn twice, linked once | [Remove the extra half](#remove-an-extra-half) |
| A half with no link on a different density | An unfinished synapse | Finish it ([Start a partner cell from an unlinked synapse half](start-a-partner-cell-from-an-unlinked-synapse-half.md)) |

If you cannot tell, leave both, tag the cell **Needs Work** and write the two numbers and your question in its notes
([Work alongside other annotators](work-alongside-other-annotators.md)). Whether your project draws two ribbons at one
active zone as one half or two is a convention: ask your lab lead
([Trace a dyad or triad](trace-a-dyad-or-triad.md)).

(remove-an-extra-half)=
## Remove an extra half

Use this when the extra half covers no section and has no partner that the half you keep lacks.

1. Choose the half to keep: the one with more sections and links, or the number used in notes or a paper.
2. Check the extra half: run the script in
   [Trace a synapse that spans several sections](trace-a-synapse-that-spans-several-sections.md), "Check the sections
   of a synapse", with `synapse` set to it, and again for the half you keep. Every section and partner of the extra
   half must also be on the kept half. If not, merge instead.
3. Copy any tags and notes you need from the extra half's **Properties**.
4. Delete the extra half from the cell's **Child Structures** tab
   ([Fix a synapse half on the wrong cell or of the wrong type](fix-a-synapse-half-on-the-wrong-cell-or-type.md),
   "Delete the old half"). Its lines and links go with it.

(merge-two-halves-of-one-synapse)=
## Merge two halves of one synapse

Merging needs **Review** rights on the volume and cannot be undone with **Ctrl+Z**. Without them, write both numbers
and "merge" in the cell's notes, tag it **Needs Work** and ask a reviewer.

1. **Delete the links the two halves share.** A pair of structures can have only one link, so the merge fails if the
   extra half is linked to a partner the kept half is also linked to. For each partner the script lists after
   `both linked to`, right double-click the link line between the extra half and that partner and choose **Delete**.
   Keep the kept half's link.
2. Choose **Annotation > Merge Structures**. Enter the half you keep as **Keep Structure ID:** and the extra half as
   **Merge Structure ID:**, and click **Merge**
   ([Fix a cell traced into its neighbour, or join two pieces](split-or-merge-a-cell.md#merge-cells)). Its lines and
   its other links move to the kept half; its notes are appended to the kept half's notes.
3. **Leave one line per section.** On each section where both halves had a line, the kept half now has two. Right
   double-click the one that fits the density worse and choose **Delete**.
4. **Join the sections.** If the two halves covered different sections, link the last line of one to the first line
   of the other on the next section, as you link a cell's locations
   ([Trace a cell and its connections](trace-a-cell-and-its-connections.md), "Link locations").
5. **Check** the kept half with the "Check the sections of a synapse" script: one line per section, every partner
   once, each link `one-way` from the presynaptic half.

For two postsynaptic halves on one partner (3171 and 3172 above), it is the same: in step 1 delete the link from the
presynaptic half (18380) to the extra postsynaptic half, then merge the extra postsynaptic half into the kept one.

## Check the cell again

Run the script again for the cell. A pair you decided to keep stays on the list; note it in the cell's notes so the
next reviewer does not look again ([Review a finished cell](review-a-finished-cell.md)).

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| **Merge Structures**: `Structures #{KeepID} and #{MergeID} are both linked to #{ID}, .... The server cannot merge them while #{MergeID} has its own copy of those links. Delete #{MergeID}'s link to each of them, then merge again.` | Both halves are still linked to the same partners, and the database allows one link per pair. Viking checks this before it asks the server. | Delete the merged half's link to each partner it names (step 1), then merge again. |
| **Merge error**: `The server did not merge structure #{MergeID} into #{KeepID}.`, right after you click **Merge** | Most often the shared links above. <!-- not checked: the server's reason text for this case --> Without Review rights it fails the same way. | Delete the shared links (step 1), then merge again. If none is left, ask a reviewer. |
| `Merged structures must have the same type. Merged {type} is not a {type}` in **Merge Structures** | The two halves are of different types, for example a Ribbon Synapse and a BC Conventional Synapse. | Decide which type is right ([Choose the type of a synapse without a ribbon](choose-the-type-of-a-synapse-without-a-ribbon.md)), replace the wrong one, then remove it ([Fix a synapse half on the wrong cell or of the wrong type](fix-a-synapse-half-on-the-wrong-cell-or-type.md)). |
| **Delete structure**: `... was last edited by {user}. Deleting a structure that is not yours needs Review access to this volume; ask a reviewer of this volume to delete it.` | The extra half is someone else's. | Ask a reviewer, with the numbers in the cell's notes. |
| The script lists many ribbon pairs `both linked to` one postsynaptic half, on sections near each other | A terminal with several ribbons along one long density. | Look at each pair; two ribbons are two release sites. |
| After the merge the half shows two lines on one section | Step 3 not done. | Delete the worse line. |
| The script stops with `KeyError: 'value'` | The OData service answered with an error, for example a wrong volume name or cell number. | Open `<odata>/Structures(<cell>)` in a browser and read the error. |

<!-- media wanted: RC1 section 248 at location 603491: ribbons 40654 and 125090 of cell 595 and their three
postsynaptic halves, annotated and plain, structure-gallery style; lets the reader judge one ribbon or two. -->
