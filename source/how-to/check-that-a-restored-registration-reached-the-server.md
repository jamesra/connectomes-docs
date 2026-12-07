---
page-kind: how-to
sources:
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/vikingxml.py (one zip per StosGroup at {Block}/{StosGroup}.zip, members at the archive root; a zip is rewritten only when a member .stos is newer than it or the member list changed; stos path is the basename)"
  - "nornir:nornir-buildmanager 6ecb35c and 29ec7fe, release 1.7.36 (umbrella b2575db): _stos_group_zip_is_fresh also compares each member's size and CRC32 with the current .stos, so restored older files rebuild the zip"
  - "Viking:Clients/VolumeModel/Volume.cs (QueueStosGroupAsync fetches {path}/{zip} at every open; FetchStosZip/UpdateCachedStosEntry since 5ff48469f, 2026-12-06 (Net4.8 24ed20409, Viking 1.2.157): a member is extracted when the cached copy is missing or its bytes differ, stamped with the current UTC time; before that, only when the cached copy was missing or older than the zip entry; LoadStos reads the cached member, else {path}/{stos path})"
  - "Viking:Clients/VolumeModel/VolumePaths.cs (<cache>/<volume>/StosZip/<StosGroup>)"
  - "Viking:Geometry/Transforms/TransformFactory.cs (ParseStos: a .stos file's time is its last-write time)"
  - "Viking:Servers/SectionCorrectionBuilder/StosFingerprint.cs (manifest section_fingerprints.<z>.stos = <transform type>:<last-write ticks, UTC>)"
  - "Viking:Servers/SectionCorrectionBuilder/CorrectionPublisher.cs (Volume.CreateAsync with the cache; volume_url from PublicVolumeUrl)"
  - "Viking:Servers/GrpcSectionCorrectionService/CorrectionRebuildRunner.cs (the service reads the context's VikingXML endpoint and stores it as volume_url; output {Corrections:RootDirectory}/{database}/{StosGroup})"
  - "Viking:Servers/SectionCorrection/CorrectionManifestDto.cs and SectionFingerprint.cs (manifest.json field names)"
  - "Viking:Servers/GrpcSectionCorrectionService/Dockerfile (aspnet base image, no TZ: the container runs in UTC)"
  - "RC1 VikingXML https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML and its group zips, read with the script below from James's workstation on 2026-12-06"
---

# Check that a restored registration reached the server

Confirm, read-only, that the volume server now serves the `.stos` files you restored, and find out whether Viking,
VikingAU and the section-correction service will load them or keep older copies.

Restoring a {term}`slice-to-volume transform` from a backup puts older files back
([Roll back a SliceToVolume1 rebuild after positions were refreshed](roll-back-a-slicetovolume1-rebuild-after-positions-were-refreshed.md)).
Two things can stop them from taking effect, and neither shows in Viking until a cell jogs:

- The server still serves the rebuilt copy, because a group zip was not restored with the `.stos` files. Viking
  reads the zip, not the files beside it.
- A program built before 2026-12-06 (Viking before 1.2.157) that opened the volume after the rebuild keeps its
  cached copy, because the cached copy is newer than the restored one. Newer builds replace a cached copy whose
  contents differ from the zip's, whatever its age.

A cell then sits in a frame that the stored volume positions and the {term}`correction set` do not match. The
annotations themselves are not moved.

Nothing on this page changes a server, a container or a cache. The fixes it points to do.

## What each program loads

| Program | Reads | Keeps its own copy when |
|---|---|---|
| Viking and VikingAU | The `<StosGroup zip="...">` zip named in the {term}`VikingXML`, fetched again at every open, from `<Volume path>/<zip>` | The cached member in `%LOCALAPPDATA%\Viking\Cache\<volume>\StosZip\<StosGroup>\` has the same contents as the zip's member ([Viking's local files](../reference/vikings-local-files.md)). Builds before 2026-12-06 (Viking before 1.2.157): the cached member is the same age as, or newer than, the zip's member |
| Section-correction service | The same zip, through the VikingXML address set as the {term}`annotation context`'s endpoint in Identity | Same rule as the Viking code it was built from, in its cache folder (`/cache/<volume>/StosZip/<StosGroup>/` in the container) |
| Nornir (`CreateVikingXML`) | Writes the zip from the group's `.stos` files | From Nornir 1.7.36: keeps the existing zip only when every member has the same size and contents (CRC32) as the group's `.stos` file. 1.7.35 and earlier: when no `.stos` file is newer than it and the member list is the same |

So the zip is what counts. A restore that brings back the `.stos` files but not the zip (`<block>/<StosGroup>.zip`,
for example `TEM/SliceToVolume1.zip`) leaves the rebuilt registration in the zip until `CreateVikingXML` runs again.
From Nornir 1.7.36 that run sees that the files differ from the zip's members and writes the zip again.
Nornir 1.7.35 and earlier keep the zip, because the restored files are older than it.

## Before you start

- The VikingXML address the annotators open, for example
  `https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML`.
- Python 3 on the computer you check from. These checks ran from James's workstation over the public HTTPS
  address, so they show what any computer outside the server's network is served.
- Optional: read access to the backup folder you restored from, to compare every file. From a workstation that is
  the share the build host writes to; you can also run the script on the build host, with the backup path there.

## 1. Read what the server serves

Copy this into a file, set the three lines at the top, and run it with `python -I check_restore.py`.
`BACKUP` is the folder that holds the backup's block folders (`$B` in
[Back up and roll back a whole volume](back-up-and-roll-back-a-volume.md), "Roll back"), or `None`.

% check: run
```python
import io, os, time, urllib.request, zipfile
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

VIKINGXML = "https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML"
BACKUP = None   # folder holding the backup's block folders (TEM/SliceToVolume1/*.stos), or None
SAMPLE = 3      # members per group compared with the .stos file the server serves on its own


def get(url):
    request = urllib.request.Request(url, headers={"User-Agent": "restore-check"})
    with urllib.request.urlopen(request, timeout=120) as response:
        return response.read(), response.headers.get("Last-Modified")


def zip_time(info):
    """A zip member's time, read as Viking reads it: in this computer's time zone."""
    return time.mktime(info.date_time + (0, 0, -1))


def stamp(t):
    return datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")


text, modified = get(VIKINGXML)
root = ET.fromstring(text)
volume = root if root.tag == "Volume" else root.find("Volume")
host = volume.get("path").rstrip("/")
print(f"VikingXML {VIKINGXML}\n  Last-Modified {modified}")
default = volume.get("DefaultStosGroup") or "(none: the first group)"
print(f"  volume {volume.get('Name')}, DefaultStosGroup {default}")
cache_root = os.path.join(os.environ.get("LOCALAPPDATA", ""), "Viking", "Cache", volume.get("Name"), "StosZip")

for group in volume.iter("StosGroup"):
    name, zip_rel = group.get("Name"), group.get("zip")
    listed = {s.get("path") for s in group.iter("stos")}
    print(f"\n{name}: {len(listed)} .stos listed, zip {zip_rel}")
    if not zip_rel:
        continue
    data, zip_modified = get(f"{host}/{zip_rel}")
    archive = zipfile.ZipFile(io.BytesIO(data))
    members = {i.filename: i for i in archive.infolist() if not i.is_dir()}
    times = [zip_time(i) for i in members.values()]
    print(f"  zip Last-Modified {zip_modified}; {len(members)} members, "
          f"oldest {stamp(min(times))}, newest {stamp(max(times))}")
    if set(members) != listed:
        print(f"  MISMATCH: {len(listed - set(members))} listed but not in the zip, "
              f"{len(set(members) - listed)} in the zip but not listed")

    folder = os.path.dirname(zip_rel) + "/" + name
    for member in sorted(members)[:SAMPLE]:
        body, served_modified = get(f"{host}/{folder}/{member}")
        verdict = "matches" if body == archive.read(member) else "DIFFERS FROM"
        print(f"  {member}: zip copy {verdict} the served file (Last-Modified {served_modified})")

    if BACKUP:
        differ = [m for m in members
                  if not os.path.isfile(os.path.join(BACKUP, folder, m))
                  or open(os.path.join(BACKUP, folder, m), "rb").read() != archive.read(m)]
        print(f"  backup: {len(members) - len(differ)} members match it, {len(differ)} differ or are missing")

    cache = os.path.join(cache_root, name)
    if os.path.isdir(cache):
        differ = [m for m in members
                  if os.path.isfile(os.path.join(cache, m))
                  and open(os.path.join(cache, m), "rb").read() != archive.read(m)]
        kept = [m for m in differ
                if os.path.getmtime(os.path.join(cache, m)) > zip_time(members[m]) + 2]
        print(f"  this computer's Viking cache: {len(differ)} cached files differ from the zip "
              f"(Viking 1.2.157 and later replace them at the next open); "
              f"{len(kept)} of them are newer than the zip (Viking before 1.2.157 keeps those)")
    else:
        print("  this computer's Viking cache: none for this group")
```

It downloads the VikingXML and each group's zip (about 5 MB each on RC1), and a few `.stos` files. On RC1 on
2026-12-06 it printed, in part:

```text
VikingXML https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML
  Last-Modified Thu, 03 Dec 2026 03:05:42 GMT
  volume RC1, DefaultStosGroup (none: the first group)

SliceToVolume1: 344 .stos listed, zip TEM/SliceToVolume1.zip
  zip Last-Modified Thu, 03 Dec 2026 03:05:30 GMT; 344 members, oldest 2026-12-03 11:05:10 UTC, newest 2026-12-03 11:05:10 UTC
  10-1_ctrl-TEM_Quantized_map-TEM_Quantized.stos: zip copy matches the served file (Last-Modified Thu, 03 Dec 2026 03:05:10 GMT)
  this computer's Viking cache: 0 cached files differ from the zip (Viking 1.2.157 and later replace them at the next open); 0 of them are newer than the zip (Viking before 1.2.157 keeps those)
```

Zip member times carry no time zone. Nornir writes them in the build host's zone (UTC in the build appliance);
Viking, and this script, read them in the reader's zone. That is why the member times above are 8 hours after the
served file's `Last-Modified` on a Pacific-time workstation. Compare dates, not hours, between the two kinds of time.

## 2. Decide whether the restore reached the server

| What the script prints | Means | What to do |
|---|---|---|
| `backup: <n> members match it, 0 differ or are missing` | The server serves exactly the restored registration. | Go on to step 3. |
| `backup: ... <n> differ or are missing` | The zip holds files that are not in the backup: the rebuilt ones, or files a later `TEMAlign` made again. | Restore the group zip from the same backup with its time, then run `TEMAlign` again ([Back up and roll back a whole volume](back-up-and-roll-back-a-volume.md), "Roll back", steps 3 and 4). |
| `zip copy DIFFERS FROM the served file` | The `.stos` files beside the zip were restored, the zip was not. Viking reads the zip. | As above: restore the zip too. |
| Without `BACKUP`: the newest member time is the rebuild's date | The zip still holds rebuilt files. | Compare with the backup (set `BACKUP`), then as above. |
| `MISMATCH: ...` | The VikingXML and its zip disagree on which pairs exist (one was restored, the other not). | Restore both from the same backup, or run `TEMAlign` so `CreateVikingXML` writes both again. |
| `Last-Modified` of the VikingXML is older than the restore and the zip times are wrong | The restore went to another copy of the volume, not the folder the web server publishes. | Check the folder the VikingXML's `path` points to on the volume server. |
| `HTTP Error 404` on the zip | The VikingXML names a zip the server does not have. | Restore the zip. Without it, Viking asks for each `.stos` at `<Volume path>/<stos name>`, which a Nornir volume does not serve. From Viking 1.2.157 (Net4.8 dc8a36dbd) it then tries the group's folder beside the zip (`TEM/<group>/<stos name>`), so the group still loads, one file at a time; older Viking does not load the group. |

`DefaultStosGroup` matters too: it chooses which group Viking places sections with
([Which transform each consumer uses](../reference/which-transform-each-consumer-uses.md)). It should read as it
did before the rebuild.

## 3. Check what Viking and VikingAU will load

On each computer that runs Viking or VikingAU on the volume, run the script there (it reads that computer's cache).

- `0 cached files differ from the zip`: the cache already holds the restored files.
- Viking 1.2.157 and later (and VikingAU built from Viking dev after 2026-12-06): any number of differing files is
  fine; the next open replaces them and rebuilds the transforms derived from them.
- Viking before 1.2.157: `0 of them are newer than the zip` means the next open replaces them. Any other number:
  that computer keeps the rebuilt files. Close Viking and clear its transform cache
  ([Roll back a SliceToVolume1 rebuild after positions were refreshed](roll-back-a-slicetovolume1-rebuild-after-positions-were-refreshed.md), step 3),
  or update Viking.
  VikingAU uses the same cache ([VikingAU commands and options](../reference/vikingau-commands-and-options.md)).

Annotators' computers are checked the same way. A computer that never opened the volume after the rebuild has
nothing to clear.

## 4. Check what the correction service built from

The service keeps its own cache. A service built from Viking dev before 2026-12-06 keeps newer cached files, so a
rebuild after the restore can still use the rebuilt files; a later build replaces any cached file whose contents
differ from the zip and stamps it with the time it was replaced. Its published manifest records, for each section,
the time of the `.stos` file it used. These commands only read.

1. Read the status and note the **Built (UTC)** time of the volume's group
   ([Operate the section-correction service](operate-the-section-correction-service.md), step 2). A Built time
   before the restore means the maps still describe the rebuilt registration.
2. Copy the manifest to this computer. Replace `RC1` with the annotation database's name and `SliceToVolume1` with
   the group:

   ```powershell
   stack.ps1 viking-corrections exec -Service section-correction-service -Target web -- cat /corrections/RC1/SliceToVolume1/manifest.json > manifest.json
   ```

3. Print which VikingXML it read and the range of `.stos` times it used:

   % check: skip needs a manifest.json copied from the correction service
   ```python
   import json
   from datetime import datetime, timedelta, timezone

   m = json.load(open("manifest.json", encoding="utf-8-sig"))
   print("volume_url", m["volume_url"], "built", m["provenance"]["built_utc"])
   ticks = [int(f["stos"].split(":")[1]) for f in m["section_fingerprints"].values() if ":" in f["stos"]]
   when = lambda t: datetime(1, 1, 1, tzinfo=timezone.utc) + timedelta(microseconds=t // 10)
   print(f"{len(ticks)} sections, .stos times {when(min(ticks)):%Y-%m-%d %H:%M} to {when(max(ticks)):%Y-%m-%d %H:%M} UTC")
   ```

| What you see | Means | What to do |
|---|---|---|
| `volume_url` is not the address you checked in step 1 | The service reads another copy, or another address of the same folder. | Run step 1 against `volume_url`, from a computer that can reach it. |
| `.stos` times match the zip's member times from step 1 (the container reads them in UTC: compare with the served files' `Last-Modified`) | The maps were built from the restored files. | None. |
| Service built after 2026-12-06: the restored sections' `.stos` times are after the restore | The service replaced its cached files when it fetched the restored zip; the time is when it replaced them, not the zip's. | None. |
| `.stos` times are the rebuild's date | The maps were built from the service's stale cache. | [Empty the section-correction service's transform cache](empty-the-section-correction-services-transform-cache.md). |
| Sections show `none` or `missing` instead of a time | The group places no transform for those sections (damaged or missing), or the group did not load. | `missing` for every section: check the group name. |

## Next

When every check passes, refresh the stored volume positions and check their frame:
[Roll back a SliceToVolume1 rebuild after positions were refreshed](roll-back-a-slicetovolume1-rebuild-after-positions-were-refreshed.md),
steps 4 and 5.
