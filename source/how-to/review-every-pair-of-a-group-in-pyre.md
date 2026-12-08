---
page-kind: how-to
sources:
  - "nornir:nornir-pyre/pyre/ui/windows/stosfilebrowser.py (Stos Directory: columns, [Manual], navigation shortcuts, Delete, messages)"
  - "nornir:nornir-pyre/pyre/stos_manual_paths.py (row order, File Source, Manual folder)"
  - "nornir:nornir-pyre/pyre/stos_quality_browser.py (Quality column tint by percentile)"
  - "nornir:nornir-pyre/pyre/ui/widgets/stos_file_source_selector.py (File Source: Auto, Original, Input, Manual)"
  - "nornir:nornir-pyre/pyre/ui/windows/stoswindow.py (File menu, save into Manual, rescan after save)"
  - "nornir:nornir-imageregistration/nornir_imageregistration/stos_quality.py (stos_quality.json)"
  - "Local run 2026-12-07: nornir-pyre e76122d from source, windows off screen, on a copy of the Nornir test data RC2_4Square_Aligned Grid32 (five pairs, one hand fix in Manual); checked the columns, row order, [Manual] row opening the hand fix, the scores Pyre wrote to stos_quality.json, stepping between rows, and the saved contrast stamp"
  - "Checked 2026-12-08 against tag pyre-1.8.18 (nornir-pyre e76122d): README.txt, stosfilebrowser.py (navigation shortcuts, delete confirmation, messages)"
  - "Local walk 2026-12-08: nornir-pyre 9c68e06 (the 1.7.43 pin) from source, real key and mouse-button presses, on a volume built with ghcr.io/jamesra/nornir:prod-1.7.43 from a fresh copy of RC2_4Square sections 691, 693-696: two rows per pair (Leveled and an Automatic _Blob_ row), -, =, +, Shift+-, Shift+numpad +, mouse back and forward, Page Up/Down in the table, Delete, File Source switch, Manual-folder prompt, STOS not found, STOS not opened"
---

# Review every pair of a group in Pyre

Step through all the section pairs of one registration group in {term}`Pyre`, one after another, and pick out the
ones to fix.

Each pair's registration is a {term}`slice-to-slice transform` (`.stos` file). A tracer follows a neurite from
section to section, so one wrong pair sends every trace that crosses it into another cell. Scores and overlay images
narrow the search ([Find bad section pairs](find-bad-section-pairs.md)); this page is for looking at the pairs
themselves, at full detail, before a volume is built or published.

## Before you start

- Pyre installed and the volume folder reachable from the PC, as in
  [Correct a registration in Pyre](correct-a-registration-in-pyre.md).
- {term}`TEMAlign` has run at least through the first grid refine, so the volume has a `TEM\Grid32` folder.

## 1. Open the group

1. In Pyre, choose **File → Open STOS Folder Browser…**. The **Stos Directory** window opens.
2. Click **Open Folder…** and choose the group folder, for example `Y:\Volumes\MyVolume\TEM\Grid32`. Choose the
   group folder itself, not its `Manual` folder.

The table lists two rows per pair, in section order: the pair's `..._Leveled_map-TEM_Leveled.stos`, and above it
a `..._Blob_map-TEM_Blob.stos` row with no score and no date, the refine's starting pose from the group's
`Automatic` folder. Review the `Leveled` rows.

| Column | What it shows |
|---|---|
| Transform | The pair's file name, `<mapped>-<control>_...stos`. `[Manual]` after it: the pair has a hand fix in `Manual`, and opening the row opens the fix. |
| Quality | How well the pair's two images match ({term}`ZNCC`). Higher is better; the numbers only rank the pairs of one volume. Low scores are tinted magenta, middle ones white, high ones green. |
| Modified | When the file was last written: a time for today, a date otherwise. |

The histogram under the table shows all the scores and marks the selected row's.

Pyre reads the scores from `stos_quality.json` in the group folder, the file `nornir-build ScoreStosGroupQuality`
writes ([Score every pair with ScoreStosGroupQuality](score-every-pair-with-scorestosgroupquality.md)). Pairs it has
no score for, or whose file changed, Pyre scores in the background and adds to that file. The Quality column fills in
as they finish.

## 2. Open the first pair

Double-click the first `Leveled` row, or select it and press **Enter**. The Source, Target and Composite windows show the
pair, as in [Correct a registration in Pyre](correct-a-registration-in-pyre.md), step 1.

## 3. Look at the pair

In the Composite window, the mapped section is magenta and the control section green. Where they are in register,
the overlay is grey and each membrane appears once. Check at a few places across the section, not only at the
centre: zoom with the mouse wheel, pan with a right-drag, and press **M** to bring the Source and Target windows to
the same view.

Look for:

- membranes that appear twice, once in each colour, across the whole overlap: a wrong pose;
- membranes doubled in one part only: a fold, tear or bend the refine did not follow;
- an image too dark or too pale to judge: set its contrast with **View → Contrast…**
  ([Correct a registration in Pyre](correct-a-registration-in-pyre.md), step 2).

Note the pair's name if it needs a fix, and go on.

## 4. Step to the next pair

These keys work in any Pyre window once a folder is open:

| Key | Opens |
|---|---|
| **-** or **=** | The next row |
| **+** (Shift+=) | The previous row |
| **Shift+-** | Ten rows down |
| **Shift++** (numeric keypad) | Ten rows up |
| Mouse back and forward buttons | The previous and next row |

In a group folder that has an `Automatic` folder (`Grid32` and `Grid16` after `TEMAlign`), every other row is a
`_Blob_` row. A one-row step onto it says `STOS not found` and leaves the selection where it was, so the next press
tries the same row again: stepping one row at a time does not get past it. In those folders, double-click each
`Leveled` row (or select it and press **Enter**) instead.

While the table in the Stos Directory window has the focus, **Page Down** and **Page Up** jump a page of rows (on a
short list, to the last or first row) and open it. (In the Source, Target and Composite windows, Page Up and Page
Down zoom.)

To review the worst pairs first, open the rows with the lowest Quality scores directly by double-clicking them.

## 5. Fix the pairs you noted

Fix each one as in [Correct a registration in Pyre](correct-a-registration-in-pyre.md), steps 3 to 5. **Ctrl+S**
saves into the group's `Manual` folder under the pair's name; the Stos Directory then rescans and shows `[Manual]` on
that row. Re-run the refines once for all your fixes (step 6 there).

To compare a hand fix with Nornir's own pair, select its row and set **File Source** above the table to
**Original** (Nornir's file) or **Manual** (yours); Pyre opens that file at once: [Score a hand fix against the automatic pair](score-a-hand-fix-against-the-automatic-pair.md).

## Troubleshooting

| Message or symptom | Cause | Fix |
|---|---|---|
| `It appears you are opening the folder of manual overrides. Are you sure you didn't mean <group>?` | You chose a `Manual` folder. | **Open parent folder (Grid32)**. |
| `STOS not opened`: `Could not open <file>. The previously open pair is still shown; saving now would save that pair.` | The file, or an image it names, cannot be read. | Don't save. Check the paths at the end of the message; a `.stos` copied into `Manual` by hand names its images relative to where it was saved. Open the pair from the group folder and save it again with **Ctrl+S**. |
| `STOS not found`: `No auto STOS file exists for <...>_Blob_map-TEM_Blob.stos.` | The row is a `_Blob_` row (the refine's starting pose in `Automatic`); it opens only with **File Source** set to **Input**. | **OK**, then double-click the next `Leveled` row (step 4). |
| `STOS not found`: `No ... STOS file exists for <pair>.` and the path it looked for | The pair's file was moved or deleted since the last scan. | **Refresh** (F5). |
| `Save STOS to another volume?` when saving a fix | Pyre asks on every save into the group's `Manual` folder. | Check the paths, then **Save anyway**: [Correct a registration in Pyre](correct-a-registration-in-pyre.md), step 5. |
| **File Source** switched back to **Auto** by itself | The row you opened has no file of the kind you chose (for example no hand fix), so Pyre opened the one it has. | Nothing; set it again for the next comparison. |
| A new or changed file is not in the list | The list is from the last scan. | **Refresh** (F5). |
| `Delete automatic STOS`: `Delete the automatic STOS file for <pair>?` | **Delete** was pressed in the table. It deletes Nornir's file for that pair (never the hand fix). **Yes** is the default button, so Enter deletes the file. | **No** unless you mean it. |
| The Quality column stays empty for a while | Pyre is still scoring the pairs that `stos_quality.json` lacks. | Wait; a large group takes minutes. |

<!-- media wanted: a still of Pyre's Stos Directory window on the Nornir RC2 test data Grid32 (five rows, one [Manual] row, Quality column tinted, histogram below) beside the Composite window. media/scripts/pyre_figures.py renders only the Composite window today; it would need a browser grab added. -->
