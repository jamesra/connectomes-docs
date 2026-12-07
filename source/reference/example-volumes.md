---
page-kind: reference
---

# Example volumes

Volumes whose images may appear in examples, figures and movies on this site, and the peer-reviewed publication
that makes each one public.

Rule (James Anderson, 2026-12-05): "RC1 for now but any volume appearing in a peer-reviewed publication is OK."
Add a volume only with a citation to a paper that shows its data.

| Volume | Tissue | Publication |
|---|---|---|
| RC1 | Rabbit retina, serial-section TEM (70 nm sections, 2.18 nm per pixel) with CMP | Anderson JR et al. (2011) Exploring the retinal connectome. *Molecular Vision* 17: 355-379 [PMC3036568](https://pmc.ncbi.nlm.nih.gov/articles/PMC3036568/). Anderson JR et al. (2009) A computational framework for ultrastructural mapping of neural circuitry. *PLoS Biology* 7(3): e1000074 [doi:10.1371/journal.pbio.1000074](https://doi.org/10.1371/journal.pbio.1000074). |
| RC2 | Rabbit retina, serial-section TEM; Nornir's test data use sections 690-697 | Marc RE et al. (2013) Retinal connectomics: towards complete, accurate networks. *Progress in Retinal and Eye Research* 37: 141-162 [PMID 24016532](https://pubmed.ncbi.nlm.nih.gov/24016532/) (volume parameters); allowed by James Anderson, 2026-12-05. |

(rc1-volume-positions-stale)=
## RC1 volume positions

RC1's stored volume positions (`VolumeX`, `VolumeY`, `VolumeShape` in OData and exports) are **stale against the
2026-12-03 registration**: the last Update Volume Positions run was 2026-11-17/18, before the slice-to-volume
transforms changed. Every section after 3 is off, by up to about 1.1 µm (checked 2026-12-07). Mosaic positions (`X`,
`Y`, `MosaicShape`) are correct. Until the positions are refreshed, use mosaic positions for measurements within a
section, and treat distances across sections from volume positions as accurate to about 1 µm
([Check that an annotated volume's positions are in one frame](../how-to/check-that-an-annotated-volumes-positions-are-in-one-frame.md)).
