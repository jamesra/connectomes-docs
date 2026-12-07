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
  - Viking:GeometryTests/TransformFactoryTest.cs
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
    nb["nornir-build, Pyre<br/>(Python, writes)"] --> f[".mosaic, .stos,<br/>VikingXML"]
    f --> vc["Viking client,<br/>VikingAU (C#)"]
    f --> cs["Corrections<br/>server (C#)"]
    f --> ss["Segmentation<br/>server"]
    f --> tr["SAM2 trainer"]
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
transform. Which reader accepts which name (checked 2026-12-06):

| Type name | Nornir writes it for | Viking `.mosaic` | Viking `.stos` | SAM2 trainer `.stos` |
|---|---|---|---|---|
| `GridTransform_double_2_2` | Refined mosaics and registrations | Yes | Yes | Yes (the only one) |
| `MeshTransform_double_2_2` | Control-point (mesh) transforms | Yes | Yes | No |
| `Rigid2DTransform_double_2_2` | Translation or rotation, scale 1 (imported tile positions) | Yes | Yes | No |
| `CenteredSimilarity2DTransform_double_2_2` | Rotation with scale | No | No | No |
| `FixedCenterOfRotationAffineTransform_double_2_2` | Flipped rigid transforms, affine matrices | No | No (`NotImplementedException`) | No |
| `LegendrePolynomialTransform_double_2_2_1` | Only a compatibility copy for the old SCI ir-tools | Yes | No (see below) | No |
| `TranslationTransform_double_2_2` | Never (old mosaics only; Nornir cannot read it) | Yes | No | No |

Viking returns no transform for a type it does not know (a `Debug.Assert` in a Debug build), so that tile or section
is missing from the view rather than reported. The `.stos` reader lower-cases the name before comparing, and its
Legendre case is written in mixed case, so that case never matches. The SAM2 trainer reads only grid transforms, and only stos groups in
which every section maps straight to one reference section; for a chained group it reports the volume and keeps the
centroid placement.

So the transforms Viking opens (a section's mosaic with `UseForVolume`, and the volume's default StosGroup) must be
grid, mesh or Rigid2D. The other types are fine in intermediate files that only Nornir reads, such as brute-force
`.stos` results.

## What a change must keep

- **A new transform type, or a new form of an old one**, needs a parser in Viking `Geometry` in both branches, a
  decision for the SAM2 trainer, and a test file both sides read, before Nornir writes it into anything Viking opens.
- **Numbers are written with a dot.** Python's `str(float)` always does; Viking `dev` parses with the invariant
  culture (`TransformFactoryTest.TransformParametersParseIsCultureInvariant`). Viking `Net4.8` still parses with the
  computer's own culture, so on a computer set to a comma-decimal language its numbers can be misread.
- **Axis order and flips** follow Nornir's
  [flip and flop contract](https://github.com/jamesra/nornir/blob/dev/nornir-imageregistration/docs/flip_flop_mosaic_coordinates.md);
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
dotnet test Viking/GeometryTests/GeometryTests.csproj --filter "FullyQualifiedName~TransformFactoryTest"
```

SAM2 trainer projection (in the Sam2Trainer checkout, with its environment):

```bash
python -m unittest tests.test_projection
```

No test today reads one file with all three parsers; the `GeometryTests/*.stos` files in Viking are the nearest
shared fixtures. Setting up each repository: [Build and test the tools from source](../how-to/build-and-test-from-source.md).
