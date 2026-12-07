---
page-kind: explanation
sources:
  - nornir:nornir-imageregistration/nornir_imageregistration/files/mosaicfile.py
  - nornir:nornir-imageregistration/nornir_imageregistration/files/stosfile.py
  - nornir:nornir-imageregistration/nornir_imageregistration/transforms/factory.py
  - nornir:nornir-imageregistration/nornir_imageregistration/transforms/rigid.py
  - nornir:nornir-imageregistration/nornir_imageregistration/transforms/matrixtransform.py
  - nornir:nornir-imageregistration/docs/flip_flop_mosaic_coordinates.md
  - nornir:nornir-imageregistration/tests/test_stosfile_scale.py
  - nornir:nornir-imageregistration/tests/test_mosaicfile_flip_flop.py
  - nornir:nornir-buildmanager/nornir_buildmanager/operations/vikingxml.py
  - Viking:Geometry/Transforms/TransformFactory.cs
  - "Viking:Geometry/Transforms/CenteredAffineTransform.cs (CenteredSimilarity2D and FixedCenterOfRotationAffine, dev commit 798638bae, Net4.8 commit eb4591bf9)"
  - Viking:GeometryTests/TransformFactoryTest.cs
  - Viking:GeometryTests/StosRigidFamilyParseTests.cs
  - "Viking-Net4.8:VikingChangelog.md (1.2.157, not yet released)"
  - Viking:Clients/VolumeModel/Volume.cs
  - Viking:Clients/VolumeModel/CreateStosGridTransformThreadingObj.cs
  - Viking:Clients/VikingAU/VikingAU.csproj
  - Viking:Servers/SectionCorrectionBuilder/SectionCorrectionBuilder.csproj
  - Viking-Net4.8:Geometry/Transforms/TransformFactory.cs
  - Viking-Net4.8:Clients/VolumeModel/VikingXMLUtils.cs
  - Sam2Trainer:SegmentationServer/segmentation_server/segmentation_server/viking_volume.py
  - Sam2Trainer:sam2_segmentation_trainer/data/projection.py
  - Sam2Trainer:tests/test_projection.py
---

# Transform files across the repositories

Nornir writes each section's tile placement and registration as text files; Viking, the correction and segmentation
servers and the SAM2 trainer read them with their own parsers. This page says who reads what, so a change on one
side does not quietly break the other.

These files are how every annotation lands on the right tissue. A transform that one reader parses differently from
the writer puts a cell's outline a few micrometres from the membrane it traced, or on the wrong section, without an
error. What the transforms do to the images: [Alignment theory](alignment-theory.md); the annotation side:
[Mosaic space and volume space](annotation-data-model.md#mosaic-space-and-volume-space).

## Three files, five readers

```{mermaid}
flowchart TB
    accTitle: Three transform files, five readers
    accDescr: nornir-build and Pyre, in Python, write the .mosaic, .stos and VikingXML files. Five readers use them: in C#, the Viking client, VikingAU and the corrections server; in Python, the segmentation server and the SAM2 trainer.
    nb["Writers (Python):<br/>nornir-build,<br/>Pyre"] --> f[".mosaic, .stos,<br/>VikingXML"]
    f --> cs["Readers (C#):<br/>Viking client,<br/>VikingAU,<br/>corrections<br/>server"]
    f --> py["Readers<br/>(Python):<br/>segmentation<br/>server,<br/>SAM2 trainer"]
```

| File | Holds | Written by | Read by |
|---|---|---|---|
| `.mosaic` | One transform per tile: where each camera tile sits in its section's {term}`mosaic` | `MosaicFile.Save` in `nornir-imageregistration` (`files/mosaicfile.py`) | Nornir; Viking's `Geometry` library (`TransformFactory.LoadMosaic`) in the client, VikingAU and the corrections builder |
| `.stos` | One {term}`slice-to-slice transform` from a mapped section to a control section | `StosFile.Save` (`files/stosfile.py`); Pyre | Nornir; Viking `Geometry` (`TransformFactory.ParseStos`); the SAM2 trainer (`data/projection.py`) |
| {term}`VikingXML` | Sections, channels, {term}`tile pyramid`s and {term}`tileset`s, the mosaic transforms and the {term}`StosGroup`s | `nornir_buildmanager/operations/vikingxml.py` | Viking `VolumeModel` (`Volume.cs`, `Section.cs`); the segmentation server (`viking_volume.py`, tilesets only); the SAM2 trainer (stos group); the corrections server (through each volume's VikingXML address) |

The VikingXML elements and attributes are described in Viking's reference:
[VikingXML](../reference/viking/server/server/viking_volume_xml.rst). The segmentation server's parser is written to
match the client's (its docstring names the C# files it mirrors), so a VikingXML change has two parsers to update.

The C# readers exist twice: Viking `dev` (servers, VikingAU, the gRPC client) and Viking `Net4.8` (the client
annotators run). A fix to `Geometry` in one branch is not in the other until it is copied
([Make a change that spans repositories](../how-to/make-a-cross-repo-change.md)).

## The transform line

Both files store each transform as one ITK-style line: a type name, `vp` and the variable parameters, `fp` and the
fixed parameters. In a `.stos` file it is the seventh line, after the two image paths, two `0` lines and the two image
sizes. Numbers are written X before Y, while Nornir's arrays are `[Y, X]`. Nornir picks the type name from the
transform it holds:

% check: skip needs nornir-imageregistration installed; output below is from a run on 2026-12-06
```python
import nornir_imageregistration.transforms.rigid as r
print(r.Rigid([10, 20], [0, 0], 0.1).ToITKString())                        # offset (Y=10, X=20)
print(r.CenteredSimilarity2DTransform([10, 20], [0, 0], 0.1, 1.05).ToITKString())
print(r.Rigid([10, 20], [0, 0], 0.1, flip_ud=True).ToITKString())
```

```text
Rigid2DTransform_double_2_2 vp 3 0.1 20.0 10.0 fp 2 0.0 0.0
CenteredSimilarity2DTransform_double_2_2 vp 6 1.05 -0.1 0.0 0.0 20.0 10.0 fp 0
FixedCenterOfRotationAffineTransform_double_2_2 vp 8 -0.0998... -0.995... 0.995... -0.0998... 20.0 10.0 0 0 fp 2 0.0 0.0
```

A rotation with a scale other than 1 becomes `CenteredSimilarity2D`, and a flipped section becomes an affine
transform. Which reader accepts which name (checked 2026-12-07; Viking columns as of Viking 1.2.157, see below):

| Type name | Nornir writes it for | Viking `.mosaic` | Viking `.stos` | SAM2 trainer `.stos` |
|---|---|---|---|---|
| `GridTransform_double_2_2` | Refined mosaics and registrations | Yes | Yes | Yes (the only one) |
| `MeshTransform_double_2_2` | Control-point (mesh) transforms | Yes | Yes | No |
| `Rigid2DTransform_double_2_2` | Translation or rotation, scale 1 (imported tile positions) | Yes | Yes | No |
| `CenteredSimilarity2DTransform_double_2_2` | Rotation with scale | Yes, from 1.2.157 | Yes, from 1.2.157 | No |
| `FixedCenterOfRotationAffineTransform_double_2_2` | Flipped (mirrored) rigid transforms, affine matrices | Yes, from 1.2.157 | Yes, from 1.2.157 | No |
| `LegendrePolynomialTransform_double_2_2_1` | Only a compatibility copy for the old SCI ir-tools | Yes | No (logged, see below) | No |
| `TranslationTransform_double_2_2` | Never (old mosaics only; Nornir cannot read it) | Yes | No | No |

Viking reads `CenteredSimilarity2D` and `FixedCenterOfRotationAffine` from Viking 1.2.157 (not yet released; `Net4.8`
commit eb4591bf9, `dev` commit 798638bae, so VikingAU and the corrections builder from that `dev` commit). Its tests
(`StosRigidFamilyParseTests`) match Nornir's own mapping of both types to within 1e-6 pixel. Before that, a
`CenteredSimilarity2D` section was left unaligned without a message, and a `FixedCenterOfRotationAffine` `.stos`
stopped the volume loading. In practice these types appear in brute-force output, which no VikingXML exports;
no exported group of RC1 or RC2 held one when Nornir searched every `.stos` and `.mosaic` (2026-12-07).

For a type it does not read, Viking returns no transform, so that tile or section is missing from the view. From
1.2.157 it also logs an error naming the type. For a `.stos` it names both sections:
`Viking cannot read the transform type <type> in the registration <sections>; that section is not aligned. Viking reads Grid, Mesh, Rigid2D, CenteredSimilarity2D and FixedCenterOfRotationAffine transforms.`
For a `.mosaic` tile it names the tile: `Viking cannot read the transform type <type> of tile <file name>; that tile is not placed.`
(before, it only stopped at a `Debug.Assert` in a Debug build). Legendre `.stos` files are refused this way on purpose:
the old reader was single precision, moved the centre and had no test. The SAM2 trainer reads only grid transforms,
and only stos groups in which every section maps straight to one reference section; for a chained group it reports
the volume and keeps the centroid placement.

So the transforms Viking opens (a section's mosaic with `UseForVolume`, and the volume's default StosGroup) must be
grid, mesh, Rigid2D, CenteredSimilarity2D or FixedCenterOfRotationAffine (grid, mesh or Rigid2D for Viking before
1.2.157). The other types are fine in intermediate files that only Nornir
reads, such as brute-force `.stos` results.

```{caution}
**Matrix order of `FixedCenterOfRotationAffine`.** Viking reads its four matrix values the way Nornir does:
`X' = v2·dX + v0·dY`, `Y' = v3·dX + v1·dY`, where `dX, dY` is the point minus the fixed centre (`fp`). ITK documents
the row-major order, `X' = v0·dX + v1·dY`, `Y' = v2·dX + v3·dY`. A file of this type written by ITK, elastix or another
tool rather than Nornir can therefore come out mirrored or rotated in Viking without any error. Convert such files
through Nornir, or check one section against its images, before Viking opens them.
```

## What a change must keep

- **A new transform type, or a new form of an old one**, needs a parser in Viking `Geometry` in both branches, a
  decision for the SAM2 trainer, and a test file both sides read, before Nornir writes it into anything Viking opens.
- **Numbers are written with a dot.** Python's `str(float)` always does; Viking `dev` parses with the invariant
  culture (`TransformFactoryTest.TransformParametersParseIsCultureInvariant`). Viking `Net4.8` still parses with the
  computer's own culture, so on a computer set to a comma-decimal language its numbers can be misread.
- **Axis order and flips** follow Nornir's
  [flip and flop contract](https://github.com/jamesra/nornir-imageregistration/blob/dev/docs/flip_flop_mosaic_coordinates.md);
  a change there moves every tile in Viking.
- **Annotations are stored in mosaic space**, so a change to how a `.mosaic` places tiles moves the tissue under
  existing annotations. Plan it as a mosaic replacement
  ([Keeping annotations safe while rebuilding](keeping-annotations-safe-while-rebuilding.md)).

## The tests on each side

Run the readers' tests after a change to any of these files. Nornir (with `NORNIR_HEADLESS=1`, from the umbrella
root):

```bash
NORNIR_HEADLESS=1 python -m pytest nornir-imageregistration/tests/test_stosfile_scale.py nornir-imageregistration/tests/test_mosaicfile_flip_flop.py -q
```

Viking `Geometry` (the same project in each branch):

```powershell
dotnet test Viking/GeometryTests/GeometryTests.csproj --filter "FullyQualifiedName~TransformFactoryTest|FullyQualifiedName~StosRigidFamilyParseTests"
```

SAM2 trainer projection (in the Sam2Trainer checkout, with its environment):

```bash
python -m unittest tests.test_projection
```

No test today reads one file with all three parsers; the `GeometryTests/*.stos` files in Viking are the nearest
shared fixtures. Setting up each repository: [Build and test the tools from source](../how-to/build-and-test-from-source.md).
