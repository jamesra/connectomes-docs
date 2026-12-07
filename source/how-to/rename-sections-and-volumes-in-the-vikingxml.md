---
page-kind: how-to
sources:
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/vikingxml.py (CreateVikingXML, KeepExistingNames, ExistingVolumePath, ParseSection)"
  - "nornir:nornir-buildmanager/tests/operations/test_vikingxml_keep_names.py"
  - "nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml (CreateVikingXML -OutputFile -StosGroup -StosMap -Host)"
  - "nornir:nornir-buildmanager/scripts/TEMBuild.sh, TEMAlign.sh (CreateVikingXML steps)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/importers/idoc.py, importers/shared.py (section name from the capture folder name)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/volumemanager/volumemanager.py (volume name from the folder name)"
  - "Viking-Net4.8:Clients/VolumeModel/Volume.cs, Section.cs (Name attributes)"
  - "Viking-Net4.8:Clients/Viking/NGVV/UI/State.cs (GetVolumeCachePath: cache folder named after the volume)"
  - "Viking-Net4.8:Clients/Viking/NGVV/UI/VolumeControls/SectionList.cs, UI/Forms/VikingMain.cs (Sections tab, window title)"
  - "Viking:Servers/IdentityServer/Viking.Identity.Server.Extensions/Services/VikingXmlCatalog.cs (ComputeContentHash covers names)"
  - "image:nornir:prod-1.7.32 behaviour (a local pre-release build) and nornir-buildmanager 1.7.34, run on copies of the Nornir tutorial volume"
---

# Rename sections and volumes in the VikingXML

Give a volume and its sections the names Viking shows, by editing the {term}`VikingXML` file; later exports keep them.

A name is a label only. Viking finds each section by its number, and every annotation is stored against the section
number, so renaming never moves or loses tracing. Names help readers: a section probed for a small molecule
(`696 GABA`) or a damaged one (`512 folded`) is easier to spot in Viking's **Sections** list than a bare number.

## Where the names come from

| Name | Nornir's default | Where Viking shows it |
|---|---|---|
| Volume (`Name` on `<Volume>`) | The volume folder's name when the volume was made (`volume` in the tutorial) | Window title; the name of Viking's local image cache folder |
| Section (`Name` on `<Section>`) | The text after the number in the capture folder name (`0696_GABA` gives `GABA`), otherwise the number with four digits (`0696`) | **Sections** list and the section chooser |

`CreateVikingXML` writes these into each `.VikingXML` file. From Nornir 1.7.21, when the file already exists, it
keeps the volume name and every non-empty section name already in it, and rebuilds everything else from the volume.
So edit the names in the file once; `TEMBuild`, `TEMAlign` and hand-run exports leave them alone.

## Before you start

- A shell in the build appliance with the volume folder in `VOL` ([Build a volume](build-a-volume.md)).
- Which files you publish. `TEMBuild` writes `Mosaic.VikingXML`, `TEMAlign` writes `Grid32.VikingXML` and
  `SliceToVolume.VikingXML`. Each file keeps its own names, so rename in each one readers open.
- No pipeline running on the volume.

## 1. Back up the file

```bash
cp -p "$VOL/SliceToVolume.VikingXML" "$VOL/../SliceToVolume.VikingXML.before-rename"
```

Keep the copy outside the volume folder ([Re-run a build after a change](re-run-a-build-after-a-change.md), "Do not
delete derived data").

## 2. See the current names

```bash
grep -o '<Volume [^>]*>\|<Section [^>]*>' "$VOL/SliceToVolume.VikingXML" | grep -o 'Number="[0-9]*"\|Name="[^"]*"'
```

The first `Name` is the volume's; then one `Number` and `Name` per section.

## 3. Change the names

Edit the `Name` attributes in a text editor, or with `sed`. Change only `Name`; leave `Number` and `Path` as they are.

```bash
sed -i -e 's/<Volume Version="2" Name="volume"/<Volume Version="2" Name="RC2 tutorial"/' \
  -e 's/Number="696" Path="TEM\/0696" Name="0696"/Number="696" Path="TEM\/0696" Name="696 GABA"/' \
  "$VOL/SliceToVolume.VikingXML"
```

Run step 2 again to check. Keep the file well-formed: an `&` must be written `&amp;`, and `<` or `"` cannot appear
in a name.

## 4. Check that a re-export keeps them

```bash
nornir-build CreateVikingXML "$VOL" -OutputFile SliceToVolume -StosGroup SliceToVolume1 \
  -StosGroup SliceToVolumeLinear1 -StosMap SliceToVolume
grep -o '<Volume [^>]*>\|<Section [^>]*>' "$VOL/SliceToVolume.VikingXML" | grep -o 'Name="[^"]*"'
```

On the tutorial volume, both a hand-run export and `TEMAlign "$VOL" -start-at SliceToVolume` kept `RC2 tutorial` and
`696 GABA`. A section added to the volume later gets Nornir's default name; rename it the same way.

## 5. Tell Viking users and Identity

- **Volume renamed:** Viking stores downloaded tiles in a cache folder named after the volume, so the next time a
  user opens it, Viking downloads its tiles again into a new folder. The old folder stays on their disk until they
  delete it ([Clear Viking's image cache](clear-vikings-image-cache.md)).
- **Any name changed, on a volume Identity serves:** Identity compares the VikingXML files of a volume's mirrors by
  their content, and names are content. Open the volume's context in the Identity management site and click
  **Re-read VikingXML and check all mirrors**, as in
  [Move a volume to new web hosting](move-a-volume-to-new-web-hosting.md), step 4. Until then a mirror can show
  `Content differs from the image set`.

## Go back to Nornir's name

Set the name to empty (`Name=""`) and export again (step 4): an empty name is replaced with Nornir's default. On
the tutorial volume, `696 GABA` set to `""` came back as `0696`.

To reset every name, export to a new file name (`-OutputFile`), which starts with no names to keep, then replace the
old file with it. A new file also has no `path` (the volume's web address) unless an `About.xml` gives one, so pass
`-Host <volume URL>` as in [Move a volume to new web hosting](move-a-volume-to-new-web-hosting.md), step 2. Deleting
the old file has the same effect: from Nornir 1.7.34, an export without `-Host` keeps the `path` of the file it
replaces, and there is then none to keep.

## CreateVikingXML options

| Option | What it does |
|---|---|
| `-OutputFile <name>` | Required. The file to write in the volume folder; `.VikingXML` is added if missing. Names are kept from the file of this name only. |
| `-StosGroup <group>` | A transform group Viking can show the volume in, such as `SliceToVolume1`. Repeat it for each group. Without it, only the unregistered mosaics are written. |
| `-StosMap <map>` | The {term}`StosMap` that says which pairs the groups use. Without it, only the unregistered mosaics are written. |
| `-Host <url>` | The volume's web address, written as `path`. Without it, an `About.xml` host or (from Nornir 1.7.34) the old file's `path` is kept ([Move a volume to new web hosting](move-a-volume-to-new-web-hosting.md)). |

The names are always kept: there is no option to turn that off.

## Troubleshooting

| Message or symptom | Cause | Fix |
|---|---|---|
| `Could not read the existing <path> to keep its names; using metadata names: <error>` | The edit left the file malformed (a stray `&`, `<` or quote). The new export uses Nornir's names. | Restore the backup (step 1) and edit again. |
| A renamed section shows its number again | The name was set in a different `.VikingXML` from the one Viking opens, or set to `""`. | Rename in the file Viking opens (step 2 on that file). |
| Viking shows the old volume name | Viking opened a copy of the file from another address, or the user's **Recent Volumes** entry points elsewhere. | Open the file's own URL ([Connect to a volume](connect-to-a-volume.md)). |
| `Content differs from the image set` on a mirror in Identity | The names changed the file's content. | Step 5. |
