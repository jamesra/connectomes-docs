---
page-kind: how-to
sources:
  - "Viking:Clients/VikingAU/Program.cs (update-positions verb and options, ConnectAsync, UpdateSectionPositions, UpdateVolumeShape, TryRepairLocationType, console messages)"
  - "Viking:Clients/VikingAU/MosaicRemap.cs (VolumeOptions: -v, -u, -p, --identity-server-url)"
  - "Viking:Clients/VikingAU/PasswordSource.cs (-p, else VIKING_PASSWORD, else a hidden prompt; dev commit df8513153, Net4.8 commit 6aa350c2f)"
  - "Viking:Clients/VikingAU/State.cs (cache folder %LOCALAPPDATA%\\Viking\\Cache)"
  - "Viking:Clients/Viking.Tokens/BearerTokenUtils.cs (Review rights check and its message)"
  - "Viking:Clients/VolumeModel/Volume.cs (DefaultVolumeTransform from DefaultStosGroup)"
  - "Viking:SqlGeometryAnnotationExtensions/VolumeCache.cs (the value a save writes)"
  - "Viking commit 1092c08f4 (VikingAU loads sections and .stos before update-positions)"
  - "Viking-Net4.8:Clients/VikingAU/Program.cs (no verbs, WCF, calls Volume.Initialize from commit 0080cf71f)"
  - "Viking commit 6ced64741 and Viking-Net4.8 commit 0080cf71f (-s reads every chunk; exit code 2 on failed updates)"
  - "Viking commit 158f4eb3c and Viking-Net4.8 commit bb073a727 (an unreadable -s chunk stops the run; Could not map and invalid count toward exit code 2)"
  - "VikingAU.exe --help and update-positions --help, Viking dev build of 2026-12-06"
  - "RC1 VikingXML:https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML (VolumeToEndpoint Endpoint is the WCF .svc address, checked 2026-12-06)"
  - "media/scripts/volume_frame_check.py (the acceptance test)"
---

# Refresh volume positions headless with VikingAU

Recompute the stored volume positions (`VolumeX`, `VolumeY`, `VolumeShape`) of a volume's annotations from the
command line, without opening Viking, and prove the result with the frame check. Needs Review rights.

This does the same as Viking's **Annotation > Update Volume Positions…** ([Update volume positions](update-volume-positions.md)):
each location's mosaic shape is mapped through the volume's default {term}`StosGroup` and the result is saved as its
volume copy. Annotations do not move on their tissue. Why the copy goes stale and who reads it:
[Mosaic space and volume space](../explanation/annotation-data-model.md#mosaic-space-and-volume-space).
Use VikingAU when the run must happen on a machine without a desktop session, or as one step of a script.

```{warning}
Steps 4 and 5 write to the annotation database. They follow the code but were not run while this page was written.
Try them on one section first and run the frame check before the whole volume.
```

## Before you start

- **A Windows machine** with the [.NET SDK](https://dotnet.microsoft.com/download) and a checkout of the Viking
  repository on its `dev` branch ([Build and test from source](build-and-test-from-source.md)).
- **An account with Review rights** on the volume.
- **The volume's VikingXML address**, the one Viking opens.
- **Python 3.10 or later** for the frame check.
- **The volume's annotation server speaks gRPC.** VikingAU on `dev` talks only to the gRPC annotation server. Step 2
  checks this. RC1 does not qualify today: its VikingXML points at the WCF annotation service, so for RC1 use the
  menu in Viking, or the `Net4.8` VikingAU below.

**A WCF volume such as RC1:** the `VikingAU` on the `Net4.8` branch talks to the WCF annotation service, and from
commit 0080cf71f it loads the volume's sections, so it can refresh such a volume headless. Build `Clients/VikingAU`
from a `Net4.8` checkout at or after that commit; older builds find no section and change nothing. It has no verbs
(run it without `update-positions`) and signs in with `-u` and the password at the annotation server
([VikingAU commands and options](../reference/vikingau-commands-and-options.md), "Which build"). This has not been tested yet: start with one
section (step 4) and the frame check.

## 1. Build VikingAU

From the Viking checkout:

```powershell
dotnet build Clients/VikingAU -f net9.0 -c Release
```

Keep the program's path in `$au` (later steps use it) and check that it runs:

```powershell
$au = (Resolve-Path Clients\VikingAU\bin\Release\net9.0\VikingAU.exe).Path
& $au update-positions --help
```

Every option: {ref}`VikingAU commands and options <vikingau-update-positions>`.

## 2. Check that the volume has a gRPC annotation server

Open the VikingXML address in a browser and find the `VolumeToEndpoint` element. If its `Endpoint` ends in
`Annotation.AnnotateService.svc`, the volume is served by the WCF service: stop, and use
[Update volume positions](update-volume-positions.md) in Viking. A gRPC server for the volume's database is added as
in [Add a volume to the services](add-a-volume-to-the-services.md). A `Net4.8` VikingAU (see "Before you start")
can refresh a WCF volume instead.

## 3. Find the stale sections

Run the frame check on the whole volume and keep the result as the "before" record
([Check that an annotated volume's positions are all in one frame](check-that-an-annotated-volumes-positions-are-in-one-frame.md),
which also shows how to install it):

% check: skip placeholders; the frame-check page runs the script on RC1
```console
python volume_frame_check.py --volume <volume> --vikingxml <VikingXML address> --out before.csv
```

Note the sections whose locations are not all under the expected group. Those are the ones to refresh. Note also
the group the script expects: VikingAU writes through the same one (`DefaultStosGroup` in the VikingXML, else the
first group).

## 4. Refresh one section first (writes)

Put your password in the `VIKING_PASSWORD` environment variable for this PowerShell session. `Read-Host` keeps it
out of the shell history, which a `-p <password>` on the command line would not. VikingAU would otherwise ask for it,
but with its output piped to `Tee-Object` the prompt may not show
({ref}`where the password comes from <vikingau-password>`).

```powershell
$env:VIKING_PASSWORD = Read-Host 'Password' -MaskInput
```

Pick one stale section, for example 120:

```powershell
& $au update-positions -v <VikingXML address> -u <user> -s 120 *>&1 | Tee-Object update-positions-120.log
```

VikingAU signs in, loads the sections and their `.stos` files (`Loaded <n> sections.`), loads every structure, then
prints one line per section:

```text
Section 120 : <k> of <m> locations needed updates.
```

A location counts as needing an update when any point of its new volume shape is more than half a pixel from the
stored one. Only those are saved.

Then check that section (step 6) before you go on.

## 5. Refresh the rest (writes)

`-s` takes sections and ranges, comma-separated (`-s 120`, `-s 100-180`, `-s 1-100,250`). Builds before `dev`
commit 6ced64741 (`Net4.8` 0080cf71f) cut a list to its first range without a warning. From `dev` commit 158f4eb3c
(`Net4.8` bb073a727) a chunk that is not a number or range stops the run before any section is processed; older
builds skipped it, and processed every section when no chunk was readable, so check the `-s` text before running
one of those ({ref}`details <vikingau-update-positions>`). For example:

```powershell
& $au update-positions -v <VikingXML address> -u <user> -s 100-180 *>&1 | Tee-Object update-positions-100-180.log
```

Leave out `-s` to refresh every section of the volume. Section numbers the volume does not have are skipped.
Sections run in parallel, by default one more than the machine has cores; lower it with `-t 4` if the server
times out.

Never pass `-m` (`--translate`) here. It moves the locations of the listed sections by an offset and saves new
mosaic shapes: the annotations change place on the tissue.

When the runs are done, remove the password from the session: `Remove-Item Env:VIKING_PASSWORD`. VikingAU built
before `dev` commit df8513153 (`Net4.8` 6aa350c2f) reads only `-p`; with such a build, rebuild (step 1) rather than
put the password on the command line.

(vikingau-read-the-log)=

### Read the log

The run exits with code 2 when a section's save failed or a location was not saved (`dev` commit 6ced64741,
`Net4.8` 0080cf71f; older builds exit 0). `Could not map` and `invalid` lines count from `dev` commit 158f4eb3c
(`Net4.8` bb073a727). The code says only that something failed, so search the log for what:

```powershell
Select-String -Path update-positions-*.log -Pattern 'Failed to apply|could not be updated|Could not map|invalid|Unable to repair|Repaired Type|faulted'
```

| Line | Means | What to do |
|---|---|---|
| `Section <n> : <k> of <m> locations needed updates.` | Done for that section. | Nothing. |
| `Section <n> : Failed to apply updates` | The server refused the section's save. Its locations keep the old copy. | Run the section again; if it fails again, read the annotation server's log. |
| `Could not map location ID : <id>` | The default group cannot map this location's shape. It keeps the old copy. | Look at it in Viking; usually it lies off the section's registered area. |
| `Location <id> invalid : <reason>` | The mapped shape is not a valid geometry. It keeps the old copy. | Fix the outline in Viking, then run the section again. |
| `Location <id> could not be updated.  <exception>` | Any other mapping error for this location. | As above. |
| `Repaired Type for Location <id>` | The location's type did not match its shape (for example a circle type on a line shape) and VikingAU changed the type. A line saved as a polygon, or a polygon saved as a line, also gets a new mosaic shape and width. | Look at the location in Viking. This is the only case where the run changes more than the volume copy. |
| `Unable to repair type for Location <id>` | The type does not match the shape and VikingAU has no rule for it. | Fix it in Viking. |

## 6. Check the result

This is the acceptance test. Run the frame check again on the sections you refreshed:

% check: skip placeholders; the frame-check page runs the script on RC1
```console
python volume_frame_check.py --volume <volume> --vikingxml <VikingXML address> --sections 100-180 --out after.csv
```

Every section should show all its locations under the expected group and a median of `0.0`; `after.csv` should list
only the locations the log named. A section still under `none` or another group was not refreshed: check that its
number was in a range you ran and that its log line is there.

## Troubleshooting

| Message | Cause | Fix |
|---|---|---|
| `Authentication failed: Review rights are required on the volume. User has: ...` | The account can read but not review this volume. | Ask the volume's administrator ([Manage users and permissions](manage-users-and-permissions.md)). |
| `Authentication failed: User does not have permissions in volume` | The account has no rights on this volume. | As above. |
| `Could not determine Identity API URL from volume XML or --identity-server-url` | The VikingXML names no Identity server. | Pass `--identity-server-url <Identity address>`. |
| `No password for <user>: set VIKING_PASSWORD, or run VikingAU in a console to be asked for it.` and exit code 1 (older builds: the same text after `ArgumentException:`, with a stack trace) | `VIKING_PASSWORD` is not set in this session and VikingAU has no console to ask on (a scheduled task, redirected input). | Set `VIKING_PASSWORD` (step 4) in the same session or task, then run again. |
| `Error: Invalid Identity Server URL: ...` | `--identity-server-url` is not an absolute address. | Give it with `https://`. |
| `No mapping found for section <n>` and the run stops | The default group has no transform for that section, or its `.stos` did not load. | Leave that section out of `-s`; check the section in Viking and the `.stos` beside the VikingXML. |
| No `Loaded <n> sections.` line and no `Section` lines | A `Net4.8` VikingAU from before commit 0080cf71f was used. | Build from `dev` (step 1), or from `Net4.8` at or after that commit for a WCF volume. |
| `Loaded <n> sections.` but no `Section` lines | `-s` named sections the volume does not have. | Check the numbers. |
| `ERROR: Unable to parse command line arguments.` | A misspelt option, or `-v` missing. | `update-positions --help`. |
| `ArgumentException: -s: "<chunk>" is not a section number or range (example: -s 1-100,250)` and the run stops | A `-s` chunk is neither a number nor a range, for example `-s 120a`. Nothing was saved. | Fix the `-s` text: numbers and ranges separated by commas. |
| A section's locations still show under `none` after a clean run | Viking or VikingAU used an old cached `.stos` after a rollback. | [Roll back a SliceToVolume1 rebuild](roll-back-a-slicetovolume1-rebuild-after-positions-were-refreshed.md), step 3. |
