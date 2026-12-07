---
page-kind: reference
sources:
  - "Papers:19855814.pdf (Anderson et al. 2009, PLoS Biology)"
  - "Papers:21118201.pdf (Anderson et al. 2011, Journal of Microscopy)"
  - "Papers:20713087.pdf (Tasdizen et al. 2010, Journal of Neuroscience Methods)"
  - "Papers:21311605.pdf (Anderson et al. 2011, Molecular Vision)"
  - "PubMed metadata for PMIDs 19855814, 20713087, 21118201, 21311605 (2026-12-06)"
  - "Viking-Net4.8:Clients/Viking/NGVV/UI/Forms/VikingMain.cs (window title shows the Viking version)"
  - "nornir:VERSION"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/Scale() (2026-12-06)"
---

# Cite the data and tools

What to cite, and what to record in your methods, when a paper uses a volume, its annotations, Viking or Nornir.

## The volume

Cite the paper that published the volume. For RC1 and RC2 the papers are in
[Example volumes](example-volumes.md). For another volume, ask the lab that built it.

## The tools

| You used | Cite |
|---|---|
| Viking (viewing, tracing, annotation exports) | Anderson JR, Mohammed S, Grimm B, Jones BW, Koshevoy P, Tasdizen T, Whitaker R, Marc RE (2011) The Viking viewer for connectomics: scalable multi-user annotation and summarization of large volume data sets. *Journal of Microscopy* 241(1): 13-28. [doi:10.1111/j.1365-2818.2010.03402.x](https://doi.org/10.1111/j.1365-2818.2010.03402.x) |
| The overall method: serial-section TEM capture, mosaicking, registration, CMP, annotation | Anderson JR, Jones BW, Yang JH, et al. (2009) A computational framework for ultrastructural mapping of neural circuitry. *PLoS Biology* 7(3): e1000074. [doi:10.1371/journal.pbio.1000074](https://doi.org/10.1371/journal.pbio.1000074) |
| The mosaicking and section-registration algorithms (Fourier-shift tile matching, non-linear deformation) | Tasdizen T, Koshevoy P, Grimm BC, Anderson JR, Jones BW, Watt CB, Whitaker RT, Marc RE (2010) Automatic mosaicking and volume assembly for high-throughput serial-section transmission electron microscopy. *Journal of Neuroscience Methods* 193(1): 132-144. [doi:10.1016/j.jneumeth.2010.08.001](https://doi.org/10.1016/j.jneumeth.2010.08.001) |
| Nornir (building a volume) | No Nornir paper yet. Cite Anderson et al. (2009) above and the source code with its version: [github.com/jamesra/nornir](https://github.com/jamesra/nornir) |

If you measure process thickness from annotation circles, the largest-circle convention is described in the RC1
paper (Anderson et al. 2011, *Molecular Vision*; listed in [Example volumes](example-volumes.md)).

## Record in your methods

Annotations change as tracing continues, so a count or network is only reproducible with these.
[Make an analysis reproducible](../how-to/make-an-analysis-reproducible.md) saves the rows, dates and software
versions for you.

| Record | Where to find it |
|---|---|
| Volume name | The address you queried, for example `RC1` in `https://websvc.codepharm.net/RC1/OData/` |
| Structure IDs of the cells you analysed | The `ID` field; the same number finds the cell in Viking |
| Date you downloaded the annotations | Your own record; keep the downloaded files |
| Queries or export addresses | Copy them from your script or browser ([Query annotations with OData](../how-to/query-annotations-with-odata.md)) |
| Pixel size and section thickness | [`Scale()`](https://websvc.codepharm.net/RC1/OData/Scale()) for the volume |
| Viking version, if you traced or captured figures | The Viking window title, for example `RC1 — Viking 1.2.152` |
| Sections, downsample and channels of each figure | See [Make figures from a volume](../how-to/capture-images-and-frames.md) |

Cell classes are annotators' labels at the date you downloaded them. Say so, and say how you checked the classes
you rely on.
