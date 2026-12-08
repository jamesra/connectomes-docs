---
page-kind: how-to
sources:
  - connectomes-docs:media/scripts/anim_common.py (Movie: caption, frame, hold, close; WebM, MP4, still, WebVTT; CAPTION_BAND, CAPTION_PX, MAX_BYTES, find_ffmpeg)
  - connectomes-docs:media/scripts/anim_grid_refine.py (a Movie user: --out-dir, --manifest-snippet)
  - connectomes-docs:media/scripts/nornir_pipeline_movie.py (frames drawn by hand: burned-in caption band, write_vtt, STILL_STAGE)
  - connectomes-docs:media/scripts/viking_clips/runner.py (build_vtt, encode, poster.png, MAX_BYTES, manifest_entries with release_tag None)
  - connectomes-docs:media/scripts/viking_clips/SPEC.md (caption step, poster_frame, sizing)
  - connectomes-docs:media/scripts/viking_clips/clips/find-a-cell.yaml
  - connectomes-docs:source/explanation/nornir-tem-pipeline.md (the video block and its text version)
  - connectomes-docs:source/_static/site.css (video width and background)
  - connectomes-docs:scripts/check_a11y.py (errors only; the media notices are dropped)
  - connectomes-docs:.cursor/skills/docs-improve-loop/gates.md (gate 8 Accessible; Media: under 30 s, no audio, still fallback)
  - "Checked 2026-12-07: the movie check below run on a full build of the site; pa11y run with warnings and notices on index.html, explanation/nornir-tem-pipeline.html and how-to/find-a-cell.html"
---

# Add captions and a still image to a movie on this site

Give a movie on this site the parts every reader needs: captions, a still image, two video formats and a text
version, and check them before you push.

A reader who can't hear, can't see the movie, has a slow link or a browser that can't play it still has to get what
the movie shows. Gate 8 of the docs loop
([gates.md](https://github.com/jamesra/connectomes-docs/blob/main/.cursor/skills/docs-improve-loop/gates.md))
asks for captions and a still image on every movie. The site's accessibility check doesn't test either (see step 6),
so this page is the check. Making the figure files, uploading them and the manifest are in
[Add or replace a scripted figure on this site](add-or-replace-a-scripted-figure-on-this-site.md); this page covers
what is special about movies.

## What a movie needs

| Part | File | Why |
|---|---|---|
| MP4 (H.264) | `<name>.mp4` | Plays in every browser, Safari on the iPad included. |
| WebM (VP9) | `<name>.webm` | Smaller for the same quality; browsers that play it pick it first. |
| Still image | `<name>-still.png` | Shown before the movie plays, and in place of it where it can't play. |
| Captions | `<name>.vtt` (WebVTT) | The words of the movie, for the player's caption button. |
| Text version | a paragraph after the movie on the page | Everything the movie shows, in words, for screen readers and search. |

Keep each movie under 30 seconds and without sound (gate "Media"). The scripts below hold each file under about
3 MB.

## 1. Make the four files from a script

Every movie is made by a script; pick the one that matches yours. Each writes all four files in one run, with the
same base name.

- **A recording of Viking.** Write a clip spec in `media/scripts/viking_clips/clips/` (format in
  [SPEC.md](https://github.com/jamesra/connectomes-docs/blob/main/media/scripts/viking_clips/SPEC.md)). A
  `caption` step sets the caption for the frames that follow, until the next one; an empty `text` clears it.
  `poster_frame` picks the still (1-based frame number); without it the still is the last frame. Viking doesn't
  draw the captions into the frames: they exist only in the `.vtt`. Then record it on a Windows computer with
  Viking:

  ```bash
  python media/scripts/viking_clips/runner.py find-a-cell --out <folder> --manifest-snippet <folder>/find-a-cell.json
  ```

- **A matplotlib animation** (the Nornir algorithm movies). Use the `Movie` class in `media/scripts/anim_common.py`:
  call `movie.caption(text)` where a new caption starts, then `movie.frame()` or `movie.hold(seconds)`;
  `movie.close()` writes the WebM, MP4, the last frame as the still, and the `.vtt` from the captions.
  `anim_grid_refine.py` is a complete example; it also draws each caption into a band at the top of the frame.

  ```bash
  python media/scripts/anim_grid_refine.py --out-dir <folder> --manifest-snippet <folder>/grid-refine.json
  ```

- **Frames you draw yourself.** Copy what `media/scripts/nornir_pipeline_movie.py` does: draw the caption into a
  white band above the picture, pipe the frames to ffmpeg once per format, save the frame that best shows the
  result as the still, and write the same captions to a `.vtt` (`write_vtt`).

The scripts find ffmpeg on `PATH`, or else the copy in the `imageio-ffmpeg` package.

## 2. Write captions that work

The captions say what changes in the picture and why it matters for tracing, in the words a reader would use. They
are not a narration of mouse moves.

- One caption per step of the movie, held long enough to read it twice; shorten the words before
  you shorten the hold.
- At most four lines at the movie's width. `anim_common.py` uses 30 px type in an 800 px frame, so a caption stays
  about 16 px tall on a 420 px phone.
- Captions drawn into the frames go **above** the picture: the player's controls cover the bottom of a paused movie.
- Name the volume and sections in the text version, not in every caption.

The `.vtt` the scripts write looks like this (from `find-a-cell.vtt`):

```text
WEBVTT

1
00:00:00.000 --> 00:00:01.000
Start somewhere else in RC1

2
00:00:01.000 --> 00:00:03.000
F11, type the structure number: 180
```

## 3. Choose the still image

The still is what most readers see first, and all that a reader sees whose browser can't play the movie. Pick the
frame that shows the result, with its caption: for the Nornir pipeline movie it is the last stage, every section
joined in one volume. In a Viking clip set `poster_frame`; in a script of your own, save that frame. Then check the
still for colour-blind readers like any figure:
[Check a Viking or Pyre screenshot for colour-blind readers](check-a-viking-or-pyre-screenshot-for-colour-blind-readers.md).

## 4. Upload the files and add their manifest entries

Follow steps 4 to 6 of [Add or replace a scripted figure on this site](add-or-replace-a-scripted-figure-on-this-site.md)
for all four files. A movie has four entries, one per file, each with its own `alt`:

- the WebM and MP4: what the movie shows, its length, and that it has captions;
- the still: what that frame shows;
- the `.vtt`: "Captions of the ... movie in WebVTT."

`--manifest-snippet` writes the four entries for you. The Viking clip runner leaves `release_tag` empty (`null`):
fill in the release you uploaded to, or `fetch_media.py` stops with `has no release_tag`.

## 5. Put the movie on the page

Copy this block (from [How Nornir builds a volume](../explanation/nornir-tem-pipeline.md)) and change the four
paths. Keep the attributes: `muted` and no `autoplay`, `preload="none"` so the page doesn't download the movie until
it is played, and `poster` for the still. Change the `aria-label` to name your movie and say what it shows, and
keep "Text version below." at its end: a screen reader announces it as the movie's name.

````markdown
```{raw} html
<video controls muted playsinline preload="none" width="800" style="width:100%;height:auto" aria-label="Nornir TEM build movie: eight stages from import to slice to volume, each fading from the image before to the image after. Text version below." poster="../_static/figures/nornir-pipeline/nornir-pipeline-still.png">
  <source src="../_static/figures/nornir-pipeline/nornir-pipeline.webm" type="video/webm">
  <source src="../_static/figures/nornir-pipeline/nornir-pipeline.mp4" type="video/mp4">
  <track kind="captions" src="../_static/figures/nornir-pipeline/nornir-pipeline.vtt" srclang="en" label="English" default>
  Your browser cannot play this movie. The stages are described below.
</video>
```
````

Set `width` to the movie's own frame width. Then, directly after the block, write the text version: a paragraph
starting "Text version:" that says what the movie shows from start to end, and names the volume and sections. The
movies on [Find a cell](find-a-cell.md) are short examples.

## 6. Check the movie

1. Build the site with the figures fetched (step 1 of [Add or change a page on this site](contribute-to-this-site.md)).
2. Save this script outside the repository as `check_movies.py`, and run it on the build. It finds every `<video>` in
   the built pages and reports a missing still, format or captions track, a file the build doesn't hold, a captions
   file that isn't WebVTT, and captions that run past 30 seconds.

   % check: skip needs a built copy of the site in _build/html
   ```python
   import re
   import sys
   from html.parser import HTMLParser
   from pathlib import Path

   root = Path(sys.argv[1] if len(sys.argv) > 1 else "_build/html")


   class Videos(HTMLParser):
       def __init__(self):
           super().__init__()
           self.videos = []

       def handle_starttag(self, tag, attrs):
           a = dict(attrs)
           if tag == "video":
               self.videos.append({"poster": a.get("poster"), "types": [], "captions": None})
           elif self.videos and tag == "source":
               self.videos[-1]["types"].append((a.get("type"), a.get("src")))
           elif self.videos and tag == "track" and a.get("kind") == "captions":
               self.videos[-1]["captions"] = a.get("src")


   def seconds(t):
       h, m, s = t.split(":")
       return int(h) * 3600 + int(m) * 60 + float(s)


   problems = 0
   for page in sorted(root.rglob("*.html")):
       parser = Videos()
       parser.feed(page.read_text(encoding="utf-8"))
       for v in parser.videos:
           files = [v["poster"], v["captions"]] + [src for _, src in v["types"]]
           faults = [f"missing {name}" for name, ok in (
               ("poster", v["poster"]), ("captions track", v["captions"]),
               ("WebM source", any(t == "video/webm" for t, _ in v["types"])),
               ("MP4 source", any(t == "video/mp4" for t, _ in v["types"]))) if not ok]
           faults += [f"file not found: {f}" for f in files if f and not (page.parent / f).is_file()]
           vtt = page.parent / v["captions"] if v["captions"] else None
           if vtt and vtt.is_file():
               text = vtt.read_text(encoding="utf-8")
               ends = [seconds(e) for e in re.findall(r"--> (\d+:\d+:\d+\.\d+)", text)]
               if not text.startswith("WEBVTT") or not ends:
                   faults.append(f"{vtt.name} is not WebVTT with cues")
               elif ends[-1] > 30:
                   faults.append(f"{vtt.name} runs to {ends[-1]:.1f} s (limit 30 s)")
           for fault in faults:
               print(f"{page.relative_to(root).as_posix()}: {fault}")
           problems += len(faults)
   print(f"{problems} problems")
   sys.exit(1 if problems else 0)
   ```

   ```bash
   python <folder>/check_movies.py _build/html
   ```

   Each problem is one line, then the count. The site on 2026-12-07 gave:

   ```text
   explanation/nornir-tem-pipeline.html: nornir-pipeline.vtt runs to 33.6 s (limit 30 s)
   how-to/correct-a-registration-in-pyre.html: missing WebM source
   index.html: intro.vtt runs to 41.2 s (limit 30 s)
   3 problems
   ```

3. Run the accessibility check on the build:
   [Run the site's accessibility check and read its output](run-the-sites-accessibility-check-and-read-its-output.md).
   It reports errors only. For a `<video>`, pa11y gives only notices ("If this embedded object contains pre-recorded
   synchronised media ..., check that captions are provided ..."), which the script leaves out. A movie can pass it
   with no captions at all. It does catch contrast faults in the text around the movie.
4. Watch the movie in a browser through a local server, with the captions turned on, at 1280 px and 768 px wide:

   ```bash
   python -m http.server 8000 --bind 127.0.0.1 --directory _build/html
   ```

   Open `http://127.0.0.1:8000/` and the page. Check that each caption is on screen while its step plays, that the
   still shows before you press play, and that the text version says everything the movie shows.

## Troubleshooting

| Message | Cause | Fix |
|---|---|---|
| ``ffmpeg not found: put it on PATH or `pip install imageio-ffmpeg` `` | No ffmpeg for the script. | `pip install imageio-ffmpeg` in the Python that runs the script, or put ffmpeg on `PATH`. |
| `<folder>/<name>.webm is <n> bytes, over the 3000000-byte limit; shorten the clip` (Viking clip runner) | The clip is too long or too busy to fit 3 MB. | Fewer frames: shorter `hold` steps, or split it into two clips. |
| `<file> <n> bytes  OVER LIMIT` in the output of an `anim_*.py` script | The same limit; `anim_common.py` only warns. | Shorten the movie, or raise the script's `crf` values (smaller, softer files). |
| `AssertionError: H.264 4:2:0 needs an even frame size` | The figure's width or height in pixels is odd. | Make both even. |
| `fetch_media: <name> has no release_tag` | A runner snippet merged with `release_tag` still `null`. | Set it to the release you uploaded the files to. |
| Browser console: `Unsafe attempt to load URL file:///.../<name>.vtt from frame with URL file:///...` and no captions | The page was opened as a file; the browser won't load a captions track from a `file://` page. | Open it through the local server in step 6.4. |
| The movie plays but the caption button is missing | No `<track kind="captions">`, or its `src` path is wrong (the movie check reports `file not found`). | Fix the path; it is relative to the page, like `poster`. |

Tissue images on this page: RC1 ([Anderson et al. 2011](https://pmc.ncbi.nlm.nih.gov/articles/PMC3036568/)) and RC2 ([Marc et al. 2013](https://pubmed.ncbi.nlm.nih.gov/24016532/)).
