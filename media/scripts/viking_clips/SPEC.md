# Viking clip spec and record mode

Clips are written as YAML in `clips/*.yaml`. `runner.py` converts one to JSON and runs

    Viking.exe --demo --record <clip.json> --out <dir>

Record mode shipped in Viking-Net4.8 d036864a (Viking 1.2.157). Viking signs in to the volume as the anonymous
account itself, keeps every window off screen, performs the steps, renders every viewer frame to
`<dir>\frames\frame_000001.png`, `frame_000002.png`, ... (1-based, six digits, the clip's size), writes
`<dir>\steps.json` and exits 0.
Exit codes: 0 ok, 2 bad arguments or clip, 3 sign-in, volume or step failed, 4 another record-mode Viking is running on this computer (reason on stderr and in
`<dir>\error.txt`). Before each frame is written Viking waits until the visible tiles are textures and the view's
annotations have arrived (at most 60 s per frame, then exit 3).

Builds older than 1.2.157 do not fail: they open the login window and wait. The runner therefore checks the
FileVersion first, runs Viking with a timeout (180 s plus 5 s per rendered frame) and kills the process it started
when the timeout passes.

## Which Viking

1. `--viking <path>`, else `VIKING_EXE`: used even below 1.2.157, with a warning. Record from a clean **Release**
   build (snapshots in `D:\Docker\Data\connectomes-docs\viking-release\<sha>\`): Debug builds draw overlays users
   never see, such as the segmentation mask fill. Build a snapshot only after the commit, with `--no-incremental`
   from a clean tree (move Viking-Net4.8's untracked `test_output.txt` aside during the build), and check that
   Viking.exe's ProductVersion has no `.dirty`; the runner refuses a dirty build.
2. Viking Test, `%LOCALAPPDATA%\VikingTest\current\Viking.exe`, if 1.2.157 or later.
3. Viking, `%LOCALAPPDATA%\Viking\current\Viking.exe`, if 1.2.157 or later.

## clip.json

    {
      "name": "open-rc1",
      "volume": "https://.../SliceToVolume.VikingXML",   // the volume's VikingXML URL (a name cannot be looked up)
      "fps": 24,
      "width": 1280, "height": 720,    // render size in pixels
      "poster_frame": 120,             // optional: 1-based frame used as the still (default: the last frame)
      "steps": [ <step>, ... ]
    }

`poster_frame` needs Viking-Net4.8 ab14ad1c or later: Viking copies that frame to `poster.png` next to `frames`, and
the runner uses it as the still. A number past the clip's last frame fails the run (exit 3).

The YAML may also hold `title` and `alt` (docs only; not sent to Viking).

Sizing: 1280x720 at 24 fps, 8-20 s per clip (192-480 frames). In a 420 px wide player the frame shows at a third
of its size, so keep labels at ds 16 or closer and zoom in (ds 4 or less) for membranes. The runner caps the encode
at 2.2 Mbit/s, lower for clips over about 9 s, so each file stays under 3 MB (it fails if one does not); long clips
lose detail, so keep them short.

Avoid revisiting a section in one clip: Viking 1.2.157 sometimes drew a revisited section without its neighbours'
annotations.

## Steps (each object has exactly one `op`)

| op        | fields                          | meaning                                                                    |
|-----------|---------------------------------|----------------------------------------------------------------------------|
| `open`    | `location_id` (optional `ds`) OR `x`,`y`,`z`,`ds` | go to a location ID, or volume pixel x,y, section z, downsample ds; emits no frame |
| `section` | `delta` (int, +n or -n)         | move n sections the volume has, as the up and down keys do (not section numbers: missing numbers are skipped, so +29 from 1 lands on 32 when two numbers are missing); one frame per section passed (follow with `hold` to show a section longer) |
| `pan`     | `dx`, `dy` (volume pixels), `frames` | move the view smoothly over N frames (linear), the last at the target |
| `zoom`    | `ds` (target), `frames`         | change downsample smoothly (log-linear) over N frames, the last at the target; ds smaller = closer |
| `hold`    | `frames`                        | 1 rendered frame plus N-1 copies of it                                     |
| `caption` | `text` (string, may be empty)   | caption for the frames that follow, until the next caption; empty clears it; no frame of its own |
| `overlays` | `show` (true or false)         | from this step on, hide (false) or show (true, the default) annotations and the other overlays (scale bar, section-number strip); while hidden, frames don't wait for annotations; no frame of its own |
| `channel` | `name` (channel name, or null)  | every section draws that one channel in greyscale; null returns to each section's own channel set; no frame of its own |
| `transform` | `name` (volume transform name, or null) | switch the volume transform as the viewer's menu does; null is none (each section in its own mosaic coordinates); no frame of its own; see below |
| `contrast` | `black`, `white` (optional `gamma`) OR `auto: true` | window for crushed channels only (the TEM on RC1); see below; no frame of its own |
| `segment` | `endpoint`, `hold`, and `x`,`y` and/or `strokes` (optional `tls_name`, `radius`, `model`, `paint_frames`, `accept_hold`) | paint Viking's brush on the current section, ask the segmentation server for an outline, write `hold` frames of it, then cancel; see below |
| `ui`      | `dialog`, `text`, `hold` (optional `type_frames`) | draw a Viking dialog over the view with `text` typed in; see below |
| `pen`     | `points`, `frames`, `hold` (optional `choose`, `choose_hold`, `keep`, `keep_hold`) | draw a Pen Mode stroke and show its choice buttons; see below |
| `resegment` | `location_id`, `edit_hold`, `hold`, `endpoint` (optional `grow_nm`, `grow_frames`, `pending_hold`, `accept_hold`, `model`, `tls_name`) | Resegment a polygon from its grown or shrunk mask; see below |
| `autopoly` | `hold`, `endpoint` (optional `accept` + `accept_hold`, `model`, `tls_name`) | Auto Polygonize proposals for the circles in view; see below |

Clips start with `open` then `hold`.

**ui** (Viking-Net4.8 6fbaa5a4 or later, snapshot `viking-release\6fbaa5a4`): `dialog` is `goto_location` (Ctrl+G;
`text` is "x, y, z, ds" and fills the four fields in order), `goto_structure` (F11, structure ID) or `goto_location_id`
(F12, location ID). The real dialog is drawn where Viking puts it: F11 at the view's top right, F12 at its bottom
right, Ctrl+G centred. It is shown at the screen's scale, so it covers more of a smaller frame. `type_frames: N` types
the text over N frames; then the whole text is held for `hold` frames (frames: `type_frames` + `hold`). Nothing is
looked up or opened, so the view does not move: follow with an `open` step to show where the dialog goes. The F11 and
F12 buttons show enabled, as for an ID that exists. Title bars are drawn inactive (grey title).

**pen** (Viking-Net4.8 52f01fb1 or later, snapshot `viking-release\52f01fb1`): the real Pen Mode stroke. `points` is
the stroke, `[[x, y], ...]` in volume pixels on the current section, at least two; it is drawn over `frames` frames
(an equal share of the points per frame). Then the pen lifts, Viking builds its choice buttons from what the stroke
crossed (Replace boundary, Cut hole, Link locations, ... and one button per favourite structure type), and they are
held for `hold` frames. `choose: <caption>` then shows that choice as hovering its button does (only its preview,
and the button's glow) for `choose_hold` frames; captions match with case and line breaks ignored. A caption the
stroke did not offer fails the step, and the message lists the captions it did offer. No choice runs and nothing is
saved. Needs overlays on (the stroke hit-tests the annotations). A closed loop needs the stroke to cross itself: end
past the start. The structure-type buttons are the recording user's favourite types, so set the favourites before
recording if the clip shows them.

`keep: true` (Viking-Net4.8 80cb7275 or later, snapshot `viking-release\80cb7275`) runs the `choose` choice as a click
would and shows the result for `keep_hold` frames; later steps see the edited outline (a second `pen` step edits it
again). Only Replace boundary, Replace line, Cut hole and Fill part of hole can be kept; any other choice fails the
step. Nothing reaches the server: in record mode every save stays in memory, and one that would create or delete an
annotation fails the step. The edit lasts until the recording ends.

**resegment** (Viking-Net4.8 fdf9c832 or later, snapshot `viking-release\fdf9c832`): Resegment from a polygon's
context menu. `location_id` is a polygon on the section in view (open it first; another section fails the step). The
mask edit starts from the polygon (shown dashed) and grows by `grow_nm` nanometres (negative shrinks; default 0) over
`grow_frames` frames (default 1), with Viking's "+40 nm" label and check/X buttons, then holds `edit_hold` frames.
Accepting shows the mask dimmed over the old outline for `pending_hold` frames (optional), then it is sent like
`segment` (same `endpoint`, `model`, `tls_name` rules) and the server's outline is held for `hold` frames, then the
accepted outline for `accept_hold` (optional). Nothing is saved. The growth is clamped as the wheel clamps it.

**autopoly** (Viking-Net4.8 0f2b7f4c or later, snapshot `viking-release\0f2b7f4c`): Auto Polygonize on the circles in
view. One batch is sent to the segmentation service (same `endpoint`, `model`, `tls_name` rules as `segment`); its
proposals are drawn with their check/X buttons and eyes for `hold` frames. `accept: <circle location ID>` then
replaces that proposal with the outline its check would save (carved against the other cells the same way), filled,
for `accept_hold` frames; the other proposals stay. Nothing is saved, and Auto Polygonize is left on or off as the
recording user had it. The clip's zoom is used even above the user's Auto Polygonize max-downsample preference.
Needs overlays on. A circle with no proposal fails the step, and the message lists the circles that got one. Which
circles get a proposal can differ between runs (an RC1 s181 view at ds 3 gave 9, then 7), so pick an `accept` circle
that is proposed every time and dry-run it twice; 969475 (C 172 at 58204,58122, ds 3) was.

**transform** (Viking-Net4.8 977aee0f or later, snapshot `viking-release\977aee0f`): `name` is one of the volume's
transforms (RC1_Crush: SliceToVolume1, the default, and SliceToVolumeLinear1); null (YAML `name: null`) is none, so
each section is drawn in its own mosaic coordinates, unregistered. An unknown name fails the step (exit 3) and the
message lists the names. The camera keeps its numbers while the space changes under it, so the same x, y show a
different place in each transform (on RC1 s181 none moves the view by a few hundred to a few thousand pixels): follow
with an `open` (or a location `open`) to frame the same tissue. With none, the markers for adjacent sections are drawn
where those unregistered sections put them, which is the visible "before".

`overlays`, `channel` and `contrast` need Viking-Net4.8 5fb8fef3 or later (FileVersion still 1.2.157); older builds
exit 2 with "unknown op". The runner checks their fields before it starts Viking.

**channel:** names are exact (YAML `name: null` for none). An unknown name fails the step (exit 3) and the message
lists the volume's channels. RC1_Crush has `AGB.VikingTEM`, `Aspartate.VikingTEM`, `GABA.VikingTEM`,
`Glutamate.VikingTEM`, `Glutamine.VikingTEM`, `Glycine.VikingTEM`, `Taurine.VikingTEM`, `TEM.Quantized` and
`TEM.Quantized.Pyramid`.

**contrast:** `black` and `white` are stored codes 0-255 with `white` above `black`; `gamma` omitted means Auto
gamma for that window; `auto: true` returns to the Auto window. Channels that are not crushed draw unchanged. The codes
in use are narrow: section 184's Auto window is 16-42. The step logs each crushed channel's Auto window
(`[ClipRecorder] ... Auto window 16-42`). Record mode never uses the contrast a user saved in Viking.

**segment** (Viking-Net4.8 186c67ad or later): the real paint-brush segmentation. The disc (blue from 94a68c11; green before) is painted at `x`,
`y` with radius `radius` volume pixels (default 20 screen pixels), the server's proposal is drawn as Viking draws it,
also with overlays off, and held for `hold` frames (one render plus copies). Nothing is saved and no sign-in is needed.
`model` makes the step fail when the server reports another model id. The step fails with the reason after a server
error or 3 minutes without an answer; details in `%TEMP%\viking-seg-diag.log`. Volume Y increases upwards in the frame,
so a point above the view's centre has a larger `y`.

From Viking-Net4.8 5f07df88 (snapshot `viking-release\5f07df88`):

- `strokes`: brush strokes painted after the disc, in order:
  `[{"points": [[x, y], ...], "background": false, "radius": 40}, ...]`. One point paints a disc; more points paint
  along the path. `background: true` paints red (not the object), otherwise blue (the object). `radius` defaults to the
  step's `radius`. `x`,`y` may be left out when a foreground stroke is given. A stroke that paints nothing (out of view)
  fails the step.
- `paint_frames: N`: N frames of the paint alone before it is sent.
- `accept_hold: N`: after the proposal's `hold`, N frames of the outline Enter would accept, filled as a new annotation
  is drawn. Nothing is saved, so it has no label, and the paint and points are gone, as after a real accept.
- The paint is drawn above the proposal's outline (Viking-Net4.8 ca242bdd), so the frames compare what was painted with
  what came back.

Frames: `paint_frames` + `hold` + `accept_hold`, in that order.

Clip files name the server only by environment variable, so no address is kept in git: `endpoint` must be
`$VIKING_CLIP_SEG_ENDPOINT` and `tls_name` (when given) `$VIKING_CLIP_SEG_TLS_NAME` (any `$NAME` works; the runner
fills in the value and fails when the variable is unset). `tls_name` is the certificate name to expect when the
endpoint is the local container, which this workstation reaches by `localhost` and a port rather than by its public
name. For example, in PowerShell before running the runner:

    $env:VIKING_CLIP_SEG_ENDPOINT = 'https://localhost:<model TLS port>'
    $env:VIKING_CLIP_SEG_TLS_NAME = '<the server certificate name>'

The model TLS ports are in Sam2Trainer's `segmentation-server-ops` skill. The clip JSON the runner writes into its
work folder holds the filled-in values; it is not kept.

## steps.json (written by Viking)

    [ {"step": 0, "op": "open", "frame": 1, "caption": null},
      {"step": 1, "op": "caption", "frame": 1, "caption": "Cell 180 in RC1"}, ... ]

`frame` is the 1-based index of the first frame the step produced (or, for steps with no frames, of the next
frame). `caption` is the caption in force at that step. Captions go only in the WebVTT the runner builds from the
`caption` steps and `fps`; Viking does not draw them into the frames.
