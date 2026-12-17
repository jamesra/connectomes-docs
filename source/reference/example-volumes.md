---
page-kind: reference
---

# Example volumes

Volumes whose images may appear in examples, figures and movies on this site, and the peer-reviewed publication
that makes each one public.

Rule: a volume may appear when Everyone or Anonymous has Read access to it; RC1 and RPC1 are also public. Any other
volume stays out. Add a volume to the table only after checking that grant on the Identity management site, and give
its paper citation if it has one.

| Volume | Tissue | Publication |
|---|---|---|
| RC1 | Rabbit retina, serial-section TEM (70 nm sections, 2.18 nm per pixel) with CMP | Anderson JR et al. (2011) Exploring the retinal connectome. *Molecular Vision* 17: 355-379 [PMC3036568](https://pmc.ncbi.nlm.nih.gov/articles/PMC3036568/). Anderson JR et al. (2009) A computational framework for ultrastructural mapping of neural circuitry. *PLoS Biology* 7(3): e1000074 [doi:10.1371/journal.pbio.1000074](https://doi.org/10.1371/journal.pbio.1000074). |
| RC2 | Rabbit retina, serial-section TEM; Nornir's test data use sections 690-697 | Marc RE et al. (2013) Retinal connectomics: towards complete, accurate networks. *Progress in Retinal and Eye Research* 37: 141-162 [PMID 24016532](https://pubmed.ncbi.nlm.nih.gov/24016532/) (volume parameters); allowed by James Anderson, 2026-12-05. |
| RPC1 | Rabbit retina in early retinal degeneration (a pathoconnectome), serial-section TEM at 2.18 nm per pixel with CMP | Pfeiffer RL et al. (2020) A pathoconnectome of early neurodegeneration: network changes in retinal degeneration. *Experimental Eye Research* 199: 108196 [doi:10.1016/j.exer.2020.108196](https://doi.org/10.1016/j.exer.2020.108196). Pfeiffer RL et al. (2019) Pathoconnectome analysis of Müller cells in early retinal remodeling. *Advances in Experimental Medicine and Biology* 1185: 365-370 [doi:10.1007/978-3-030-27378-1_60](https://doi.org/10.1007/978-3-030-27378-1_60) (names the volume RPC1). |

## RC1 volume positions

RC1's stored volume positions (`VolumeX`, `VolumeY`, `VolumeShape` in OData and exports) match its current slice-to-volume registration. The mosaic positions (`X`, `Y`, `MosaicShape`) are the stored truth, and the volume positions are a copy mapped through the registration ([Check that an annotated volume's positions are in one frame](../how-to/check-that-an-annotated-volumes-positions-are-in-one-frame.md)).
