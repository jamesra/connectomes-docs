---
page-kind: how-to
sources:
  - "Viking:Servers/AnnotationDatabase/dbo/Tables/PermittedStructureLink.sql (SourceTypeID, TargetTypeID, Bidirectional per volume database)"
  - "Viking:Servers/GrpcAnnotationService/Services/StructureService.cs (ThrowIfLinksNotPermittedAsync: a permitted row allows source type to target type, and the reverse too when Bidirectional; only the gRPC server checks)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/View/StructureLink_ContextMenuView.cs (Flip Direction only on one-way links; Bidirectional checked when two-way)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs (F12 goto location; GoToLocation clears LastEditedAnnotationID)"
  - "Viking-Net4.8:Servers/AnnotationService/AnnotationService/Service/Types/StructureLinkExtensions.cs (Sync sets Username)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/$metadata (StructureType SourceOfLinks/TargetOfLinks are PermittedStructureLink; StructureLink Source, Target, Bidirectional)"
  - "RC1, RC2, RPC1, RPC2 OData:StructureTypes?$expand=SourceOfLinks (no stored link rules on any, 2026-12-07)"
  - "RC1 OData:StructureLinks?$apply=groupby((Source/TypeID,Target/TypeID,Bidirectional),aggregate($count as N)) (script run on cells 516 and 173, 2026-12-07)"
---

# Find synapse halves whose link points the wrong way

A read-only script that lists, for every cell you traced, the {term}`structure link`s whose direction disagrees with
how the volume links that pair of types, and how to fix each one in Viking.

A structure link joins two {term}`child structure`s on two cells, and its direction is the direction of the signal:
from the presynaptic half (source) to the postsynaptic half (target). Contacts without a direction, such as gap
junctions, are linked both ways ([Annotation conventions](../explanation/annotation-conventions.md#links)). Network
exports, partner counts and motif searches read the direction as data, so a link that points the wrong way reverses
a connection in every analysis, and nothing in Viking's view shows it: the line between the halves looks the same
either way. For one cell with RC1's type names, see the script in
[Find and fix common tracing mistakes](find-and-fix-common-tracing-mistakes.md); this page checks all your cells and
takes the rules from the volume itself.

## Where the direction rules come from

Which types are presynaptic, postsynaptic or two-way is decided by each volume's type list, not by Viking
([Read a volume's structure types before you start](read-a-volumes-structure-types-before-you-start.md)). The script
reads them from two places:

1. **The volume's stored link rules** (the **Link Rules** tab in **F7**): pairs of types that may link, source to
   target, or either way. When a volume stores any, a one-way link whose pair is stored only the other way round is
   reported as backwards. On the volumes in use none are stored (RC1, RC2, RPC1 and RPC2 checked 2026-12-07), and
   Viking does not check new links against them
   ({ref}`Structure types and links, "Which types may link" <which-types-may-link>`).
2. **How the volume's annotators link each pair of types.** For every pair, the script counts the links one way, the
   other way and two-way across the whole volume. When one of these holds at least `min_share` of at least
   `min_links` links, it is taken as the volume's rule for that pair, and your links that differ are listed.

Neither is biology. A listed link is a question to answer by looking at the tissue, not proof of a mistake.

## Run the script

The script reads the volume's public {term}`OData` service. It needs no account and no Viking, and it changes
nothing.

1. Install the one package it needs:

   % check: run
   ```console
   python -m pip install requests
   ```

2. Start `python` and paste the script. Set `cells` to your cells, or set it to `[]` and `me` to your user name
   exactly as Viking shows it under **Last Editor**. For another volume, change `RC1` in `odata`.

   % check: run
   ```python
   import requests
   from collections import Counter

   odata = "https://websvc.codepharm.net/RC1/OData"
   me = "your user name"
   cells = [516, 173]  # your cells; or [] to find them by `me`
   min_mine = 5        # a cell counts as yours when you last saved at least this many of its locations
   min_links = 20      # judge a pair of types only when the volume has at least this many links between them
   min_share = 0.90    # ... and at least this share of them agree on one way of linking

   def fetch(url, params=None):
       """One GET. On an error, say so without the URL: the query can hold your user name."""
       try:
           r = requests.get(url, params=params, timeout=300)
           r.raise_for_status()
           return r.json()
       except requests.RequestException as e:
           why = f"HTTP {e.response.status_code}" if e.response is not None else type(e).__name__
           raise RuntimeError(f"OData query failed ({why}); check odata and me, or try again later") from None

   def get_all(url, **params):
       rows = []
       while url:
           page = fetch(url, params)
           rows += page["value"]
           url, params = page.get("@odata.nextLink"), None
       return rows

   types = {t["ID"]: t["Name"].strip() for t in get_all(f"{odata}/StructureTypes", **{"$select": "ID,Name"})}

   # 1. The volume's stored link rules, if it has any: (source type, target type) pairs allowed
   rules = set()
   for t in get_all(f"{odata}/StructureTypes", **{"$select": "ID", "$expand": "SourceOfLinks"}):
       for p in t["SourceOfLinks"]:
           rules.add((p["SourceTypeID"], p["TargetTypeID"]))
           if p["Bidirectional"]:
               rules.add((p["TargetTypeID"], p["SourceTypeID"]))
   print(f"link rules stored for this volume: {len(rules)}")

   # 2. How the volume's annotators link each pair of types: one-way each way, or two-way
   usage = Counter()
   for g in get_all(f"{odata}/StructureLinks", **{
           "$apply": "groupby((Source/TypeID,Target/TypeID,Bidirectional),aggregate($count as N))"}):
       s, t = g["Source"]["TypeID"], g["Target"]["TypeID"]
       usage[(s, t, "two-way" if g["Bidirectional"] else "one-way")] += g["N"]

   def usual(s, t):
       """The way this volume links types s and t, if one way clearly wins: a (source, target, kind) key."""
       ways = {(s, t, "one-way"): usage[(s, t, "one-way")],
               (s, t, "two-way"): usage[(s, t, "two-way")] + (usage[(t, s, "two-way")] if s != t else 0)}
       if s != t:
           ways[(t, s, "one-way")] = usage[(t, s, "one-way")]
       total = sum(ways.values())
       best = max(ways, key=ways.get)
       if total >= min_links and ways[best] >= min_share * total:
           return best, ways[best], total
       return None, 0, total

   # 3. Your cells
   if not cells:
       mine = get_all(f"{odata}/Locations", **{"$filter": f"Username eq '{me}'",
                                              "$select": "ID", "$expand": "Parent($select=ID,ParentID)"})
       per_cell = Counter(l["Parent"]["ParentID"] or l["Parent"]["ID"] for l in mine)
       cells = sorted(c for c, n in per_cell.items() if n >= min_mine)
   print(f"cells: {len(cells)}")

   # 4. Every structure link that touches one of their child structures
   links = {}
   for i in range(0, len(cells), 50):
       ids = ",".join(str(c) for c in cells[i:i + 50])
       for k in get_all(f"{odata}/StructureLinks", **{
               "$filter": f"Source/ParentID in ({ids}) or Target/ParentID in ({ids})",
               "$select": "SourceID,TargetID,Bidirectional",
               "$expand": "Source($select=TypeID,ParentID;$expand=Locations($select=ID,Z;$orderby=Z;$top=1)),"
                          "Target($select=TypeID,ParentID)"}):
           links[(k["SourceID"], k["TargetID"])] = k
   print(f"links checked: {len(links)}")

   # 5. Each link that goes against the stored rules or against the volume's usual way
   for k in sorted(links.values(), key=lambda k: (k["Source"]["ParentID"], k["SourceID"])):
       s, t = k["Source"]["TypeID"], k["Target"]["TypeID"]
       kind = "two-way" if k["Bidirectional"] else "one-way"
       problem = None
       if rules and not k["Bidirectional"] and (s, t) not in rules:
           problem = "backwards (rules)" if (t, s) in rules else "pair not in rules"
       else:
           way, n, total = usual(s, t)
           if way and way != (s, t, kind):
               if way[2] == "two-way":
                   problem = "one-way, usually two-way"
               elif kind == "two-way":
                   problem = "two-way, usually one-way"
               else:
                   problem = "backwards"
               problem += f" ({n}/{total})"
       if problem:
           src = f"{types.get(s, s)} {k['SourceID']} (cell {k['Source']['ParentID']})"
           tgt = f"{types.get(t, t)} {k['TargetID']} (cell {k['Target']['ParentID']})"
           go = k["Source"]["Locations"][0]["ID"] if k["Source"]["Locations"] else "-"
           print(f"\n{problem}:\n    {src} -> {tgt}\n    go to location {go}")
   ```

It takes seconds for a few dozen cells.

Example on RC1 with `cells = [516, 173]`, checked 2026-12-07 (the start of the output):

```text
link rules stored for this volume: 0
cells: 2
links checked: 257

one-way, usually two-way (3308/3345):
    Adherens 20426 (cell 181) -> Adherens 20427 (cell 173)
    go to location 348740
...
backwards (12106/12136):
    Postsynapse 39297 (cell 516) -> Conventional 39296 (cell 9260)
    go to location 589661
...
backwards (362/366):
    Glial Adjacency 197815 (cell 197814) -> Conventional 197811 (cell 516)
    go to location 1568826
```

The type names are RC1's; on another volume the script uses that volume's own names and its own counts.

### Read the output

- **link rules stored**: `0` means every judgement below comes from the volume's usage.
- **The problem line**: what disagrees, and the evidence. `backwards (12106/12136)` says the volume links these two
  types the other way round in 12106 of its 12136 links between them.
  - `backwards`: a one-way link whose source and target are swapped.
  - `one-way, usually two-way`: a one-way link between types the volume links both ways, such as two gap junction
    halves.
  - `two-way, usually one-way`: a two-way link between types the volume links one way, such as a presynaptic and a
    postsynaptic half.
  - `backwards (rules)` and `pair not in rules`: only on a volume that stores link rules.
- **The link**: source half, then target half, each with its cell.
- **go to location**: a location of the source half, on its lowest section, for **F12**.

Pairs with fewer than `min_links` links, or no clear majority, are not judged. Lower `min_share` to see more
disagreements; raise it to see only the clearest.

## Decide and fix each link

1. In Viking, press **F12**, type the location number and press **Enter**. Viking centres on the source half.
2. Look at both halves on this section and the ones above and below (**=**, **-**). Decide which side releases:
   vesicles clustered at the membrane, a ribbon, a presynaptic density
   ([Recognise structures in the tissue](../explanation/recognise-structures.md)).
3. Right double-click the link line between the two halves (a middle double-click does the same), and fix it:

   | What you find | Fix |
   | --- | --- |
   | The source half is postsynaptic (`backwards`) | **Flip Direction**. |
   | A contact without a direction, linked one way | Click **Bidirectional**. |
   | A synapse linked both ways | Click **Bidirectional** to clear it; then **Flip Direction** if it now points the wrong way. |
   | A half has the wrong type, for example a presynaptic structure where the tissue shows a postsynaptic density | Replace the half: [Fix a synapse half on the wrong cell or of the wrong type](fix-a-synapse-half-on-the-wrong-cell-or-type.md). |
   | The link is right: the tissue shows what is linked | Nothing. Write a note on one half saying why, so the next check needn't look again ([Label, tag and add notes](label-tag-and-note-a-structure.md)). |
   | You can't tell | Tag the half `Questionable` or write a note ([Unknown, Questionable or a note](use-unknown-structure-the-questionable-tag-or-a-note.md)). |

4. Run the script again when you are done: the links you fixed are gone from the list.

**Flip Direction** and **Bidirectional** delete the link and draw it again, so you become the link's last editor.
You may fix a link another annotator drew when you are sure which side is presynaptic
([Move or delete an annotation another annotator made](move-or-delete-an-annotation-another-annotator-made.md)).
After the jump with **F12**, **Enter** places nothing until you click a location: the jump clears the location Viking
links new locations from.

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| The link's menu has no **Flip Direction** | The link is two-way; only a one-way link can be flipped. | Click **Bidirectional** first. |
| A dialog titled **Link deleted, not re-created** after **Flip Direction** or **Bidirectional** | The delete worked; drawing the link again failed. | Draw the link again ([Trace a cell and its connections](trace-a-cell-and-its-connections.md)). |
| `cells: 0` | `me` is not your user name as stored, or every location of yours was saved since by someone else (a reviewer, or an operator's remap, which makes the operator the **Last Editor**). | Copy the name from **Last Editor**, or set `cells` by hand. |
| A link you flipped is still listed | The change was saved after the query, or did not save. | Run the script again; if it stays, see [Find which of your edits did not save](find-which-of-your-edits-did-not-save.md). |
| A type pair you know is directional is never judged | Fewer than `min_links` links between those types, or no clear majority on this volume. | Lower `min_links`, or ask whoever leads the annotation of the volume which way the pair links. |
| The script stops with `RuntimeError: OData query failed (HTTP <code>)` or `KeyError: 'value'` | The OData service answered with an error, for example a wrong volume name, or a user name with a `'` in it. | Open the `odata` URL with `/Structures?$top=1` in a browser and read the error; write a `'` in `me` as `''`. |
