---
page-kind: how-to
sources:
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml (Annotate Unknown Structure: TypeID 244, OpenCurve, key U; Toggle Questionable Tag: a location tag, Shift+Q)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/StructureGeneralPage.Designer.cs (Type: read-only, so a half is retyped by replacing it)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs (Del hides the annotation under the mouse for a while, Insert brings it back; F12 and Ctrl+G clear the last edited location, Backspace returns to it)"
  - "Viking:AnnotationVizLibODataClient/ODataNeuronFactory.cs (the network export keeps an Unknown link as an edge of type Unknown)"
  - "connectomes-docs:media/scripts/connectivity_matrix.py (counts ribbon, conventional and BC conventional synapses; leaves Unknown out)"
  - "connectomes-docs:source/how-to/use-unknown-structure-the-questionable-tag-or-a-note.md (when to place an Unknown; finding them in Viking; linked, not repeated)"
  - "connectomes-docs:source/how-to/fix-a-synapse-half-on-the-wrong-cell-or-type.md (replace a half of the wrong type; delete a half from Child Structures; linked)"
  - "connectomes-docs:source/reference/structure-types-and-links.md (Unknown pairs linked both ways and one way; Unknown linked to typed halves)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (StructureTypes with ParentID; Structures of type 244 with Notes, SourceOfLinks and TargetOfLinks expanded to the partner's TypeID and ParentID; Locations of type 244 by ParentID and Z; Structures(55926), (55927); script run 2026-12-07)"
---

(settle-unknown-structures)=
# Settle a volume's Unknown structures

How to list every **Unknown** structure on a volume, decide each contact from the tissue, then retype it, delete it
or confirm it as Unknown, and leave the outcome in the notes.

An {term}`Unknown structure` is a contact its tracer could not type: two cells touch, something sits at the membrane, but it
was not clearly a synapse, a gap junction or an adherens junction. That is the right record while the doubt lasts
([Unknown, Questionable or a note](use-unknown-structure-the-questionable-tag-or-a-note.md)). But an Unknown contact
is in no synapse count: the network export keeps it as an edge of type `Unknown`, and the connectivity analyses leave
it out. A contact that someone could type, or already typed in a note, is missing from every circuit until the record
says so. This page is for whoever works through all of them on a volume: a reviewer, a lead, or an annotator
cleaning up.

Which types your volume has, and what each is for, is the volume's own convention
([Read a volume's structure types before you start](read-a-volumes-structure-types-before-you-start.md)). RC1's
numbers below are examples.

Reading the list needs no account. Placing and deleting halves needs Annotate rights; deleting someone else's half
needs Review rights.

## 1. List the Unknown structures

The script reads the volume's public {term}`OData` service and changes nothing. It prints one line per contact: a
linked pair once, or a half with no partner. For each it gives the half, its cell, the partner and the partner's
type and cell, the link's direction, the sections the contact spans, a location number to jump to, and how long the
notes on each half are. It never prints the notes themselves: it only says whether a note names one of the volume's
contact types, and whether it uses the word "confirm".

It sorts the contacts into groups, the likeliest to be settled quickly first, and writes every line to
`unknown.csv` for you to work through.

1. Install the one package it needs:

   % check: run
   ```console
   python -m pip install requests
   ```

2. Start `python` in the folder where you want the list, and paste the script. For another volume, change `RC1` in
   `odata`, set `unknown_name` to the name of its type for untyped contacts, and `cell_types` to the numbers of the
   types that are cells there. To take only some cells, set `cells`.

   % check: run
   ```python
   import csv
   import re
   import requests

   odata = "https://websvc.codepharm.net/RC1/OData"
   unknown_name = "Unknown"  # the name of the type for contacts nobody could type on your volume
   cell_types = [1]          # the structure types that are cells on your volume (RC1: 1, Cell)
   cells = []                # only Unknown halves on these cells, or their partners; [] for the whole volume
   show = 10                 # lines to print in each group; every line goes to the file

   def get_all(path, **params):
       rows, url = [], f"{odata}/{path}"
       while url:
           page = requests.get(url, params=params, timeout=300).json()
           rows += page["value"]
           url, params = page.get("@odata.nextLink"), None
       return rows

   types = {t["ID"]: t for t in get_all("StructureTypes", **{"$select": "ID,Name,ParentID"})}
   name = {i: t["Name"].strip() for i, t in types.items()}
   unknown = [i for i in types if name[i] == unknown_name]
   # the names a note may use to say what the contact is: the types that sit on a cell, except Unknown
   contact_types = sorted({name[i] for i, t in types.items() if t["ParentID"] in cell_types} - {unknown_name},
                          key=len, reverse=True)

   def types_named(text):
       """The contact type names a note mentions, longest first, without names inside a longer one."""
       found = []
       for n in contact_types:
           if re.search(rf"\b{re.escape(n)}\b", text, re.IGNORECASE) and not any(n.lower() in f.lower() for f in found):
               found.append(n)
       return found

   # 1. Every Unknown half, its partners, and the sections of its lines
   LINK = "($select=ID,TypeID,ParentID)"
   halves = get_all("Structures", **{
       "$filter": " or ".join(f"TypeID eq {t}" for t in unknown),
       "$select": "ID,ParentID,Notes",
       "$expand": f"SourceOfLinks($select=TargetID,Bidirectional;$expand=Target{LINK}),"
                  f"TargetOfLinks($select=SourceID,Bidirectional;$expand=Source{LINK})"})
   sections, first = {}, {}
   for l in get_all("Locations", **{"$filter": " or ".join(f"Parent/TypeID eq {t}" for t in unknown),
                                    "$select": "ID,ParentID,Z"}):
       sections.setdefault(l["ParentID"], set()).add(l["Z"])
       first[l["ParentID"]] = min(first.get(l["ParentID"], l["ID"]), l["ID"])
   by_id = {h["ID"]: h for h in halves}

   def span(ids):
       zs = sorted(set().union(*(sections.get(i, set()) for i in ids)))
       return f"{zs[0]:g}" if len(zs) == 1 else f"{zs[0]:g}-{zs[-1]:g}" if zs else "none"

   def note_of(h):
       """How long a half's note is and what it names; never the note itself."""
       text = (h["Notes"] or "").strip() if h else ""
       if not text:
           return ""
       named = types_named(text)
       return (f"{len(text)} characters" + (f", names {' and '.join(named)}" if named else "")
               + (", says confirmed" if re.search(r"\bconfirm", text, re.IGNORECASE) else ""))

   # 2. One line per contact: a linked pair once, or a half with no partner
   rows, seen = [], set()
   for h in halves:
       links = [(k["Target"], "to", k["Bidirectional"]) for k in h["SourceOfLinks"]] + \
               [(k["Source"], "from", k["Bidirectional"]) for k in h["TargetOfLinks"]]
       for p, way, both in links or [(None, "", False)]:
           key = frozenset((h["ID"], p["ID"])) if p else frozenset((h["ID"],))
           if key in seen:
               continue
           seen.add(key)
           partner = by_id.get(p["ID"]) if p else None
           notes = [f"{who}: {n}" for who, n in (("half", note_of(h)), ("partner", note_of(partner))) if n]
           if any("names" in n for n in notes):
               group = "a note names a type"
           elif p is None:
               group = "no partner"
           elif p["TypeID"] not in unknown:
               group = "partner has a type"
           elif p["ParentID"] == h["ParentID"]:
               group = "both on one cell"
           else:
               group = "Unknown pair"
           rows.append({
               "group": group, "half": h["ID"], "cell": h["ParentID"], "location": first.get(h["ID"], ""),
               "partner": p["ID"] if p else "", "partner_type": name.get(p["TypeID"], p["TypeID"]) if p else "",
               "partner_cell": p["ParentID"] if p else "",
               "link": "" if p is None else "two-way" if both else f"one-way {way} the partner",
               "sections": span([h["ID"]] + ([p["ID"]] if p else [])),
               "links_of_half": len(h["SourceOfLinks"]) + len(h["TargetOfLinks"]),
               "notes": "; ".join(notes) or "none", "outcome": ""})
   if cells:
       rows = [r for r in rows if r["cell"] in cells or r["partner_cell"] in cells]

   # 3. Print each group, and write the work list
   order = ["a note names a type", "partner has a type", "both on one cell", "Unknown pair", "no partner"]
   print(f"Unknown halves: {len(halves)}; contacts listed: {len(rows)}")
   for g in order:
       group = [r for r in rows if r["group"] == g]
       print(f"\n{g}: {len(group)}")
       for r in group[:show]:
           print(f"  half {r['half']} on cell {r['cell']}"
                 + (f", {r['link']} {r['partner_type']} {r['partner']} on cell {r['partner_cell']}" if r["partner"] else "")
                 + f"; sections {r['sections']}; location {r['location']}"
                 + (f"; {r['links_of_half']} links" if r["links_of_half"] > 1 else "")
                 + (f"; notes on {r['notes']}" if r["notes"] != "none" else ""))
       if len(group) > show:
           print(f"  ... {len(group) - show} more in unknown.csv")
   with open("unknown.csv", "w", newline="", encoding="utf-8") as out:
       w = csv.DictWriter(out, fieldnames=list(rows[0]) if rows else ["group"])
       w.writeheader()
       w.writerows(rows)
   print("\nwork list: unknown.csv")
   ```

It takes a few seconds on RC1, which has thousands of Unknown halves.

Example on RC1, checked 2026-12-07 (shortened):

```text
Unknown halves: 6808; contacts listed: 4662

a note names a type: 3
  half 55926 on cell 7576, one-way from the partner Unknown 55927 on cell 176; sections 252-258; location 754799; notes on half: 134 characters, names BC Conventional Synapse, says confirmed; partner: 134 characters, names BC Conventional Synapse, says confirmed
  half 130412 on cell 5542; sections 152; location 1298989; notes on half: 13 characters, names Gap Junction
  half 133820 on cell 354; sections 192; location 1322314; notes on half: 67 characters, names Adherens

partner has a type: 11
  half 76585 on cell 76552, one-way from the partner BC Conventional Synapse 76559 on cell 5562; sections 240-243; location 918061
  half 98841 on cell 98838, one-way to the partner Postsynapse 47519 on cell 4569; sections 219; location 1085426
  ...

both on one cell: 18
  half 74070 on cell 74069, two-way Unknown 74072 on cell 74069; sections 262; location 906189
  ...

Unknown pair: 2147
  half 1258 on cell 170, two-way Unknown 89517 on cell 89516; sections 261-262; location 30260
  ...

no partner: 2483
  half 19293 on cell 6050; sections 233-235; location 333735
  ...

work list: unknown.csv
```

The numbers are RC1's on that day; your volume prints its own.

% check: odata Structures(55926)
```json
{"ID": 55926, "TypeID": 244, "ParentID": 7576}
```

### Read the output

| Group or part of a line | What it tells you | Where to look first |
| --- | --- | --- |
| `a note names a type` | A note on one of the halves names one of the volume's contact types. With `says confirmed`, someone may already have settled it. | Read the note (step 2), then the tissue. These are often the quickest to settle. |
| `partner has a type` | One side of the contact was typed (for example a postsynaptic half) and the other was left Unknown. | The typed side says what its tracer thought; check whether the Unknown side agrees. |
| `both on one cell` | Both halves sit on one cell. | A contact of a cell with itself is rare: a keyhole, two sister branches, or a half on the wrong cell. |
| `Unknown pair` | Two linked Unknown halves on two cells. | The contact itself. |
| `no partner` | A half with no link: the other cell's half was never placed. | Whether there is a contact at all, and which cell is across it. |
| `one-way` / `two-way` | The link's direction. | Nothing yet: an Unknown link says no direction of signal. Direction matters once you retype. |
| `sections 252-258` | The sections of both halves together. | Step through all of them and one beyond each end. |
| `location` | The half's first location. | Type it after **F12** to go there. |
| `2 links` | The half is linked to more than one partner. | One release site onto two partners (a dyad), or a wrong link. |
| `notes on half: ... characters` | The half carries a note of that length; the script never prints it. | Read it in Viking before you decide. |

The groups say where to start, not what the answer is. A note can name a type to say what the contact is *not*.

## 2. Decide each one from the tissue

Take one cell at a time, so that you read its notes once.

1. Read the notes: right double-click a line of the half, **Properties**, **Notes** tab. Do the same on the partner
   half and on both cells ([Label, tag and add notes](label-tag-and-note-a-structure.md)).
2. In Viking, press **F12**, type the location number and press **Enter**. Viking centres on the half.
3. Step through every section of the contact with **+** and **-**, one section at a time, and one section beyond each
   end. Don't use **Shift+Plus** for this: it skips ten sections. Where the Unknown line hides the membrane, point at
   it and press **Del**: that hides it for a while and deletes nothing; **Insert** over the spot brings it back.
4. Look for what tells the contact types apart: a vesicle cluster and a density across the cleft, a ribbon, the
   close, even apposition of a gap junction, the symmetric densities of an adherens junction
   ([Recognise structures in the tissue](../explanation/recognise-structures.md),
   [Judge a small structure](judge-a-small-structure-zoom-contrast-and-adjacent-sections.md)). The pages on
   telling look-alikes apart help most here, for example
   [Tell a conventional synapse from an oblique membrane cut or a fold](tell-a-conventional-synapse-from-an-oblique-membrane-cut-or-a-fold.md)
   and [Tell an oblique gap junction from an adherens junction](tell-an-oblique-gap-junction-from-an-adherens-junction.md).
5. Choose the outcome:

   | What you see | Outcome | Step 3 |
   | --- | --- | --- |
   | A contact you can now type: a synapse, a gap junction, an adherens junction, or another type your volume has | Retype | Replace both halves |
   | A note says the contact was settled (a recapture, a tilt series, an expert's view), and the tissue agrees | Retype | Replace both halves; cite the note |
   | One side is typed, and the tissue agrees with it | Retype | Replace the Unknown half to match |
   | No contact: an oblique membrane, a fold, a stain spot | Delete | Delete both halves |
   | A contact, but you can't type it either | Confirm | Keep it Unknown, link it if it has no partner, add what you checked |
   | A contact of a cell with itself | Check the cell | Self contacts (below) |

## 3. Retype, delete or confirm

After a jump (**F12**, **Ctrl+G**), [Where Enter and F3 continue from](../reference/viking/client/shortcuts.md#where-enter-and-f3-continue-from) says what **Enter**, **F3**, a click on empty tissue and **Backspace** do.

**Retype.** Viking can't change a saved structure's type, so you place new halves of the right type on the same
sections, link them, and delete the Unknown halves:
[Fix a synapse half on the wrong cell or of the wrong type](fix-a-synapse-half-on-the-wrong-cell-or-type.md),
"Replace a half of the wrong type". For a chemical synapse, link from the presynaptic half to the postsynaptic one;
for a gap junction or adherens junction, both ways
([Trace a cell and its connections](trace-a-cell-and-its-connections.md), "Annotate a synapse" and "Annotate a gap
junction"). When one side was already typed, link the new half to it and check the direction.

**Delete.** Delete each half from its cell's **Child Structures** tab, as on
[Fix a synapse half on the wrong cell or of the wrong type](fix-a-synapse-half-on-the-wrong-cell-or-type.md),
"Delete the old half". That deletes the half, its line on every section and its links.

**Confirm.** Keep both halves as Unknown. If a half has no partner, place the partner half with **U** on the other
cell and link the two ([Unknown, Questionable or a note](use-unknown-structure-the-questionable-tag-or-a-note.md),
"Mark an Unknown contact"); if the other cell is not traced yet, see
[Start a partner cell from an unlinked synapse half](start-a-partner-cell-from-an-unlinked-synapse-half.md). Then
write the note (step 4). A confirmed Unknown with a note tells the next reviewer that someone looked; one without
looks the same as one nobody checked.

**Self contacts.** A pair on one cell is either a real contact of the cell with itself or a half on the wrong cell.
Check it as on
[Audit a cell's self gap junctions: keyhole or annotation error](audit-a-cells-self-gap-junctions-keyhole-or-annotation-error.md);
a half on the wrong cell moves with **Change Parent...**
([Fix a synapse half on the wrong cell or of the wrong type](fix-a-synapse-half-on-the-wrong-cell-or-type.md)).

A half someone else placed is theirs to change unless you are sure
([Move or delete an annotation another annotator made](move-or-delete-an-annotation-another-annotator-made.md)).

## 4. Note the outcome

1. Right double-click a line of the half, **Properties**, **Notes** tab. For a retyped contact, write on the new
   half; for a deleted one, on the cell.
2. Add a line at the end; don't replace what is there. Write the old half's number, what you saw, what you did, the
   date and your name, for example:

   ```text
   Unknown <number> (sections <z1>-<z2>) settled 2026-12-07, <your name>: vesicle cluster and cleft density on
   <z1> to <z2>; replaced by <type> <new number>, linked to <partner number>.
   ```

   or `...: oblique membrane, no density on any section; both halves deleted.` or
   `...: dark density, no vesicles, gap too wide for a gap junction; still Unknown.`
3. Click **OK**.
4. Write the outcome in the `outcome` column of `unknown.csv` if you keep the list for others. The notes are what the
   next person reads.

## 5. Check the volume

Run the script again. A retyped or deleted pair is gone from the list. A confirmed one is still listed, with a
longer note; a half that had no partner moves from `no partner` to `Unknown pair`.

Analyses that read the volume pick up the changes at their next run: a retyped contact is counted from then on.

## Limits

- **Only the Unknown type is listed.** A contact typed as a guess, with a **Questionable** tag, is on
  [Settle a volume's Questionable locations](settle-a-volumes-questionable-locations.md). A doubt written only in a
  cell's notes is on
  [Unknown, Questionable or a note](use-unknown-structure-the-questionable-tag-or-a-note.md), "Notes".
- **The note check is by words.** `names` matches any of the volume's contact type names in the note, whatever the
  sentence says; `says confirmed` matches any word starting with "confirm". Read the note.
- **No date or author for the half.** Who placed it is not stored; **Last Editor** in Viking is only the last person to
  save it ([Read a cell's history](read-a-cells-history-who-changed-what-and-when.md)).

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| `Unknown halves: 0; contacts listed: 0` | The volume names its type for untyped contacts differently, or has none. | Read the type list in Viking's **Structure Types** tab, or [Read a volume's structure types before you start](read-a-volumes-structure-types-before-you-start.md), and set `unknown_name`. |
| The script stops with `KeyError: 'value'` | The OData service answered with an error, for example a wrong volume name in `odata`. | Open the `odata` URL with `/StructureTypes?$top=1` in a browser and read the error. |
| The new half has no partner in a network export | Its link was not drawn again after the replace. | Link it to the partner ([Trace a cell and its connections](trace-a-cell-and-its-connections.md)). |
| **Delete structure**: `... Deleting a structure that is not yours needs Review access to this volume; ask a reviewer of this volume to delete it.` | The Unknown half is someone else's. | Write in the cell's notes which half to delete and why, and ask a reviewer. |
| **U** draws nothing, or another type | Your keys differ, or the volume's key file binds another action. | [Keyboard shortcuts](../reference/viking/client/shortcuts.md); without a key, [Place a structure type that has no key](place-a-structure-type-that-has-no-key.md). |
| The half vanished when you pressed **Del**, but the script still lists it | **Del** only hides an annotation for a while. | Point at the spot and press **Insert**, or wait. Delete from the **Child Structures** tab (step 3). |
| A contact you retyped is still listed | The delete did not save, or the script read the volume first. | Run it again; if it stays, see [Find which of your edits did not save](find-which-of-your-edits-did-not-save.md). |
