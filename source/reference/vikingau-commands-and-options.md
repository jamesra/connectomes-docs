---
page-kind: reference
sources:
  - "Viking:Clients/VikingAU/Program.cs (verbs, update-positions options, -s parsing, ConnectAsync, UpdateSectionPositions, UpdateVolumeShape, console lines, exit codes)"
  - "Viking:Clients/VikingAU/MosaicRemap.cs (VolumeOptions, remap-to-tiles and remap-from-tiles options, console lines, exit codes)"
  - "Viking:Clients/VikingAU/SectionTranslation.cs (the --translate file and its cutoff dates)"
  - "Viking:Clients/VikingAU/State.cs (cache folder)"
  - "Viking:Clients/Viking.Tokens/BearerTokenUtils.cs (Review rights messages)"
  - "Viking:Clients/VolumeModel/Volume.cs (FetchStosZip/UpdateCachedStosEntry since 5ff48469f, 2026-12-06: a cached .stos is replaced when its bytes differ; before it, only by a newer one)"
  - "Viking:Clients/VikingAU/VikingAU.csproj (net48 and net9.0)"
  - "Viking commit 1092c08f4 (ConnectAsync loads sections and .stos files)"
  - "Viking-Net4.8:Clients/VikingAU/Program.cs (no verbs, WCF credentials, calls Volume.Initialize from commit 0080cf71f)"
  - "Viking commit 6ced64741 and Viking-Net4.8 commit 0080cf71f (-s reads every comma-separated chunk; exit code 2 on failed updates)"
  - "Viking commit 648480642 and Viking-Net4.8 commit e5ee3bda0 (-c/-o removed, -m help, Endpoint line break)"
  - "Viking commit 158f4eb3c and Viking-Net4.8 commit bb073a727 (an unreadable -s chunk stops the run; Could not map and invalid count toward exit code 2)"
  - "Viking:Clients/VikingAU/PasswordSource.cs and Viking-Net4.8:Clients/VikingAU/PasswordSource.cs (where the password comes from; dev commit df8513153, Net4.8 commit 6aa350c2f; MissingPasswordException and exit code 1 from dev commit 3fd7c3de1, Net4.8 commit 2e026ca1d)"
  - "VikingAU.exe --help, <verb> --help and --version: Viking dev build 26b60e80f (2026-12-06) and Viking-Net4.8 build 5c8fd9c5f, run 2026-12-06"
---

# VikingAU commands and options

Every {term}`VikingAU` verb and option, the lines it prints and its exit codes, for the `dev` and `Net4.8` builds.

VikingAU is Viking's command-line tool for bulk annotation maintenance. Each verb reads or writes the annotations of
one volume. The tasks are on their own pages:

| Verb | Changes | Task page |
|---|---|---|
| `update-positions` (default verb) | The stored volume positions; with `-m`, also where annotations sit on the tissue | [Refresh volume positions headless with VikingAU](../how-to/refresh-volume-positions-headless-with-vikingau.md) |
| `remap-to-tiles` | Nothing on the server; writes a file | [Replace a section's mosaic](../how-to/replace-a-section-mosaic.md), step 2 |
| `remap-from-tiles` | Each location's mosaic shape and volume position; deletes locations on dropped tiles. Nothing with `--dry-run` | [Replace a section's mosaic](../how-to/replace-a-section-mosaic.md), steps 3 and 5 |
| `help <verb>` | Nothing | Prints that verb's options |
| `version` | Nothing | Prints the version and the source commit |

```{warning}
`update-positions` is the **default verb**: `VikingAU -v <VikingXML address> -u <user>` with no verb
writes to the annotation database for every section of the volume.
```

## Which build

Build VikingAU from the Viking repository's `dev` branch
([Build and test from source](../how-to/build-and-test-from-source.md)):

```powershell
dotnet build Clients/VikingAU -f net9.0 -c Release
```

The program is `Clients\VikingAU\bin\Release\net9.0\VikingAU.exe`. The project also builds for `net48`; the options
are the same.

The `Net4.8` branch has an older VikingAU. Use it only for a volume whose annotation server is WCF (such as RC1), and
only a build from commit 0080cf71f or later; that use has not been tested yet:

| | `dev` | `Net4.8` |
|---|---|---|
| Verbs | `update-positions`, `remap-to-tiles`, `remap-from-tiles` | None: the options of `update-positions` only |
| Annotation server | gRPC only | WCF only |
| Sign-in | Identity server, Review rights required | `-u` and the password ({ref}`vikingau-password`) sent to the annotation server |
| `--identity-server-url` | Yes | No |
| Loads the sections and `.stos` files | Yes (from commit 1092c08f4) | From commit 0080cf71f. Older builds find no section, so `update-positions` changes nothing and prints no `Section` line |
| `--help` | Prints the help once, exit code 0 | Prints the help twice after `ERROR: Unable to parse command line arguments.` and `CommandLine.HelpRequestedError`, exit code 1 |
| Exit code after a run | See {ref}`vikingau-exit-codes` | The same codes for `update-positions` from commit 0080cf71f; before it, always 0 unless the program crashes |

## Options every verb takes

| Option | Required | Default | Meaning |
|---|---|---|---|
| `-v`, `--VolumeURL` | Yes | | The volume's VikingXML address, the one Viking opens. Also a local path. |
| `-u`, `--username` | No | `Anonymous` | Account to sign in with. Every verb needs Review rights on the volume, so give your own account. |
| `-p`, `--password` | No | `VIKING_PASSWORD`, else a hidden prompt ({ref}`vikingau-password`) | The account's password. Prefer `VIKING_PASSWORD` or the prompt: `-p` lands in the shell history and the process list. |
| `--identity-server-url` | No | `https://identity.codepharm.net:5001/` | The Identity server that issues the sign-in token. Give it for a test stack ([Run client code against the local test stack](../how-to/run-client-code-against-the-local-test-stack.md)). It must be an absolute `https://` address. |

The Identity permissions address is read from the VikingXML's `VolumeToEndpoint` element (`IdentityApi`, else
`Authentication`), else derived from `--identity-server-url`. The annotation server is the `VolumeToEndpoint`
`Endpoint`; it must be a gRPC server.

(vikingau-password)=

### The password

VikingAU takes the password from the first of these that applies (`dev` commit df8513153, `Net4.8` commit 6aa350c2f):

1. `-p` / `--password`.
2. The `VIKING_PASSWORD` environment variable, when it is set and not empty.
3. Nothing, for `-u Anonymous` (or no `-u`): the anonymous account needs no password.
4. A prompt, `Password for <user>: `, when VikingAU runs in a console. What you type is not shown.

A named user with none of these, on a console whose input is redirected (a scheduled task, a script fed from a file),
stops before signing in. It prints one line to standard error and exits with code 1:
`No password for <user>: set VIKING_PASSWORD, or run VikingAU in a console to be asked for it.`
The `dev` build stops before `Loading volume metadata...`; the `Net4.8` build after the `Endpoint:` line.
Builds before `dev` commit 3fd7c3de1 and `Net4.8` commit 2e026ca1d crash there instead: the same text after
`ArgumentException:`, with a stack trace.

Set the variable for one PowerShell session without the password entering the history, and remove it afterwards:

```powershell
$env:VIKING_PASSWORD = Read-Host 'Password' -MaskInput
# ... run VikingAU ...
Remove-Item Env:VIKING_PASSWORD
```

Builds before those commits take the password only from `-p`. Without `-p` they send the anonymous account's
password, so a named user's sign-in fails.

VikingAU downloads the volume's `.stos` files into `%LOCALAPPDATA%\Viking\Cache\<volume>`, the same cache Viking
uses ([Viking's local files](vikings-local-files.md)). A cached file is replaced whenever the server's copy has
different contents. VikingAU built before 2026-12-06 (commit 5ff48469f) replaces it only when the server's copy is
newer; with such a build, clear the cache after a registration is restored from a backup
([Roll back a SliceToVolume1 rebuild](../how-to/roll-back-a-slicetovolume1-rebuild-after-positions-were-refreshed.md), step 3).

(vikingau-update-positions)=

## update-positions

Recomputes each location's stored volume position (`VolumeX`, `VolumeY`, `VolumeShape`) from its mosaic shape
through the volume's default {term}`StosGroup`, and saves the locations whose position changed by more than half a
pixel. What the stored position is for: [Annotation data model](../explanation/annotation-data-model.md).

| Option | Default | Meaning |
|---|---|---|
| `-s`, `--sections` | Every section | Section numbers and ranges, comma-separated (`120`, `100-180`, `1-100,250`; both ends of a range included). See below. |
| `-t`, `--threads` | Processor cores + 1 | How many sections run at once. Lower it if the server times out. |
| `-m`, `--translate` | None | **Moves annotations on the tissue.** See below. |

**`-s` reads every comma-separated chunk** (`dev` commit 6ced64741, `Net4.8` commit 0080cf71f). Older builds used
only the first range of a list such as `1-100,250` and ignored the rest without a warning. A chunk that is neither a
number nor a range stops the run before any section is processed, with
`ArgumentException: -s: "<chunk>" is not a section number or range (example: -s 1-100,250)` and a nonzero exit code
(`dev` commit 158f4eb3c, `Net4.8` commit bb073a727). Empty chunks (`1,,2`) are skipped. Builds before those commits
skipped an unreadable chunk without a message, and when no chunk was readable they processed every section, as if
`-s` were left out. Numbers the volume has no section for are skipped without a message. Leave `-s` out to process
every section.

**`-m` / `--translate` is dangerous.** It reads a JSON file of per-section X and Y offsets. On each listed section,
every location last modified before a cutoff date (per section, else the file's default, else the file's own
modification time) is moved by that offset in volume space, and its new mosaic shape is saved. The annotations
change place on the tissue, and VikingAU has no undo. Never add it to a refresh. The file is a JSON object:
`{"DefaultTranslateBefore": <date, optional>, "Sections": {"<section>": {"X": <x>, "Y": <y>, "TranslateBefore": <date, optional>}}}`.
Builds before `dev` commit 648480642 (`Net4.8` e5ee3bda0) described it wrongly in the help ("json each array entry
is ...") and also listed `-c` and `-o` interpolation options that nothing read; newer builds reject `-c` and `-o`
as unknown options.

### Lines it prints

In order:

| Line | Means |
|---|---|
| `Loading volume metadata...` | Reading the VikingXML. |
| `Authenticating with identity server (Review rights required)...` | Signing in. |
| `<percent>% <message>` | Progress while the volume, sections and `.stos` files load (rewritten in place). |
| `Loading sections and transforms...` then `Loaded <n> sections.` | The sections and their transforms are loaded. |
| `Endpoint: <address>` then `Begin preload all structures` | The annotation server, then the structures load. Builds before commit 648480642 (`Net4.8` e5ee3bda0) print both on one line. |
| `Finished loading all structures` | Sections start. |
| `Section <n> : <k> of <m> locations needed updates.` | One per section, in the order they finish. `<k>` were saved. |
| `... Translated <x>,<y> before <date>` | Added to the section line when `-m` listed the section. |
| `Section <n> : Failed to apply updates` | The server refused that section's save. |
| `Could not map location ID : <id>` | The default group cannot map this location. Not saved. |
| `Location <id> invalid : <reason>` | The mapped shape is not a valid geometry. Not saved. |
| `Location <id> could not be updated.  <exception>` | Another mapping error. Not saved. |
| `Repaired Type for Location <id>` | The location's type did not match its shape, and VikingAU changed the type (and, for a line saved as a polygon or the reverse, the mosaic shape and width). |
| `Unable to repair type for Location <id>` | Type and shape disagree and there is no rule for it. |
| `Location <id>: the repaired shape could not be saved: <message>` | A type repair failed; the location is unchanged. |
| `Location <id> was not translated: <reason>` | With `-m`: the location lies partly outside the area the transform maps. |
| `<n> location or section updates failed; exit code 2.` | Last line when any `could not be updated` or `Failed to apply updates` line was printed, and (from `dev` commit 158f4eb3c, `Net4.8` commit bb073a727) any `Could not map location ID` or `Location <id> invalid` line. |

What to do about each: {ref}`Refresh volume positions headless with VikingAU, "Read the log" <vikingau-read-the-log>`.

## remap-to-tiles

Writes every location of one section as tile positions through the **old** `.mosaic`. Reads the server; changes
nothing there. Loads no `.stos` file.

| Option | Required | Meaning |
|---|---|---|
| `-s`, `--section` | Yes | The section number. |
| `--mosaic` | Yes | The old `.mosaic` file, the one the annotations were drawn on. |
| `-o`, `--output` | Yes | The tile-position file to write (JSON). |

| Line | Means |
|---|---|
| `Old mosaic: <n> tiles` | The mosaic loaded. |
| `Section <s>: <n> locations, <k> expressed in tiles, <j> skipped.` | The count written. |
| `Vertices: <a> mapped, <b> extrapolated (off the tile image at a warp edge).` | Points that lie just past a tile's image. |
| `  skipped <id>: <reason>` | One per skipped location: `NoMosaicShape`, `UnsupportedShape: <message>` or `NoTile`. |
| `Wrote <file>` | Done. |

## remap-from-tiles

Maps the tile positions through the **new** `.mosaic` and saves each location's mosaic shape and volume position.
Locations wholly on tiles the new mosaic dropped are deleted, and their neighbours linked to each other in their
place; locations partly on them are clipped.

| Option | Required | Meaning |
|---|---|---|
| `-s`, `--section` | Yes | The section number; must match the file. |
| `--mosaic` | Yes | The new `.mosaic` file. |
| `-i`, `--input` | Yes | The file `remap-to-tiles` wrote. |
| `--dry-run` | No | Map and write the report; save and delete nothing. |
| `--report` | No | Report file. Default `<input>.report.txt`. |
| `--dropped-log` | No | JSON record of every deleted or clipped location, enough to recreate it. Default: the report path with `.dropped.json`. Written before anything is saved. |

It prints the report (also written to the report file), then `Wrote <report>` and, when any location was dropped or
clipped, `Wrote <dropped log>`. How to read the report:
[Replace a section's mosaic](../how-to/replace-a-section-mosaic.md), step 3.

| Error line | Means |
|---|---|
| `<input> holds no tile coordinates` | The input file is empty or not a tile-position file. Exit code 1. |
| `<input> is for section <a>, not <b>` | `-s` does not match the file. Exit code 1. |

## Errors before any verb runs

| Message | Cause | Exit code |
|---|---|---|
| `ERROR: Unable to parse command line arguments.` with `Option '<x>' is unknown.` or `Required option 'v, VolumeURL' is missing.` | A misspelt option or a missing required one. | 1 |
| `No password for <user>: set VIKING_PASSWORD, or run VikingAU in a console to be asked for it.` | A named user with no `-p`, no `VIKING_PASSWORD`, and no console to prompt on ({ref}`vikingau-password`). Older builds print it after `ArgumentException:` and crash. | 1 |
| `Error: Invalid Identity Server URL: <value>` | `--identity-server-url` is not an absolute address. | 1 |
| `Authentication failed: Review rights are required on the volume. User has: ...` | The account can read the volume but not review it. | 1 |
| `Authentication failed: User does not have permissions in volume` | The account has no rights on the volume. | 1 |
| `Could not determine Identity API URL from volume XML or --identity-server-url` | The VikingXML names no Identity server. Pass `--identity-server-url`. | Crash |
| `Volume element not found in XML`, `Volume name not found in XML` | The address does not serve a VikingXML. | Crash |
| `No mapping found for section <n>` | The default group has no transform for that section, or its `.stos` failed to load. Sections already saved stay saved. | Crash |
| `Translation file not found <path>` | `-m` names a missing file. | Crash |
| `ArgumentException: -s: "<chunk>" is not a section number or range (example: -s 1-100,250)` | A `-s` chunk is neither a number nor a range (`dev` commit 158f4eb3c, `Net4.8` commit bb073a727). It appears after sign-in and the structure preload, before any section is processed. | Crash |

"Crash" is an unhandled .NET exception: a stack trace and a nonzero exit code other than 1.

(vikingau-exit-codes)=

## Exit codes

| Code | `update-positions` | `remap-to-tiles` | `remap-from-tiles` |
|---|---|---|---|
| 0 | The run finished with no failed update. | The file was written. | Saved (or dry run done), and every delete worked. |
| 1 | Bad options, no password, or sign-in failed. | Bad options, no password, or sign-in failed. | Bad options, no password, sign-in failed, a bad input file, the save failed (`SAVE FAILED` in the report), or a delete failed. |
| 2 | The run finished, but a section's save failed (`Failed to apply updates`) or a location was not saved (`could not be updated`, `Could not map location ID`, `Location <id> invalid`). From `dev` commit 6ced64741 and `Net4.8` commit 0080cf71f; older builds exit 0. `Could not map` and `invalid` count from `dev` commit 158f4eb3c and `Net4.8` commit bb073a727; before them those lines left the code at 0. | | |
| Other | Crash (see above). | Crash. | Crash. |

`--help`, `help <verb>` and `--version` exit with 0.
