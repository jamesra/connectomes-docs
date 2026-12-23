---
page-kind: how-to
sources:
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml (CreateStructureCommandAction and Hotkey lists; ChangeLocationAnnotationTypeAction keys 1, 2, 3; StartVaricosity has an action and no key)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/StructureTypesTree.cs (Structure Types tab, eye column, New on empty space)"
  - "Viking-Net4.8:Clients/Viking/NGVV/UI/Controls/ObjectTreeView.cs (a left click in the tree selects the type)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs (OnMouseDown: a selected type places an open curve on the next left click, also in Pen Mode; OnCreateStructure queues Select Parent Structure when the type has a parent type; OnPenPathCompleted offers one button per favourite; OpenFavoriteStructureTypes on F6; OnChangeLocationAnnotationType)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationMenu.cs (Annotation > Choose Favorited Structure Types)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/AnnotationCommandBase.cs (the selection is cleared when the placement ends)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/PlaceOpenCurveCommand.cs (help: double-click places the last point, right double-click removes one)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/LinkStructureToParentCommand.cs"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/ParentStructureRule.cs"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Location_ViewModelBase.cs (Change Shape menu)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/Global.cs (UserFavoriteStructureTypes saved in FavoriteStructureIDs; the volume's settings file is cached as UserSettings.xml)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/Properties/Settings.Designer.cs (default favourites 1, 28, 34, 35, 73, 85, 2)"
  - "Viking-Net4.8:Clients/WebAnnotationWPFControls/Forms/SelectStructureTypeForm.xaml (Favorites list with X, Types tree with Add)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/StructureTypes (parent types; 2026-12-06)"
---

# Place a structure type that has no key

How to place a {term}`structure` whose {term}`structure type` has no hotkey: pick it in the **Structure Types** tab,
or add it to your favourites (**F6**) and draw it with the pen; then choose its parent and, if needed, change its
shape.

Most of the types an annotator uses daily have a key (**C** cell, **R** ribbon, **G** gap junction, ...: see
[Keyboard shortcuts](../reference/viking/client/shortcuts.md)). Many others in the type list have none, for example
StartVaricosity, EndVaricosity, Golgi Plaque, Lysosome, Basal Body and Coated Pits. A key letter in a type's
**Code** is only a label, not a key (in RC1 the Loop type's code is `L`, but **L** places a Plaque-like Post).

You need an account with annotation rights on the volume ([Accounts and tokens](https://github.com/jamesra/connectomes-deploy/blob/main/guides/how-to/accounts-and-tokens.md)). Which type
to use, and where: [Mark organelles and markers](mark-organelles-and-markers.md),
[Recognise structures in the tissue](../explanation/recognise-structures.md) and
[Structure types and links](../reference/structure-types-and-links.md).

## Way 1: the Structure Types tab

Use this for a type you place now and then.

1. In the panel on the left of the Viking window, open the **Structure Types** tab. Types are nested under their
   parent type: in RC1 most sit under **Cell**, and Mitochondria sits under **Cell**, then **Golgi Plaque**.
2. Click the type once. (The eye at the right edge of a row hides or shows that type in the viewer; clicking it does
   not select the type.)
3. In the section, click where the shape starts, click more points along it, and double-click the last point. Viking
   draws a line (an open curve), whatever the type, and also when Pen Mode is on. Right double-click removes the last
   point; **Esc** cancels and saves nothing.
4. If the type has a parent type, a line labelled "Select Parent Structure" follows the mouse. Click the circle or
   outline of the parent, usually the cell the structure lies in ([Choose the parent](#choose-the-parent)).
5. Viking saves the structure. If the shape should be a circle or an outline, change it now
   ([Change the shape](#change-the-shape)).

The selection lasts for one structure. Click the type in the tab again for the next one.

## Way 2: a favourite type and the pen

Use this for a type you place often, or when you trace with Pen Mode.

1. Press **F6** (or **Annotation > Choose Favorited Structure Types**). The window **Select Favorite Structure Types**
   lists your favourites on the left and every type on the right.
2. Click **Add** beside the type. To take one off the list, click **X** beside it. Close the window.
3. Turn Pen Mode on (`*` on the numeric keypad, or **Shift+8**).
4. Draw round the structure:
   - a loop that ends across its own start makes an outline;
   - a stroke that does not cross itself makes a line.
5. Release. A column of buttons appears, one per favourite type. Click the type.
6. Click the parent when "Select Parent Structure" follows the mouse, as in Way 1.

Every favourite adds a button after each pen stroke, so keep the list short. The list is kept on your computer, in
your Viking preferences; the first one has Cell, Gap Junction, Conventional, Postsynapse, Ribbon Synapse and Adherens
([Move Viking to a new computer](move-viking-to-a-new-computer.md) takes it with you). The pen itself:
[Draw and correct cell outlines](draw-outlines-pen-and-segmentation.md).

(choose-the-parent)=
## Choose the parent

A type with a parent type in the type list asks for a parent structure; a type without one (in RC1: Marker, Depth, the
[boundary markers](../explanation/boundary-markers.md)) is saved at once. What a child structure is and which parent
it takes: [Child structures](../explanation/annotation-conventions.md#child-structures).

- Click the cell the structure is part of. Organelles and markers go under the cell they lie in.
- Only a structure of the type's parent type, or of a type above it in the list, is accepted. Over any other
  structure the line turns red with the reason, for example
  `Cannot be the parent: a Mitochondria goes under a Golgi Plaque or Cell, not a Conventional`.
- Picked the wrong one? Right double-click the new structure's annotation, **Change Parent...**, and
  click the right parent ([Fix a synapse half on the wrong cell or of the wrong type](fix-a-synapse-half-on-the-wrong-cell-or-type.md)).

Why it matters: the parent decides whose structure it is. An organelle under the wrong cell is counted for that cell
in every export, and is missing from its own cell's **Child Structures** tab.

(change-the-shape)=
## Change the shape

The Structure Types tab always starts a line. To make the shape a circle or an outline:

1. Turn Pen Mode off.
2. Put the mouse on the new annotation and press a shape key:

   | Key | Becomes | Then |
   | --- | --- | --- |
   | **1** | Circle | Move the mouse to size the circle and click. |
   | **2** | Line (open curve) | Click the points; double-click the last one. |
   | **3** | Outline (curved polygon) | Click the points round the structure; double-click the last one. |

   Or right double-click the annotation and use **Change Shape**.

The structure, its parent and its links stay; only the shape of this {term}`location` changes, and Viking saves it.
These are the default keys; a volume can ship its own ([Keyboard shortcuts](../reference/viking/client/shortcuts.md)).

## Continue onto the next section

A structure that shows on several sections gets one location per section, joined by {term}`location link`s. Move to
the next section and continue it as you would a synapse half: **Enter** with the mouse on it, or drag from its arrow
circle ([Trace a synapse that spans several sections](trace-a-synapse-that-spans-several-sections.md)).

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| Clicking the section draws nothing after you chose a type | The click landed on an annotation, which starts that annotation's own action (move, resize). | Click on empty image. |
| A key letter places a different type | The letter in a type's **Code** is not its key. | **Esc**, then use the Structure Types tab. |
| The type's button is missing after a pen stroke | The type is not in your favourites. | **F6**, **Add**. |
| A red line with `Cannot be the parent: ...` | The pointer is over a structure that cannot be this type's parent. | Click the cell the structure lies in. |
| Pressing **1**, **2** or **3** does nothing | The mouse is not on an annotation of the current section, or another command is running. | **Esc**, put the mouse on the annotation, press the key again. |
| A box **Obsolete structure type**: `The structure type {name} is obsolete, so new structures cannot use it.` | The type has been retired. It is left out of the **Structure Types** tab and the favourites list; structures that already have it keep it. A hotkey still pointing at it shows this box. | Choose another type, or point the hotkey at another type in **Annotation → Edit Hotkeys...**. |
| The new structure does not show | Its type is hidden: the eye in the Structure Types tab is struck through. | Click the eye to show it. |
