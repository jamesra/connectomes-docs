---
page-kind: reference
sources:
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/StructureLink.cs"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/View/LocationLinkView.cs"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/View/LocationCircleView.cs"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/View/StructureLink_ContextMenuView.cs"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/LinkAnnotationsCommand.cs"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/LinkStructureToParentCommand.cs"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/ParentStructureRule.cs"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/CreateNewLinkedLocationCommand.cs"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/PlaceStructureCommand.cs"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Actions/Pen/PenInteractionLogExtensions.cs"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/ExceptionReport.cs"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs"
  - "Viking-Net4.8:Clients/WebAnnotationWPFControls/Forms/StructureTypeManagementForm.xaml"
  - "Viking-Net4.8:Servers/AnnotationService/AnnotationService/AnnotateService.cs"
  - "Viking:Servers/SQL/DatabaseCreateUpdate/CreateUpdateDatabase.sql"
  - "Viking:Servers/GrpcAnnotationService/Services/StructureService.cs"
  - "Viking:Servers/ConnectomeODataV4/App_Start/WebApiConfig.cs"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/StructureTypes, StructureLinks"
  - "connectomes-docs:media/scripts/structure_types_table.py"
---

# Structure types and links

Which {term}`structure type`s can be linked to which in Viking, what parent, child and link mean, and why Viking
refuses a link. The concepts behind them are explained in
[Annotation conventions](../explanation/annotation-conventions.md).

To see what the common types look like in the tissue, with and without their annotations, see
[Recognise structures in the tissue](../explanation/recognise-structures.md).

## Terms

- **{term}`Structure type`**: the kind of a {term}`structure` (Cell, Ribbon Synapse, Postsynapse, Glial Adjacency, ...).
  Each volume's annotation database has its own list.
- **Parent and child**: a child structure (a synapse, a gap junction, an organelle) belongs to one parent structure,
  usually a cell. A type with a parent type in the type list (in RC1, most types sit under Cell) makes Viking ask
  for a parent when you create one: the line labelled "Select Parent Structure" follows the mouse until you click
  the parent. From Viking 1.2.157 ([not yet released](../how-to/install-viking.md#viking-versions)) the parent must be of the child type's parent type, or of a type above it in the
  type list (a ribbon cluster may go under its ribbon synapse or under the cell); over any other structure the line
  turns red with `Cannot be the parent: {reason}`, for example `a Glial Adjacency goes under a Cell, not a
  Conventional`. Before 1.2.157 Viking accepted any structure as the parent.
  To move a child to another parent (from 1.2.157), right (or middle) double-click one of its annotations, choose **Change Parent...**
  and click the new parent; its annotations, links and notes stay.
- **{term}`Structure link`**: joins two different structures, usually the two sides of a {term}`synapse` (presynaptic
  structure as source, Postsynapse as target) or of a {term}`gap junction` (both ways).
- **{term}`Location link`**: joins two {term}`location`s of the same structure on different sections; it says the
  process continues across the cut.

## How a link is made

1. Left-drag from the link ring of a location (the band between the circle's centre, which moves it, and its edge,
   which resizes it).
2. Release over another location. Over a valid target the line snaps to it and turns green. From Viking 1.2.157 a
   refused target gets a red line with the reason beside it ("Cannot link: ..."), and releasing there shows the reason
   in a dialog (see [Refusals](#refusals)). Before: the line stayed white and did not snap, with no reason.
   - Same structure, other section: Viking makes a location link.
   - Different structure: Viking makes a structure link. It is two-way when both structures have the same type
     (Gap Junction to Gap Junction, Adherens to Adherens); otherwise it runs from the structure you dragged from
     (source) to the one you released on (target).
3. To change a structure link, right double-click it: **Flip Direction**, **Bidirectional**, or **Delete**.

With the pen, scribbling back and forth between two structures proposes a structure link: 3 passes for one-way,
4 for two-way.

(which-types-may-link)=
## Which types may link

No rule on structure types is enforced on the volumes in use. Viking, the annotation server and the database accept
a structure link between any two types; only the structural rules in [Refusals](#refusals) apply. The gRPC
annotation server (in development; no released Viking uses it) does enforce the link rules below: it refuses a link
whose pair of types has no rule, and saves nothing.

Each volume's database can store link rules (table `PermittedStructureLink`: source type, target type, either
direction). You see and edit them in Structure Type Management ({kbd}`F7`), tab **Link Rules**. On the volumes
in use they are a record of intent only: nothing checks a new link against them. RC1 stores none (below).

Follow the type's own notes for direction. For example RC1's Glial Adjacency (267) says: a marker for glial membrane
next to a chemical synapse, child of the glial cell, linked as the post side of the presynaptic structure. So:
parent = the glial cell, link source = the presynaptic structure (Conventional, Ribbon Synapse, ...), target = the
Glial Adjacency.

The type list, the stored rules and the type pairs used so far are generated from RC1's public
[OData service](https://websvc.codepharm.net/RC1/OData/) (see {doc}`viking/server/export/odata`).
To look them up for another volume, open `<volume>/OData/StructureTypes?$expand=SourceOfLinks` on that volume's
server; the `PermittedStructureLinks` entity set itself answers "No HTTP resource was found".

The parent type in the list is not always where annotators put a structure: RC1 places Annular Gap Junction (253)
and GJ Endo (263) under the Cell, not under a Gap Junction. The RC1 tables below are one volume's example: each
volume sets its own types and their meaning
([Annotation conventions](../explanation/annotation-conventions.md#structure-types-belong-to-the-volume)).

<!-- structure_types_table.py: begin (generated, do not edit by hand) -->

Generated from RC1's public OData service on 2026-12-05 by [`media/scripts/structure_types_table.py`](https://github.com/jamesra/connectomes-docs/blob/main/media/scripts/structure_types_table.py).

### Link rules stored for RC1

RC1 stores no permitted structure links, so its link rules list is empty.

### RC1 structure types

A type with a parent type makes Viking ask for a parent structure when you create one.

| ID | Name | Code | Parent type |
|---:|---|---|---|
| 1 | Cell | C |  |
| 3 | Vessel | Vessel |  |
| 28 | Gap Junction | G | Cell (1) |
| 31 | Bipolar | B |  |
| 34 | Conventional | CS | Cell (1) |
| 35 | Postsynapse | PSD | Cell (1) |
| 73 | Ribbon Synapse | R | Cell (1) |
| 80 | Test | T | Ribosome patch (226) |
| 81 | Organized SER | OSER | Cell (1) |
| 85 | Adherens | A | Cell (1) |
| 181 | Cistern Pre | CPre | Cell (1) |
| 182 | Cistern Post | CPst | Cell (1) |
| 183 | Cilium | CIL | Cell (1) |
| 189 | BC Conventional Synapse | BCS | Cell (1) |
| 219 | Multi Plaque-like | MPL | multivesicular body (225) |
| 220 | Endocytosis | Endo | Cell (1) |
| 224 | INL-IPL Boundary | INL-IPL |  |
| 225 | multivesicular body | MVB | Cell (1) |
| 226 | Ribosome patch | RIBO | Cell (1) |
| 227 | Ribbon cluster | RibCl | Ribbon Synapse (73) |
| 229 | Touch | Y | Cell (1) |
| 230 | Loop | L | Ribbon Synapse (73) |
| 232 | Polysomes | POLY | Cell (1) |
| 233 | Depth | D |  |
| 234 | Marker | M |  |
| 235 | IPL-GCL Boundary | IPL-GCL |  |
| 236 | Plaque | Q | Cell (1) |
| 237 | axon | X | Cell (1) |
| 240 | Plaque-like Pre | PlPre | Cell (1) |
| 241 | Plaque-like Post | PlPst | Cell (1) |
| 243 | Neuroglial adherens | NGadh | Cell (1) |
| 244 | Unknown | U | Cell (1) |
| 245 | Nucleolus | N | Cell (1) |
| 246 | Mitochondria | Mito | Golgi Plaque (249) |
| 247 | Caveola | Cav | Cell (1) |
| 248 | Nuclear filament | NF | Cell (1) |
| 249 | Golgi Plaque | GP | Cell (1) |
| 250 | Golgi Normal | GN | Cell (1) |
| 252 | Lysosome | Ly | Cell (1) |
| 253 | Annular Gap Junction | AnGJ | Gap Junction (28) |
| 254 | Vessel Adjacency | VAdj | Vessel (3) |
| 255 | Rootlet | Rootlet | Cell (1) |
| 256 | CH Boundary | CHB | Cell (1) |
| 257 | Distal Junction | DS | Cell (1) |
| 258 | Flat Contact | FC | Cell (1) |
| 259 | Bubbles/Swirls | B/S | Cell (1) |
| 260 | Peri GJ Adherens | PA | Cell (1) |
| 261 | Caveola String | CAV | Cell (1) |
| 262 | Coated Pits | CP | Cell (1) |
| 263 | GJ Endo | GJe | Gap Junction (28) |
| 264 | Dense Core Vesicle | DCV | Cell (1) |
| 265 | StartVaricosity | SVar | Cell (1) |
| 266 | EndVaricosity | EVar | Cell (1) |
| 267 | Glial Adjacency | GA | Cell (1) |
| 268 | horizontal cell | h | Cell (1) |
| 269 | Extracellular Vesicle | ECV | Cell (1) |
| 270 | Basal Body | BB | Cell (1) |

### Type pairs RC1's structure links join

What annotators have linked so far, most common first. A pair that is not listed is not forbidden; it has just not been used.

| Source type | Target type | Direction | Links |
|---|---|---|---:|
| Conventional (34) | Postsynapse (35) | source to target | 12106 |
| Ribbon Synapse (73) | Postsynapse (35) | source to target | 9582 |
| Gap Junction (28) | Gap Junction (28) | both ways | 3962 |
| Adherens (85) | Adherens (85) | both ways | 3308 |
| Unknown (244) | Unknown (244) | both ways | 2103 |
| BC Conventional Synapse (189) | Postsynapse (35) | source to target | 997 |
| Ribbon Synapse (73) | Glial Adjacency (267) | source to target | 442 |
| Conventional (34) | Glial Adjacency (267) | source to target | 362 |
| Touch (229) | Touch (229) | both ways | 133 |
| Cistern Pre (181) | Cistern Post (182) | source to target | 93 |
| Unknown (244) | Unknown (244) | source to target | 63 |
| Adherens (85) | Adherens (85) | source to target | 37 |
| Peri GJ Adherens (260) | Peri GJ Adherens (260) | both ways | 26 |
| Postsynapse (35) | Conventional (34) | source to target | 22 |
| Postsynapse (35) | Glial Adjacency (267) | source to target | 18 |
| BC Conventional Synapse (189) | Glial Adjacency (267) | source to target | 14 |
| Neuroglial adherens (243) | Neuroglial adherens (243) | both ways | 11 |
| Postsynapse (35) | BC Conventional Synapse (189) | both ways | 9 |
| Unknown (244) | Postsynapse (35) | source to target | 9 |
| Conventional (34) | Postsynapse (35) | both ways | 8 |
| Gap Junction (28) | Glial Adjacency (267) | source to target | 5 |
| Ribbon cluster (227) | Postsynapse (35) | source to target | 5 |
| Plaque-like Pre (240) | Plaque-like Post (241) | source to target | 5 |
| Glial Adjacency (267) | Conventional (34) | source to target | 4 |
| Postsynapse (35) | Postsynapse (35) | both ways | 3 |
| Touch (229) | Touch (229) | source to target | 3 |
| Cell (1) | Conventional (34) | source to target | 2 |
| Postsynapse (35) | Postsynapse (35) | source to target | 2 |
| Postsynapse (35) | Ribbon Synapse (73) | source to target | 2 |
| Ribbon Synapse (73) | Conventional (34) | source to target | 2 |
| Adherens (85) | Gap Junction (28) | source to target | 2 |
| Cistern Pre (181) | Postsynapse (35) | source to target | 2 |
| Cistern Post (182) | Cistern Pre (181) | source to target | 2 |
| BC Conventional Synapse (189) | BC Conventional Synapse (189) | both ways | 2 |
| Cell (1) | Postsynapse (35) | source to target | 1 |
| Cell (1) | Glial Adjacency (267) | source to target | 1 |
| Gap Junction (28) | BC Conventional Synapse (189) | both ways | 1 |
| Conventional (34) | Conventional (34) | both ways | 1 |
| Ribbon Synapse (73) | Cell (1) | source to target | 1 |
| Ribbon Synapse (73) | Unknown (244) | source to target | 1 |
| Cistern Pre (181) | Cistern Post (182) | both ways | 1 |
| Cistern Pre (181) | Touch (229) | source to target | 1 |
| BC Conventional Synapse (189) | Conventional (34) | source to target | 1 |
| BC Conventional Synapse (189) | Unknown (244) | source to target | 1 |
| Plaque-like Pre (240) | Cistern Post (182) | source to target | 1 |
| Plaque-like Pre (240) | Glial Adjacency (267) | source to target | 1 |
| Plaque-like Post (241) | Plaque-like Pre (240) | source to target | 1 |

<!-- structure_types_table.py: end -->

(refusals)=
## Refusals

From Viking 1.2.157, a refused target shows a red line to it with the reason beside it ("Cannot link: {reason}").
Releasing the mouse there shows the dialog **Link refused**: "No link was made: {reason}." The reasons are: a structure
cannot be linked to itself; these structures are already linked; {ID} is a parent of the other structure, and a
structure cannot be linked to its parents; both annotations belong to one structure on one section (link them across
sections); these annotations are already linked.

Before 1.2.157 most refusals were silent: the line stayed white, did not snap to the target, and releasing the mouse
did nothing. The "What you see" column below describes that older behaviour; the cause and the fix are the same.

| What you see | Cause | What to do |
|---|---|---|
| Line does not snap between two structures | The two are already linked, in either direction. | Right double-click the existing link to flip it or make it two-way. |
| Line does not snap between a child and a structure on another cell, for example a presynaptic structure and a Glial Adjacency | One of them is the other's parent, grandparent or child, or their parents (or a parent and the other structure) are already linked to each other. Viking does not link up or down one parent chain. Most often the child was given the wrong parent, such as the synapse instead of the cell. | Check the child's parent (ParentID in its properties). From Viking 1.2.157: right double-click the child's annotation, choose **Change Parent...** and click the cell (Glial Adjacency: the glial cell). Before 1.2.157: delete the child and place it again, clicking the cell when asked for the parent. |
| Line does not snap to your own cell | A child cannot be linked to its own parent. | None needed: the parent link already records this. |
| No line snaps to a location on the same structure | That location is already location-linked to this one, or it is on the same section. | Link to a location on an adjacent section, or draw a polygon for a long, thin shape. |
| "The new linked location must be on a different section. Location links cannot be linked on the same section. (Perhaps a polygon would be appropriate if it is a long thin shape?)" (title "Recoverable Error") | You started a linked location on the section of the location it extends. | Move to an adjacent section and place it there. |
| "Could not create link between structures." followed by "Reciprocal structure links are not allowed" | The reverse link was saved, often by another annotator, after your view loaded. The database refuses a second link in the opposite direction. | Reload the section; right double-click the existing link to make it two-way if both directions are meant. |
| "Could not create link between structures." or "Could not create link between locations." followed by a database message | The server refused the save; the second line is its reason (for example a duplicate link). | Reload the section and check whether the link already exists. |
| "The server did not confirm this change, so it was probably not saved." (title "Change not saved"; before Viking 1.2.157: "Server did not send proper response to save request.  The change was probably not saved." with title "Client <-> Server Error") after **Flip Direction** or **Bidirectional** | The server refused the change. These commands delete the link first, so it can be gone afterwards. | Reload the section and recreate the link if it is missing. |
| "The link from structure {A} to {B} was deleted, but the server did not confirm the new link, so it was probably not created." (title "Link deleted, not re-created"; from Viking 1.2.157; before: the "Change not saved" text above, and a dropped connection or timeout was not caught) after **Flip Direction** or **Bidirectional** | Viking changes the link by deleting it and drawing it again. The delete worked and the second step failed. | Check whether the link is still shown. If not, draw it again. |
| "The server did not confirm the change, so the link from structure {A} to {B} was probably not flipped." (or "made one-way", "made bidirectional"; title "Link not changed"; from Viking 1.2.157) | The delete failed, so the link is unchanged. | Check your network connection, then try again. |

See {doc}`viking/client/shortcuts` for the keys and mouse actions.
