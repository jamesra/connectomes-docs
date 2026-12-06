# Viking clip spec and record mode (draft for the Viking Client agent)

Clips are written as YAML in `clips/*.yaml`. `runner.py` converts one to JSON and runs

    Viking.exe --demo --record <clip.json> --out <dir>

Viking runs hidden (no input injection, no visible desktop, anonymous Read access), performs the steps, renders
every viewer frame to `<dir>\frames\frame_000001.png`, `frame_000002.png`, ... (1-based, six digits, the viewer
size from the clip, via the existing ScreenshotRenderTarget), writes `<dir>\steps.json`, and exits 0.
Exit codes: 0 ok, 2 bad clip JSON, 3 step failed (message on stderr). Unknown `--record` must fail non-zero with
"unknown option --record" so the runner can report that Viking is too old.
Before each frame is written Viking waits until the visible tiles are loaded (timeout 60 s per frame, then fail).

## clip.json

    {
      "name": "open-rc1",
      "volume": "RC1",                 // volume name or endpoint URL, as in viking://open?volume=
      "fps": 30,
      "width": 1280, "height": 720,    // viewer render size in pixels
      "steps": [ <step>, ... ]
    }

## Steps (each object has exactly one `op`)

| op        | fields                          | meaning                                                                    |
|-----------|---------------------------------|----------------------------------------------------------------------------|
| `open`    | `location_id` OR `x`,`y`,`z`,`ds` | go to a location ID, or volume pixel x,y, section z, downsample ds (as `viking://open?location=`); emits no frame |
| `section` | `delta` (int, +n or -n)         | change section by n; one frame per section passed                          |
| `pan`     | `dx`, `dy` (volume pixels), `frames` | move the view smoothly over N frames (linear)                        |
| `zoom`    | `ds` (target), `frames`         | change downsample smoothly (log-linear) over N frames; ds smaller = closer |
| `hold`    | `frames`                        | write N frames of the unchanged view                                       |
| `caption` | `text` (string, may be empty)   | caption for the frames that follow, until the next caption; empty clears it; no frame of its own |

`open` writes the first frame only when followed by `hold`, `pan`, `zoom` or `section`; clips should start with
`open` then `hold`.

## steps.json (written by Viking)

    [ {"step": 0, "op": "open", "frame": 1, "caption": null},
      {"step": 1, "op": "caption", "frame": 1, "caption": "Cell 180 in RC1"}, ... ]

`frame` is the 1-based index of the first frame the step produced (or, for steps with no frames, of the next
frame). `caption` is the caption in force at that step. The runner builds WebVTT from the `caption` steps and
`fps`; Viking does not burn captions into the frames.
