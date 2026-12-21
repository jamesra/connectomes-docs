---
page-kind: reference
---

# Annotated volumes

Viking users trace cells and their connections on the volumes Nornir builds. This page says how those annotations relate to a volume's files, for every annotated volume.

## What annotations are
- An annotation is a position in the volume frame. The frame comes from the section mosaics (Stage, Prune, Translated_Prune, Grid), the slice-to-slice alignment (stos, SliceToVolume) and the tile coordinates Viking reads.
- A volume has annotations when it has an annotation server. The Identity server is the authority on whether annotations exist for a volume.
- `https://websvc.codepharm.net/<Vol>/OData/$metadata` returning 200 is a convenient indicator, not the authority. A 404 suggests no annotation server. If Identity cannot be asked, treat the volume as annotated.
- Lock the mosaic transforms once the volume has an annotation server.

## What a change does to them
- A change to a section's mosaic moves every annotation on that section.
- A change to the alignment moves the annotations on the changed sections; the server operator then runs `update-positions` to carry them.
- Rebuilding tiles and pyramids from the existing Grid mosaics leaves every coordinate where it was.
