---
page-kind: explanation
sources:
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/vikingxml.py at release 1.7.35 (d9b1d7c; CreateVikingXML, RecursiveMergeAboutXML, MergeAboutXML, MergeElements, MergeChildren, ElementsEqual, CopyNewAttributes, UpdateVolumePath, url_join, SetVolumePath, ExistingVolumePath, KeepExistingNames, KeepExistingDefaultStosGroup)"
  - "nornir:nornir-buildmanager/scripts/TEMAlign.sh and TEMBuildQuantized.sh at release 1.7.35 (CreateVikingXML without -Host)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/vikingxml.py at release 1.7.36 (umbrella b2575db: a8be930 mismatch warning and direct-children MergeChildren, 1373514 About.xml path counts)"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.36, CreateVikingXML on a copy of the Nornir tutorial volume, 2026-12-07: Sections/Section Comment reached section 696, a bare Section was added at the top of Volume, root path without host set path, a root Name mismatch logged the warning"
  - "nornir:nornir-buildmanager/nornir_buildmanager/importers/vikingvolume.py at release 1.7.35 (AdoptVikingVolume copies About.xml)"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.35 (sha256:d1072b325358), CreateVikingXML on a copy of the Nornir tutorial volume with About.xml files in /data and /data/volume, 2026-12-06: host in the volume folder, host in the parent, two different hosts, a root Name or Version that differs, two elements with one tag, a Section attribute, an element Nornir writes, DefaultStosGroup and path on the root, -Host, a malformed file"
---

# How About.xml works

What an `About.xml` file does to the {term}`VikingXML` files Nornir writes, the rules it merges by, and where to put
the parts of a VikingXML that must survive a rebuild.

`CreateVikingXML` rebuilds every VikingXML from the volume's metadata on each run, so a hand edit to a `.VikingXML`
is lost at the next `TEMBuild` or `TEMAlign` (four things are kept:
[What CreateVikingXML writes](what-createvikingxml-writes-and-when-it-rewrites.md)).
`About.xml` is the place for the rest. It is a small XML file with a `Volume` root that `CreateVikingXML` merges
into every VikingXML it writes for the volume: `Mosaic`, `Grid32`, `SliceToVolume` and any trial file. Viking and
Identity never read `About.xml`; they see only the merged result. This page describes Nornir 1.7.36 and says where
1.7.35 and earlier differ.

## What to put where

| Part of the VikingXML | Where it survives a rebuild |
|---|---|
| `VolumeToEndpoint` (annotation, OData and Export services) | `About.xml` in the volume folder ([Add a volume to the services](../how-to/add-a-volume-to-the-services.md), step 1) |
| `DefaultWebAnnotationUserSettings` (the volume's hotkeys) | `About.xml` in the volume folder ([How a volume's UserSettings.xml is served](how-a-volumes-usersettings-xml-is-served-and-updated.md)) |
| Any other element or attribute Nornir does not write | `About.xml` in the volume folder |
| The web address (`path`) | `-Host`, or a `host` attribute in `About.xml`, in the volume folder or one above it ([Move a volume to new web hosting](../how-to/move-a-volume-to-new-web-hosting.md)) |
| Volume and section names | The `.VikingXML` itself: `CreateVikingXML` keeps them ([Rename sections and volumes](../how-to/rename-sections-and-volumes-in-the-vikingxml.md)) |
| `DefaultStosGroup` | The `.VikingXML` itself: kept, and that group listed first ([Switch a published volume's default transform](../how-to/switch-a-volumes-default-transform.md)) |
| A value Nornir writes (scale, a section's transforms, a `StosGroup`) | Nowhere: change the volume's metadata and rebuild. `About.xml` cannot change it |

A typical volume `About.xml`:

```xml
<Volume host="https://<image server>/MyVolume">
  <VolumeToEndpoint Name="<database>"
                    Endpoint="https://websvc.<domain>/MyVolume/Annotation/Service.svc"
                    Authentication="https://<identity host>/" />
  <DefaultWebAnnotationUserSettings Uri="https://<image server>/MyVolume/UserSettings.xml" />
</Volume>
```

Put nothing else on the root: `host` and the child elements are all it needs (why: the root rule below).

## Which files are read

`CreateVikingXML` reads an `About.xml` in the volume folder and in each folder above it, starting at the top. In the
build appliance that is, for `/storage4/Volumes/MyVolume`: `/storage4/About.xml`, `/storage4/Volumes/About.xml`,
then `/storage4/Volumes/MyVolume/About.xml`. The filesystem root (`/`) is never read, and neither is a folder the
container does not see: a NAS folder above the mount point is invisible to it.

Each file is merged into the VikingXML already written, one after the other. A missing file is skipped. A file that
is not well-formed XML stops the run (troubleshooting below).

## The merge rules

1. **The root must match.** An `About.xml` merges only when every attribute its `Volume` has, that the VikingXML's
   `Volume` also has, has the same value. One differing attribute, for example a `Name` that no longer matches a
   renamed volume, and nothing from that file is merged: no elements, no attributes. Only its `host` still sets
   `path` (rule 5). From Nornir 1.7.36 this is logged as a warning: `<About.xml>: Name="<value>" (export has
   "<value>") does not match the export; skipped its other attributes and child elements (only the host was
   applied)`. In 1.7.35 and earlier nothing is logged.
2. **Attributes are added, never changed.** An attribute the VikingXML element lacks is copied in; one it already
   has keeps its value.
3. **An element is added when its tag is new.** It is copied, with everything inside it, to the top of `Volume`
   (several new elements end up in reverse order; XML comments are copied too). From Nornir 1.7.36, when the
   VikingXML element already has a **direct child** with that tag, the `About.xml` element is merged into each such
   child whose shared attributes match (rules 1 and 2 again), and is dropped otherwise; Nornir 1.7.35 and earlier
   match an element with that tag **anywhere inside**. So:
   - Two `About.xml` elements with the same tag: the first is added, the second is dropped.
   - From 1.7.36, a section is reached through the VikingXML's `Sections` element:
     `<Sections><Section Number="696" Comment="knife mark" /></Sections>` adds `Comment` to section 696 and to no
     other section; a section number the volume lacks is ignored. A bare `<Section .../>` under the root is added as
     a new element at the top of `Volume`, outside `Sections`, and the section's own entry is unchanged. 1.7.35 and earlier merge the bare form into section
     696.
   - `<Scale UnitsPerPixel="2.0" />` changes nothing: Nornir already wrote a `Scale` with its own value.
4. **Higher folders win for attributes and elements.** The top file is merged first, so its attributes and elements
   are in place before a lower file is read, and rules 1 to 3 keep them. A volume-folder `About.xml` whose `host`
   differs from a parent's `host` is therefore ignored, apart from its `host`.
5. **The lowest `host` sets `path`.** For each file with a `host` on its root, `path` becomes that host plus the
   folders from that `About.xml` down to the volume: `host="https://<image server>/"` in `/storage4/Volumes` gives
   `path="https://<image server>/MyVolume"`; the same `host` in the volume folder gives `path` the host itself, with
   a trailing `/`. The web server must therefore serve the volumes in the same folder layout as the build host.
6. **`-Host` wins over all of them.** It sets `path` after the merge; the `host` attribute an `About.xml` added stays
   in the file. From Nornir 1.7.36, an `About.xml` with a `path` on its root and no `host` sets `path` to that value
   as given. With neither `-Host` nor an `About.xml` `host` (or, from 1.7.36, `path`), the `path` of the file being
   replaced is kept (from Nornir 1.7.34).

```{mermaid}
flowchart TB
    accTitle: Order of the VikingXML merge
    accDescr: The VikingXML is rebuilt from the metadata. The names and DefaultStosGroup are kept from the old file. Then the About.xml in the top folder is applied, then the About.xml in each lower folder down to the volume folder, then -Host or the old path sets path. The result is the VikingXML that Viking opens.
    M["VikingXML rebuilt<br/>from the metadata"] --> K["Names and DefaultStosGroup<br/>kept from the old file"]
    K --> T["About.xml in the top folder"]
    T --> L["About.xml in each lower folder,<br/>down to the volume folder"]
    L --> H["-Host, or the old path"]
    H --> F["The VikingXML<br/>Viking opens"]
```

## Why it matters

The parts kept in `About.xml` are what connect the images to the annotations: without `VolumeToEndpoint` Viking
opens the volume as images only, and without its `DefaultWebAnnotationUserSettings` every annotator's hotkeys fall
back to a shared default that may record a different structure type for the same key. A rebuild that drops them
does not move a single annotation, but annotators lose access to them, or label new ones differently, until someone
notices. The merge reports nothing when it drops an element (and, before Nornir 1.7.36, when it skips a whole
file), so check the written file after changing an `About.xml`:

```bash
grep -E '<Volume |<VolumeToEndpoint|<DefaultWebAnnotationUserSettings' "$VOL/SliceToVolume.VikingXML"
```

`About.xml` is part of the volume: back it up with it
([Back up and roll back a whole volume](../how-to/back-up-and-roll-back-a-volume.md)) and copy it with it
([Copy or move a volume](../how-to/copy-or-move-a-volume.md)). `AdoptVikingVolume` copies an old volume's `About.xml`
([Adopt an old Viking-layout volume](../how-to/adopt-an-old-viking-volume.md)).

## Troubleshooting

| Message or symptom | Cause | Fix |
|---|---|---|
| `xml.parsers.expat.ExpatError: not well-formed (invalid token): line <n>, column <m>`, and `TEMBuild`, `TEMAlign` or `CreateVikingXML` stops at `CreateVikingXML` | An `About.xml` is not well-formed. The VikingXML is left written without any `About.xml` content and without `path`. | Fix the file (the log's `MergeAboutXML <vikingxml> <about.xml>` line just before names it), then run the step again. |
| `<About.xml>: <attribute>="<value>" (export has "<value>") does not match the export; skipped its other attributes and child elements (only the host was applied)` (Nornir 1.7.36 and later) | The root has an attribute that differs from the VikingXML (rule 1). | Leave only `host` on the root. |
| An element or attribute from `About.xml` is missing; nothing in the log | Before Nornir 1.7.36: the root has an attribute that differs from the VikingXML (rule 1). Any version: a parent `About.xml` has a different `host` (rule 4), the tag was already there (rule 3), or (from 1.7.36) the element is not under the parent the VikingXML has it under, such as `Section` outside `Sections`. | Leave only `host` on the root; keep one `host`; put elements in one file, nested as in the VikingXML. |
| `path` names the parent's address plus an unexpected folder | A `host` in a parent folder (rule 5). | Put the `host` in the volume folder's `About.xml`, or run with `-Host`. |
| `<file> has no volume path: pass -Host <volume URL> or put an About.xml with a host in the volume folder or a parent` although the file has a `path` | Nornir 1.7.35 or earlier, and the `About.xml` gives `path` directly, not `host`. It is copied (rule 2), but Nornir does not count it, and an old file's `path` replaces it. From 1.7.36 such a `path` counts. | Use `host`, or Nornir 1.7.36. |
