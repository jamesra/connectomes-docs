---
page-kind: how-to
sources:
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/vikingxml.py at dev 76f34bc (CreateVikingXML writes the VikingXML and one zip per StosGroup; a zip is rewritten only when its members differ from the group's files)"
  - "Viking-Net4.8:Clients/VolumeModel/Volume.cs at b665347a1 (LoadHTTPAsync: the VikingXML and each group zip are read at every open; UpdateCachedStosEntry: a cached .stos is replaced when its bytes differ)"
  - "The pages linked in the table, each checked against its own sources; the zip check rehearsed 2026-12-07 on the published Nornir image (prod-1.7.39) and read-only on RC1"
---

# Check a published volume before telling annotators it changed

The checks to run, in order, after you change a volume annotators already use (a re-registered pair, a re-run
{term}`TEMAlign`, a restored backup, a replaced mosaic) and before you tell them to open it again.

Annotators trust that the volume they open shows the change you announce, and that everything they traced still
sits on its tissue. A change that stopped half way (the build host has it, the server does not; the VikingXML has
it, a zip does not) shows some annotators the new registration and others the old one, and their tracing across the
changed sections disagrees. Each check below catches one such half-way state while it is still cheap to fix.

For a volume published for the first time, use
[Check a finished volume before publishing it](check-a-finished-volume-before-publishing-it.md) instead.

## Before you start

- The change is finished on the build host: the last {term}`TEMBuild` or `TEMAlign` ran to the end, or you re-published
  the group by hand ([Re-publish one StosGroup after hand edits](re-publish-one-stosgroup-after-hand-edits.md)).
- You kept a copy of the volume as it was before the change
  ([Back up and roll back a whole volume](back-up-and-roll-back-a-volume.md)). Check 3 compares against it.
- No pipeline runs on the volume now ([Watch builds on the dashboard](watch-builds-on-the-dashboard.md)).

## The checklist

| # | Check | Passes when | Page |
|---|---|---|---|
| 1 | The VikingXML was written from the map and groups you meant | The `pairs:` lines name the StosMap you intended, and no group is missing. | [Find which StosMap and StosGroup a published VikingXML was made from](find-which-stosmap-and-stosgroup-a-published-vikingxml-was-made-from.md) |
| 2 | Every group zip holds the group's current `.stos` files | The zip check prints `0 problem(s)` on the build host. | [Check that a published StosGroup zip matches the group's .stos files](check-that-a-published-stosgroup-zip-matches-the-groups-stos-files.md) |
| 3 | Only the sections you meant to change moved | Every section with a `moved` value is one you changed, or registered through one you changed. | [Compare two builds of a whole volume](compare-two-builds-of-a-whole-volume.md) |
| 4 | The server serves the new files | The served-files check prints `0 problem(s)`, the served zips hash the same as the build host's, and the zip check prints `0 problem(s)` on the address. | [Publish a volume folder to the web server](publish-a-volume-folder-to-the-web-server.md), steps 3 and 4 |
| 5 | Viking on your own computer loads the new registration | Close Viking, open the volume, and page through the sections from check 3: the tissue sits where the new build put it. | [Check that annotators' Viking caches match the server](check-annotators-viking-caches-after-a-registration-change.md), step 3 |
| 6 | Stored volume positions and the correction set follow a changed {term}`SliceToVolume1` | Every position is in the new frame. Only when `SliceToVolume1` changed on an annotated volume. | [Rebuild SliceToVolume1 on an annotated volume](rebuild-slicetovolume1-on-an-annotated-volume.md), steps 3 to 5 |
| 7 | Annotations on a replaced mosaic moved with it | The real run's report says `(saved)`, and steps 6 and 7 of that page are done. Only when a section's mosaic was replaced. | [Replace a section's mosaic](replace-a-section-mosaic.md) |

Fix a fault where its page says, then run the checks again from the one that found it. A fix on the build host
writes the VikingXML and the zips again, so it restarts at check 1.

## Tell the annotators

When every check passes, send one notice in the shape of [Tell users about a change](tell-users-about-a-change.md):

- **Which sections changed:** the sections check 3 found moved, as ranges (for example 120 to 140). Annotators check
  their cells there first.
- **What they do:** close Viking and open the volume again; the row for your kind of change is in
  [Check that annotators' Viking caches match the server](check-annotators-viking-caches-after-a-registration-change.md),
  step 1.
- **What to look for and whom to tell:**
  [Check your cells after a section was rebuilt or remapped](check-your-cells-after-a-section-was-rebuilt-or-remapped.md).

Leave out host names, file names and group names: annotators act on sections and on Viking, not on the build.

## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| Check 2 passes on the build host and fails on the address | The web server serves a copy that was not updated, or was copied without file times. | Copy the VikingXML and the zips again ([Publish a volume folder](publish-a-volume-folder-to-the-web-server.md), steps 1 and 2), then check 4 again. |
| Check 3 shows sections moved that you did not touch, all after one section | The pair between that section and its control changed, and every section registered through it moved with it. | Expected when you changed that pair; otherwise find why it changed ([Compare two builds of a whole volume](compare-two-builds-of-a-whole-volume.md), step 4). |
| Check 5 shows the old registration | Viking was open during the change, or the cache holds an older copy. | Close Viking and open the volume again; then follow step 4 of [Check that annotators' Viking caches match the server](check-annotators-viking-caches-after-a-registration-change.md). |
