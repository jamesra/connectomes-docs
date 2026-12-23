---
page-kind: how-to
sources:
  - "Viking-Net4.8:Clients/VolumeModel/Volume.cs (LoadHTTPAsync: VikingXML at every open; QueueStosGroupAsync and FetchStosZip: each group zip at every open, a cached member replaced only when its write time is older than the zip entry's, read in local time; LoadStos reads the cached member)"
  - "Viking-Net4.8:Clients/VolumeModel/Volume.cs at 24ed20409, 2026-12-06, Viking 1.2.157 (UpdateCachedStosEntry: a cached member is replaced when its bytes differ, stamped with the current UTC time; Global.OldestValidStosDerivedCache rebuilds stos-derived caches once)"
  - "Viking-Net4.8:Clients/VolumeModel/VolumePaths.cs (<cache>/<volume>/StosZip/<StosGroup>, Stos folder with .stos and .stos_bin)"
  - "Viking-Net4.8:Clients/VolumeModel/SectionToVolumeMapping.cs (<name> <transform>_stos.cache used only when not older than the .stos and the mosaic)"
  - "Viking-Net4.8:Geometry/Global.cs (IsCacheFileValid: a cache file is valid when no input is newer than it)"
  - "Viking-Net4.8:Clients/VolumeModel/TilesToSectionMapping.cs and Clients/Common/ConditionalGet.cs (mosaic transforms revalidated with If-Modified-Since at every open)"
  - "Viking-Net4.8 FetchStosZip with one folder per group since 031548862 (2026-09-16), in the signed 1.2.152 release"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/vikingxml.py at release 1.7.35 (zip rewritten only when a member .stos is newer)"
  - "The script below, run on a workstation against RC1 (https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML), 2026-12-06; a cached member's write time equalled its zip entry's time read in local time"
---

# Check that annotators' Viking caches match the server after a registration change

What each annotator does on their own computer after the operators change a volume's registration, and a read-only
script that shows whether that computer will load the registration the server now serves.

Viking keeps every `.stos` file it downloads in its cache. From Viking 1.2.157 it replaces a cached file whenever
the server's copy has different contents; older builds keep using it unless the server's copy is newer
([What CreateVikingXML writes and when it rewrites](../explanation/what-createvikingxml-writes-and-when-it-rewrites.md)).
An annotator whose Viking holds the old registration sees cells drift between sections, and every location they
save gets its volume position in the old frame
([Roll back a SliceToVolume1 rebuild](roll-back-a-slicetovolume1-rebuild-after-positions-were-refreshed.md), step 1).
The annotations themselves are stored on the mosaic and are not moved.

The script changes nothing on the server or the computer. Clearing the cache (step 4) deletes only downloaded
transforms; bookmarks, settings and annotations stay.

## Before you start

- The server must already serve the new registration. Check that first, for any change, not only a restore:
  [Check that a restored registration reached the server](check-that-a-restored-registration-reached-the-server.md),
  steps 1 and 2.
- Know which kind of change it was (table in step 1).
- Python 3 on the computers you check. Only its standard library is used. On Windows without Python:
  `winget install Python.Python.3.12`, then open a new PowerShell.

## 1. Decide what annotators must do

| Change | Viking on its own | Annotators must |
|---|---|---|
| A new or re-run registration: {term}`TEMAlign` again, a pair fixed in Pyre, a new {term}`leaf section` | Loads it at the next open: the zip's files differ from the cached ones | Close Viking and open the volume again |
| A registration restored from a backup, or `.stos` files copied in with older times | Viking 1.2.157 and later load it at the next open. Older builds keep the cached files, because they are newer than the server's | 1.2.157 and later: close Viking and open the volume again. Older: close Viking, clear the transform cache (step 4), open again |
| `DefaultStosGroup` changed in the VikingXML | Reads the VikingXML at every open | Close Viking and open the volume again |
| A section's mosaic replaced | Checks mosaic files against the server at every open | Follow [Replace a section's mosaic](replace-a-section-mosaic.md) and [Clear Viking's image cache](clear-vikings-image-cache.md) |

A Viking that stays open never reloads the registration: closing it is the step that matters. VikingAU and Viking
Test use the same cache folder (`%LOCALAPPDATA%\Viking\Cache\<volume>`), so the same rules apply to them.

## 2. Tell the annotators

Use the notice shape in [Tell users about a change](tell-users-about-a-change.md), where your annotators read notices, naming the
volume. Send it before the change if you can (stop tracing), and again when the server serves the new registration.
For example:

% check: skip message text, not a command
```text
Registration change: RC1 sections re-registered, Monday 7 December, done 14:00 Pacific.
Affects: RC1.
You need to: close Viking and open RC1 again. Do not keep tracing in a Viking that was open before 14:00.
```

For a restore, the last line is: `close Viking, clear the transform cache (link to step 4 of this page), then open
RC1 again`, while anyone still runs Viking before 1.2.157; on 1.2.157 and later closing and opening again is enough.
Leave out host names and file names.

## 3. Run the check on the annotator's computer

Copy this into a file, put the addresses of the volumes the annotator opens at the top (Viking shows each one under
**Selected URL:** when you pick the volume, [Connect to a volume](connect-to-a-volume.md)), and run it with
`python -I check_viking_cache.py`. Viking can stay open; the script only reads.

% check: run
```python
import io, os, time, urllib.request, zipfile
import xml.etree.ElementTree as ET
from datetime import datetime

# The volume addresses you open in Viking (shown under "Selected URL:"), one per line.
VIKINGXMLS = [
    "https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML",
]
CACHE = os.path.join(os.environ.get("LOCALAPPDATA", ""), "Viking", "Cache")


def get(url):
    request = urllib.request.Request(url, headers={"User-Agent": "viking-cache-check"})
    with urllib.request.urlopen(request, timeout=120) as response:
        return response.read(), response.headers.get("Last-Modified")


def entry_time(info):
    """A zip member's time as Viking reads it: the stored clock time, in this computer's time zone."""
    return time.mktime(info.date_time + (0, 0, -1))


def local(t):
    return datetime.fromtimestamp(t).strftime("%Y-%m-%d %H:%M")


for address in VIKINGXMLS:
    text, modified = get(address)
    root = ET.fromstring(text)
    volume = root if root.tag == "Volume" else root.find("Volume")
    name, host = volume.get("Name"), volume.get("path").rstrip("/")
    folder = os.path.join(CACHE, name)
    print(f"{address}\n  written {modified}; volume {name}; cache {folder}")
    if not os.path.isdir(folder):
        print("  This computer has no Viking cache for this volume: the next open downloads everything.\n")
        continue

    oldest = None
    for group in volume.iter("StosGroup"):
        group_name, zip_path = group.get("Name"), group.get("zip")
        if not zip_path:
            print(f"  {group_name}: no zip in the VikingXML; Viking downloads its .stos files one by one")
            continue
        data, zip_modified = get(f"{host}/{zip_path}")
        archive = zipfile.ZipFile(io.BytesIO(data))
        members = [i for i in archive.infolist() if not i.is_dir()]
        cached_dir = os.path.join(folder, "StosZip", group_name)
        same = kept = replaced = missing = 0
        for info in members:
            cached = os.path.join(cached_dir, info.filename)
            if not os.path.isfile(cached):
                missing += 1
            elif open(cached, "rb").read() == archive.read(info):
                same += 1
            elif os.path.getmtime(cached) < entry_time(info) - 1:
                replaced += 1   # every Viking replaces a cached copy older than the zip's member
            else:
                kept += 1       # same age or newer: 1.2.157 and later replace it, older Viking keeps it
        newest = max(entry_time(i) for i in members)
        first = min(entry_time(i) for i in members)
        oldest = first if oldest is None else min(oldest, first)
        print(f"  {group_name}: zip {zip_path} ({zip_modified}), {len(members)} .stos, newest {local(newest)}")
        print(f"    same as the server {same}; differ, replaced at next open {replaced}; "
              f"differ, KEPT by Viking before 1.2.157 {kept}; not cached {missing}")
        if kept:
            print("    -> STALE before 1.2.157: Viking 1.2.157 and later load the server's registration at the "
                  "next open; older Viking keeps the cached one. Update Viking or clear its transform cache.")
        elif replaced or missing:
            print("    -> Viking loads the server's registration at the next open.")
        else:
            print("    -> current.")

    compiled = [os.path.join(folder, f) for f in os.listdir(folder) if f.endswith("_stos.cache")]
    stos_dir = os.path.join(folder, "Stos")
    if os.path.isdir(stos_dir):
        compiled += [os.path.join(stos_dir, f) for f in os.listdir(stos_dir)]
    if compiled:
        times = [os.path.getmtime(f) for f in compiled]
        stale = sum(t < oldest for t in times) if oldest else 0
        print(f"  compiled transform files: {len(compiled)}, written {local(min(times))} to {local(max(times))}; "
              f"{stale} older than every .stos above (Viking rebuilds those at the next open)")
    else:
        print("  compiled transform files: none")
    print()
```

It downloads each VikingXML and each group zip (about 5 MB per group on RC1) and compares every `.stos` in the zip,
byte for byte, with the copy in this computer's cache. On one workstation on 2026-12-06 it printed:

```text
https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML
  written Thu, 03 Dec 2026 03:05:42 GMT; volume RC1; cache C:\Users\<you>\AppData\Local\Viking\Cache\RC1
  SliceToVolume1: zip TEM/SliceToVolume1.zip (Thu, 03 Dec 2026 03:05:30 GMT), 344 .stos, newest 2026-12-03 03:05
    same as the server 344; differ, replaced at next open 0; differ, KEPT by Viking before 1.2.157 0; not cached 0
    -> current.
  SliceToVolumeLinear1: zip TEM/SliceToVolumeLinear1.zip (Thu, 03 Dec 2026 03:05:31 GMT), 344 .stos, newest 2026-12-03 03:05
    same as the server 344; differ, replaced at next open 0; differ, KEPT by Viking before 1.2.157 0; not cached 0
    -> current.
  compiled transform files: 690, written 2026-09-12 00:44 to 2026-11-06 15:01; 690 older than every .stos above (Viking rebuilds those at the next open)
```

**Compiled transform files** are Viking's own working copies (`Stos\` and `*_stos.cache` in the volume's cache
folder). Viking uses one only while it is not older than the `.stos` it came from, so they follow the cached
`.stos` files by themselves. Viking 1.2.157 and later stamp each `.stos` they replace with the current time, so this
holds after a restore too, and they rebuild once every compiled file written before 7 December 2026. In older
builds a restore leaves them current (step 4).

## 4. Read the result and clear the cache if needed

| The script prints | Means | Do |
|---|---|---|
| `-> current.` for every group | This computer loads what the server serves | Close Viking and open the volume again if it was open during the change |
| `-> Viking loads the server's registration at the next open.` | Cached files are older than the server's, or missing | Close Viking and open the volume again |
| `-> STALE before 1.2.157: ...` (`KEPT by Viking before 1.2.157` above 0) | Cached files differ from the server's and are not older. Viking 1.2.157 and later replace them at the next open; older builds keep them | 1.2.157 and later: close Viking and open the volume again. Older: close Viking, clear the transform cache, run the script again |
| `This computer has no Viking cache for this volume` | Viking never opened this volume here, or under another name | Nothing; check that the address is the one the annotator opens |
| Viking before 1.2.157, after a restore: `compiled transform files` written after the change you undid, and not all `older than every .stos above` | Working copies built from the undone registration; that Viking still treats them as current | Clear the transform cache, or update Viking |

To clear the transform cache, close Viking (and VikingAU) and run the commands in
[Roll back a SliceToVolume1 rebuild](roll-back-a-slicetovolume1-rebuild-after-positions-were-refreshed.md), step 3,
item 1, with the volume's name. Image tiles, bookmarks and settings are not touched. Then run the script again:
every group should print `-> Viking loads the server's registration at the next open.` and
`compiled transform files: none`. After the annotator opens the volume once, every group prints `-> current.`

## Troubleshooting

| What you see | Cause | What to do |
|---|---|---|
| `urllib.error.HTTPError: HTTP Error 404: Not Found` | The address is wrong, or the VikingXML names a zip the server does not have | Open the address in a browser; for a missing zip, see [Check that a restored registration reached the server](check-that-a-restored-registration-reached-the-server.md), step 2 |
| `urllib.error.URLError: <urlopen error [SSL: CERTIFICATE_VERIFY_FAILED] ...>` | Python does not trust the network's certificates (some managed networks inspect HTTPS) | Run it from another network, or ask the computer's IT for their certificate setup; do not turn checking off |
| `AttributeError: 'NoneType' object has no attribute 'rstrip'` | The VikingXML has no `path` (the volume's web address) | The operators fix the file ([Move a volume to new web hosting](move-a-volume-to-new-web-hosting.md)) |
| `STALE` again after clearing | Viking or VikingAU was still running and wrote the files back, or another volume name shares the folder | Close every Viking window, clear again |
| Every annotator shows `-> current.` but cells still drift | The server itself serves the old registration (the zip was not rewritten) | [Check that a restored registration reached the server](check-that-a-restored-registration-reached-the-server.md); then [update volume positions](update-volume-positions.md) if the change moved sections |
