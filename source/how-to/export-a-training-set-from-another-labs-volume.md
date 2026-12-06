---
page-kind: how-to
sources:
  - "nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml (ExportTrainingData: -VikingXML, -TileHost, -TileCache, -TileRevalidate)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/segmentationtraining/pipeline.py (ExportRemoteSections, error and log messages)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/segmentationtraining/remote_tiles.py (load_viking_xml, parse_viking_xml, parse_revalidate, RemoteTileset channel/filter, summary)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/segmentationtraining/workdir.py (work_root)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/pipelinemanager.py (empty volume allowed with -VikingXML)"
  - "nornir:.cursor/skills/segmentation-training-export/SKILL.md (Remote volumes; Open gaps)"
---

# Export a training set from another lab's volume

Export a {term}`training set` from a volume that another lab serves over HTTP, without a copy of their Nornir
volume: Nornir reads the tiles through the volume's {term}`VikingXML` and the outlines through its {term}`OData`
service.

This is the `ExportTrainingData` pipeline with `-VikingXML`. The crops, masks and files it writes are the same as
for a local volume; set numbers, revisions and checks are in [Export a training set](export-a-training-set.md). Only
`ExportTrainingData` reads a remote volume; every other Nornir pipeline needs the volume on disk.

## Before you start

- A shell in the build appliance ([Run the build appliance](run-the-build-appliance.md)).
- The other lab's agreement to use their images and annotations for training.
- The address of their `.VikingXML` file and of their OData root. Both must answer without a sign-in: the export
  sends no credentials.
- An empty folder to stand for the volume. The export goes to `AnnotationCrops` inside it unless you pass `-Output`.

```bash
SRC=https://<server>/<volume>/volume.VikingXML   # their VikingXML
ODATA=https://<server>/<volume>/OData            # their OData root
VOL=/storage4/Remote/<volume>                    # an empty local folder
mkdir -p "$VOL"
```

## 1. Find the tileset's channel and filter

```bash
curl -s "$SRC" | grep -o '<Tileset [^>]*' | head -3
```

A tileset named `SEM.Leveled` (or with the path `SEM/Leveled`) is channel `SEM`, filter `Leveled`. Pass those as
`-Channels` and `-Filters`; the defaults are `TEM` and `Leveled`. If the command prints nothing, open `$SRC` in a
browser: it must be XML with a `<Volume` element.

## 2. Export

```bash
nornir-build ExportTrainingData "$VOL" -VikingXML "$SRC" -OData "$ODATA" -SetVersion v1 -Channels SEM -Filters Leveled -StructureTypeId 1,3
```

- Only the tiles under planned crops are fetched, only for sections that have outlines.
- The volume's name comes from the VikingXML's `Name`; `-VolumeName <name>` sets it when the file has none.
- The run ends with a line like `ExportTrainingData: remote tiles: <n> request(s), <n> downloaded, <n> unchanged (304)`.

Check the export as in [Export a training set](export-a-training-set.md), step 2. `source.json` in the output names
the VikingXML, the tile address and the cache folder under `tiles`.

## 3. Update it later

Run the same command with the next revision and `-Update`
([Export a training set](export-a-training-set.md), step 4). Cached tiles are reused after a check against the
server, cheapest first: the VikingXML itself, then each level folder's listing, then a conditional request per tile.

| `-TileRevalidate` | Cached tiles are checked |
|---|---|
| `once` (default) | Each level once per run. |
| `always` | Every time a tile is used, even when the VikingXML is unchanged. |
| `never` | Never; the cache is trusted. |
| a number of hours, e.g. `24` | When the level was last checked longer ago than that. |

With `once` or hours, a VikingXML that has not changed since the last run skips the check.

Keep the tile cache: by default `remote_tiles` in `_work_cache/<output folder name>` beside the output folder
(`$VOL/_work_cache/AnnotationCrops/remote_tiles`). `-TileCache <folder>` puts it elsewhere.

## Other options

- **`-TileHost <url>`:** fetch tiles from this base address instead of the one in the VikingXML, for a VikingXML
  whose tile server has moved or names a host you cannot reach. Tile addresses are
  `<base>/<section path>/<tileset path>/<level path>/<file>`.
- **A local VikingXML file:** `-VikingXML` also takes a file path; tiles then come from its `host` or `path`, or
  from `-TileHost`.

## Troubleshooting

| Message | Cause | Fix |
|---|---|---|
| `ExportTrainingData -VikingXML <src>: GET <src> returned HTTP 404` | Wrong address. | Open it in a browser; it must end in the `.VikingXML` file. |
| `ExportTrainingData -VikingXML <src>: <src> is not valid VikingXML: ...` or `...: expected a Volume element, found <tag>` | The address returns a web page or an error page. | Use the address of the file itself. |
| `ExportTrainingData -VikingXML <src>: -TileRevalidate must be once, always, never or a number of hours, got '...'` | A typo in `-TileRevalidate`. | Use one of those values. |
| `ExportTrainingData: section <z> has no SEM.Leveled tileset in the VikingXML` | `-Channels` or `-Filters` does not match the tileset. | Step 1. |
| `No Tileset on filter SEM/Leveled in section <z>; filters with a Tileset: <name>. Pass -Filters <name>.` (Nornir 1.7.34 and later, before any export) | `-Filters` matches none of the section's tilesets of that channel. | Pass the filter it names. |
| `Remote tile <url>/<file>: HTTP 404, not stored` in the log | The tile base address is wrong or the server lacks that level. | Open one tile address in a browser; set `-TileHost` if the base is wrong. |
| `ExportTrainingData cannot tell what the volume is called: ... Pass -VolumeName.` | Neither the VikingXML nor the OData root names the volume. | Add `-VolumeName <name>`. |
| Crops still show old tiles after the other lab rebuilt their volume | A changed remote tile is fetched again only when its crop is restitched for another reason. | Re-export those sections with `-Force -Sections <list>`. |
