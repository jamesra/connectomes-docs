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
| RPC1 | Rabbit retina in early retinal degeneration (a pathoconnectome), serial-section TEM at 2.18 nm per pixel with CMP | Pfeiffer RL et al. (2020) A pathoconnectome of early neurodegeneration: network changes in retinal degeneration. *Experimental Eye Research* 199: 108196 [doi:10.1016/j.exer.2020.108196](https://doi.org/10.1016/j.exer.2020.108196). Pfeiffer RL et al. (2019) Pathoconnectome analysis of Müller cells in early retinal remodeling. *Advances in Experimental Medicine and Biology* 1185: 365-370 [doi:10.1007/978-3-030-27378-1_60](https://doi.org/10.1007/978-3-030-27378-1_60) (names the volume RPC1). |

(rc1-volume-positions-stale)=
## RC1 volume positions

RC1's stored volume positions (`VolumeX`, `VolumeY`, `VolumeShape` in OData and exports) are **stale against the
2026-12-03 registration**: the last Update Volume Positions run was 2026-11-17/18, before the slice-to-volume
transforms changed. Every section after 3 is off. Mapping the stored positions through the current registration (2026-12-07): half of
the locations of four bipolar classes are off by 0.6 µm or less, one in ten by more than 3 µm and one in a hundred by
more than 6 µm; whole sections differ (section 222: median 2.3 µm; sections 108, 349 and 371: about 1.6 µm). Section 222's
offset is a registration fault, not only staleness: its 2026-11-22 slice-to-slice pair with 221 is worse than the
old one, so treat its volume positions as suspect even after a refresh until the pair is fixed. Mosaic
positions (`X`, `Y`, `MosaicShape`) are correct. Until the positions are refreshed, use mosaic positions for
measurements within a section, and check the sections an analysis depends on before trusting distances across
sections from volume positions
([Check that an annotated volume's positions are in one frame](../how-to/check-that-an-annotated-volumes-positions-are-in-one-frame.md)).
