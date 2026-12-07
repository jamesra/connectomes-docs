---
page-kind: how-to
sources:
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/vikingxml.py at release 1.7.35 (VikingXML Section Path, Transform Path, Pyramid Path and Level Path, Tileset path, FilePrefix, CoordFormat, Level path; StosGroup zip at {Block}/{group}.zip; stos path is the bare file name)"
  - "Viking-Net4.8:Clients/VolumeModel/Volume.cs (LoadHTTPAsync; FetchStosZip from {path}/{zip}; LoadStos falls back to {path}/{stos} and then {Block}/{group}/{stos})"
  - "Viking-Net4.8:Clients/VolumeModel/TilesToSectionMapping.cs (.mosaic fetched with If-Modified-Since, revalidated against the server's Last-Modified)"
  - "Viking-Net4.8:Clients/Common/ConditionalGet.cs (If-Modified-Since from the server's own Last-Modified; nginx answers 304 only on an exact match)"
  - "Viking-Net4.8:Clients/VolumeModel/TileGridMapping.cs and MappingBase.cs (tile address {path}/{section}/{tileset}/{level}/{file})"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.35 (sha256:d1072b325358, rsync 3 at /usr/bin/rsync), 2026-12-06: TEMAlign on a copy of the Nornir tutorial volume; the rsync filter below copied 89 MB of 100 MB; served by python3 -m http.server (in that image) and nginx:stable-alpine in --rm containers; the check script found 0 problems, then a MISSING tile after one was moved away and TIME DIFFERS after a zip was touched; robocopy with /XF VolumeData.* /XD logs also gave 0 problems"
  - "If-Modified-Since tests on the same copy, 2026-12-06: python http.server answered 304 to the file's date and to any later date, 200 to an earlier one; nginx answered 304 only to the exact date"
---

# Publish a volume folder to the web server

Copy a built volume from the build disk to the folder a web server serves, with each file's time kept, and check
what the server now hands to Viking.

Viking never reads the build disk. It downloads the {term}`VikingXML`, each {term}`StosGroup` zip, every section's
`.mosaic` files and the image tiles from the web server, and keeps copies on the annotator's computer. It decides
whether its copy of a `.mosaic` (and, from Viking 1.2.153, of a tile) is current from the server's `Last-Modified`,
which is the file's time on the server's disk. So the copy must keep file times:

- A copy that stamps every file with the time of the copy makes every annotator's Viking download every transform
  and tile again. Nothing is wrong afterwards, but a large volume is slow for everyone for a while.
- A file put back with an **older** time (a restored section, a rolled-back registration) may not be noticed at all.
  A server that answers "not modified" whenever its file is older than the client's copy (`python -m http.server`
  does) lets annotators keep the newer, wrong copy: tissue that does not match the annotations drawn on it. nginx
  compares the date exactly and does notice.

If the web server serves the build folder itself, there is nothing to copy: skip to step 3.

## Before you start

- No pipeline is running on the volume (the [dashboard](watch-builds-on-the-dashboard.md), or `tmux ls` in the
  build appliance). A copy taken during `CreateVikingXML` can pair a new VikingXML with an old zip.
- The VikingXML files name the address you publish at (`path`): set by `-Host` or an `About.xml`
  ([Move a volume to new web hosting](move-a-volume-to-new-web-hosting.md), step 2;
  [How About.xml works](../explanation/how-about-xml-works.md)). Check it:

  ```bash
  grep -o '<Volume [^>]*>' "$VOL/SliceToVolume.VikingXML" | grep -o ' path="[^"]*"'
  ```

- `VOL` is the volume folder, `WEB` the folder the web server serves for this volume:

  ```bash
  VOL=/storage4/Volumes/MyVolume
  WEB=/srv/www/MyVolume
  ```

## What the server needs

| Serve | Why |
|---|---|
| `*.VikingXML` in the volume folder | The file annotators open |
| `<block>/*.zip`, for example `TEM/SliceToVolume1.zip` | The registrations, one zip per StosGroup |
| `<block>/<group>/*.stos` | Viking's fallback when a zip cannot be read |
| `<block>/<section>/<channel>/*.mosaic` | Where each tile sits in its section |
| `.../TilePyramid/` and `.../Tileset/` folders | The images |

Everything else stays on the build disk: `VolumeData.xml` files, `VolumeData.db`, the `Images` folders the build
works from, raw tiles, `.idoc` files and logs. The reports (`MosaicReport.html`, `VolumeReport.html` and their
folders) and `Registered/` are for people, not Viking; copy them if you want them on the web.

## 1. Copy the images and transforms

In the build appliance (it has `rsync` from Nornir 1.7.34) or on any Linux host:

```bash
rsync -rt --prune-empty-dirs \
  --exclude='VolumeData.*' \
  --include='*/' --include='/*/*.zip' --include='/*/*/*.stos' --include='*.mosaic' \
  --include='**/TilePyramid/**' --include='**/Tileset/**' \
  --exclude='*' "$VOL/" "$WEB/"
```

`-t` keeps file times; `-r` copies folders. The filter leaves out the VikingXML files on purpose: they go last, in
step 2, so a Viking that opens the volume during the copy never reads a VikingXML that names files not yet there.
On the tutorial volume this copied 89 MB of 100 MB; on a real volume the saving is larger, because raw tiles and
the build's `Images` folders stay behind.

On Windows, `robocopy` keeps times with `/COPY:DAT`; it cannot pick folders by pattern, so copy everything but the
build's own files:

```powershell
robocopy D:\Volumes\MyVolume \\webserver\www\MyVolume /E /COPY:DAT /DCOPY:T /R:1 /W:1 `
  /XF VolumeData.* *.VikingXML /XD logs
```

`robocopy` exit codes 0 to 7 mean success; 8 and above mean a file failed.

Do not add `--delete` (or robocopy `/MIR`): a tile or zip that a rebuild no longer writes would vanish from under
annotators who still have the volume open.

## 2. Copy the VikingXML files last

```bash
rsync -t "$VOL"/*.VikingXML "$WEB/"
```

On Windows: `robocopy D:\Volumes\MyVolume \\webserver\www\MyVolume *.VikingXML /COPY:DAT`.

## 3. Check what is served

Save this as `check_published_volume.py`. It reads the VikingXML from the server, then sends a `HEAD` request for
each group zip, one `.stos` per group, every `.mosaic`, and the first tile of every pyramid and tileset level. With
the volume folder as the second argument it also compares each `Last-Modified` with the local file's time.

% check: skip needs a volume served over HTTP and its local folder
```python
import os, sys, urllib.request, urllib.error
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime

VIKINGXML = sys.argv[1]                            # the URL annotators open
LOCAL = sys.argv[2] if len(sys.argv) > 2 else None  # the volume folder it was copied from, or nothing


def head(url):
    request = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "publish-check"})
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            return response.status, response.headers.get("Last-Modified")
    except urllib.error.HTTPError as e:
        return e.code, None


def get_text(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "publish-check"}),
                                timeout=60) as response:
        return response.read().decode("utf-8", "replace")


problems = 0


def check(rel):
    """HEAD one volume-relative file; compare its Last-Modified with the local copy's time."""
    global problems
    status, modified = head(f"{host}/{rel}")
    note = ""
    if status != 200:
        problems += 1
        note = "  MISSING"
    elif LOCAL and modified:
        local = os.path.join(LOCAL, *rel.split("/"))
        if os.path.isfile(local):
            served = parsedate_to_datetime(modified).timestamp()
            if abs(served - int(os.path.getmtime(local))) > 1:
                problems += 1
                note = "  TIME DIFFERS from the local file"
    print(f"{status} {modified or '-':31} {rel}{note}")


xml_text = get_text(VIKINGXML)
volume = ET.fromstring(xml_text)
host = (volume.get("path") or VIKINGXML.rsplit("/", 1)[0]).rstrip("/")
print(f"VikingXML {VIKINGXML}, images from {host}")
check(VIKINGXML.rsplit("/", 1)[1])

for group in volume.iter("StosGroup"):
    zip_rel = group.get("zip")
    check(zip_rel)
    folder = zip_rel.rsplit("/", 1)[0] + "/" + group.get("Name")
    first = group.find("stos")
    if first is not None:
        check(f"{folder}/{first.get('path')}")

for section in volume.iter("Section"):
    spath = section.get("Path")
    for transform in section.findall("Transform"):
        check(f"{spath}/{transform.get('Path')}")
    used = [t for t in section.findall("Transform") if t.get("UseForVolume") == "true"]
    first_tile = None
    if used:
        lines = get_text(f"{host}/{spath}/{used[0].get('Path')}").splitlines()
        first_tile = lines[lines.index("image:") + 1].strip() if "image:" in lines else None
    for pyramid in section.findall("Pyramid"):
        for level in pyramid.findall("Level"):
            if first_tile:
                check(f"{spath}/{pyramid.get('Path')}/{level.get('Path')}/{first_tile}")
    for tileset in section.findall("Tileset"):
        fmt = tileset.get("CoordFormat", "03d")
        name = f"{tileset.get('FilePrefix')}X{0:{fmt}}_Y{0:{fmt}}{tileset.get('FilePostfix')}"
        for level in tileset.findall("Level"):
            check(f"{spath}/{tileset.get('path')}/{level.get('path')}/{name}")

print(f"\n{problems} problem(s)")
```

Run it from a computer that reaches the server the way annotators do, with the local folder if that computer can
read it:

```bash
python3 -I check_published_volume.py https://<image server>/MyVolume/SliceToVolume.VikingXML "$VOL"
```

On the tutorial volume it printed, in part:

```text
VikingXML http://localhost:8121/volume/SliceToVolume.VikingXML, images from http://localhost:8121/volume
200 Mon, 07 Dec 2026 03:11:43 GMT   SliceToVolume.VikingXML
200 Mon, 07 Dec 2026 03:11:43 GMT   TEM/SliceToVolume1.zip
200 Mon, 07 Dec 2026 03:11:42 GMT   TEM/SliceToVolume1/696-695_ctrl-TEM_Leveled_map-TEM_Leveled.stos
200 Mon, 07 Dec 2026 02:22:53 GMT   TEM/0695/TEM/Grid_Cel128_Mes8_Mes8_Thr0.25_it10_sp4.mosaic
200 Mon, 07 Dec 2026 02:22:53 GMT   TEM/0695/TEM/Quantized/TilePyramid/001/000.png
200 Mon, 07 Dec 2026 02:22:53 GMT   TEM/0695/TEM/Quantized/Tileset/001/Quantized_X000_Y000.png

0 problem(s)
```

`Last-Modified` is in GMT; the script compares it with the local time as a moment, so time zones do not matter.
Run it once for each VikingXML you publish (`SliceToVolume`, `Grid32`).

## 4. Check the group zips byte for byte

The zip is what Viking reads for the registration
([What CreateVikingXML writes](../explanation/what-createvikingxml-writes-and-when-it-rewrites.md)). A served zip
must be the same file as the one on the build disk:

```bash
for g in SliceToVolume1 SliceToVolumeLinear1 Grid32; do
  echo "$g $(curl -s https://<image server>/MyVolume/TEM/$g.zip | sha256sum | cut -c1-16) $(sha256sum < "$VOL/TEM/$g.zip" | cut -c1-16)"
done
```

The two hashes on each line must match. To see which `.stos` files a zip holds and their times, use the script on
[Check that a restored registration reached the server](check-that-a-restored-registration-reached-the-server.md).

## Rehearse on a local copy

Try the copy and the check on a copy of a small volume before touching a real web server, for example a small
volume you built up to `TEMAlign`. From PowerShell, with `T` a scratch folder and the volume copied to `$T\web\volume` as in steps 1 and 2:

```powershell
docker run --rm -d --name publish-test -p 8000:80 -v "${T}\web:/usr/share/nginx/html:ro" nginx:stable-alpine
python -I check_published_volume.py http://localhost:8000/volume/SliceToVolume.VikingXML "$T\volume"
docker stop publish-test
```

`--rm` removes the container when it stops. `python3 -m http.server` in the Nornir image, as in the tutorial, works
too, but it answers "not modified" to any date later than the file's, so it hides the older-file case that nginx
shows.

## Troubleshooting

| Message or symptom | Cause | Fix |
|---|---|---|
| `404 - <file>  MISSING` | The file was not copied: a filter left it out, or step 1 did not finish. | Run step 1 again; it copies only what is missing or changed. |
| `TIME DIFFERS from the local file` | The file was copied without its time (`cp` without `-p`, `scp` without `-p`, Explorer, a zip). | Run step 1 again: `rsync -t` and `robocopy /COPY:DAT` copy a file whose time differs again, with its time. |
| The check prints `images from` an old address | The VikingXML `path` names another server. | Write it again with `-Host` ([Move a volume to new web hosting](move-a-volume-to-new-web-hosting.md), step 2), then step 2 here. |
| The two hashes in step 4 differ | The server serves an older zip, or step 1 ran before `CreateVikingXML` finished. | Run steps 1 and 2 again, then step 4. |
| `HTTP Error 404` on the VikingXML itself | Step 2 was skipped, or the URL names the wrong folder. | Step 2; open the folder URL in a browser to see what the server lists. |
| Viking still shows the old registration or tiles after a correct publish | Viking was open during the publish, or (Viking before 1.2.157) the annotator's cache holds newer copies. | [Check that annotators' Viking caches match the server](check-annotators-viking-caches-after-a-registration-change.md); [Clear Viking's image cache](clear-vikings-image-cache.md). |
