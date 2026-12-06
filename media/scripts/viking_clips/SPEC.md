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

1. `--viking <path>`, else `VIKING_EXE`: used even below 1.2.157, with a warning (dev builds such as
   `D:\src\git\Viking-Net4.8\Clients\Viking\Viking\bin\Debug\net48\Viking.exe`).
2. Viking Test, `%LOCALAPPDATA%\VikingTest\current\Viking.exe`, if 1.2.157 or later.
3. Viking, `%LOCALAPPDATA%\Viking\current\Viking.exe`, if 1.2.157 or later.

## clip.json

    {
      "name": "open-rc1",
      "volume": "https://.../SliceToVolume.VikingXML",   // the volume's VikingXML URL (a name cannot be looked up)
      "fps": 24,
      "width": 1280, "height": 720,    // render size in pixels
      "steps": [ <step>, ... ]
    }

The YAML may also hold `title` and `alt` (docs only; not sent to Viking).

Sizing: 1280x720 at 24 fps, 8-20 s per clip (192-480 frames). In a 420 px wide player the frame shows at a third
of its size, so keep labels at ds 16 or closer and zoom in (ds 4 or less) for membranes. The runner caps the encode
near 2.2 Mbit/s, so a 10 s clip is under about 3 MB per format.

Avoid revisiting a section in one clip: Viking 1.2.157 sometimes drew a revisited section without its neighbours'
annotations.

## Steps (each object has exactly one `op`)

| op        | fields                          | meaning                                                                    |
|-----------|---------------------------------|----------------------------------------------------------------------------|
| `open`    | `location_id` (optional `ds`) OR `x`,`y`,`z`,`ds` | go to a location ID, or volume pixel x,y, section z, downsample ds; emits no frame |
| `section` | `delta` (int, +n or -n)         | change section by n; one frame per section passed (follow with `hold` to show a section longer) |
| `pan`     | `dx`, `dy` (volume pixels), `frames` | move the view smoothly over N frames (linear), the last at the target |
| `zoom`    | `ds` (target), `frames`         | change downsample smoothly (log-linear) over N frames, the last at the target; ds smaller = closer |
| `hold`    | `frames`                        | 1 rendered frame plus N-1 copies of it                                     |
| `caption` | `text` (string, may be empty)   | caption for the frames that follow, until the next caption; empty clears it; no frame of its own |

Clips start with `open` then `hold`.

## steps.json (written by Viking)

    [ {"step": 0, "op": "open", "frame": 1, "caption": null},
      {"step": 1, "op": "caption", "frame": 1, "caption": "Cell 180 in RC1"}, ... ]

`frame` is the 1-based index of the first frame the step produced (or, for steps with no frames, of the next
frame). `caption` is the caption in force at that step. Captions go only in the WebVTT the runner builds from the
`caption` steps and `fps`; Viking does not draw them into the frames.
