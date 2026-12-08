---
page-kind: landing
---

# Start here: scientist

For biologists and analysts who use the volumes and traced cells to answer questions about neural circuits. You do
not need to program.

## First steps

1. [From tissue to circuit](../explanation/tissue-to-circuit.md): how tissue becomes a traced circuit.
2. [Example volumes](../reference/example-volumes.md): the volumes the documentation uses. RC1's volume positions are
   currently stale ({ref}`RC1 volume positions <rc1-volume-positions-stale>`); check a cell with
   [Check a cell's volume positions are current before an analysis](../how-to/check-a-cells-volume-positions-are-current-before-an-analysis.md).
3. [Install Viking](../how-to/install-viking.md): download and install the Viking client.
4. [Your first Viking session](../tutorials/first-viking-session.md): open RC1 without an account and follow one
   cell to its synapses.
5. [Annotation data model](../explanation/annotation-data-model.md): structures, locations and links, and what they
   mean in the tissue.
6. [Export annotations](../how-to/export-annotations.md): a cell's synapses and gap junctions as CSV.
7. [Analyse a cell's network](../tutorials/analyze-a-cell-network.md): from one cell to its partners and a network
   you can analyse, with cell 410 to explore.

## Understand the data

- [Glossary](../reference/glossary.md): terms used on every page.
- [How Nornir builds a volume](../explanation/nornir-tem-pipeline.md): what each step does to the tissue images.
- [Alignment theory](../explanation/alignment-theory.md): how a leftover alignment error looks when you trace.
- [How Viking is used to trace circuits](../explanation/viking.md): the ideas behind the tool, and which page shows
  each action.
- [How automatic segmentation works](../explanation/automatic-segmentation.md): what the proposals are and how far
  to trust them.
- [Recognise structures in the tissue](../explanation/recognise-structures.md): what synapses, gap junctions and the
  common structure types look like in the image.
- [Which labels to trust](../explanation/which-labels-to-trust.md): label history, review tags and tracing extent.
- [Statistics across cells and tracing bias](../explanation/statistics-across-cells-and-tracing-bias.md): one value
  per cell, choosing cells, and how unfinished tracing biases counts.

## Look at cells in Viking

- [Connect to a volume](../how-to/connect-to-a-volume.md): sign in and open the volume you need.
- [Find a cell](../how-to/find-a-cell.md): go to a cell by its number.
- [Share a location](../how-to/share-a-location.md): send a collaborator to a spot.
- [View molecular channels](../how-to/view-molecular-channels.md): see the CMP light-microscopy channels over the
  electron micrographs.
- [Make figures from a volume](../how-to/capture-images-and-frames.md): images for a paper, with their scale and
  citation.

## Get the data out

- [Get a cell's skeleton](../how-to/get-a-cell-skeleton.md): an SWC file in nm for {term}`NEURON` or navis.
- [Query annotations with OData](../how-to/query-annotations-with-odata.md): ready-made queries for cells, synapses,
  partners and positions, from a browser, Python, R or MATLAB.
- [Annotation records](../reference/annotation-records.md): the fields of each record in an export or OData query.
- [Structure types and links](../reference/structure-types-and-links.md): which structure types exist and how they
  connect.
- [Corrected positions in exports](../explanation/corrected-positions-in-exports.md): registered or corrected
  positions, and which to use.
- [Morphology export fields](../reference/morphology-export-fields.md): every field of a cell's 3D skeleton ({term}`TLP`,
  JSON), its units, and how to load it in Python or Tulip.
- [Network export fields](../reference/network-export-fields.md): every field of the cell-and-connection export,
  its units, and a parser.
- [Render a cell in 3D](../how-to/render-a-cell-in-3d.md): a true-scale figure or an interactive view of a traced
  cell.
- [Export a class's skeletons to navis or NEURON](../how-to/export-a-class-of-skeletons-to-navis-or-neuron.md):
  SWC in µm for every cell of a class, with root checks.
- [Label axon and dendrite in an exported skeleton](../how-to/label-axon-and-dendrite-in-a-skeleton.md): SWC types
  inferred from each process's synapses; an inference, not an annotation.
- [Update volume positions](../how-to/update-volume-positions.md): refresh stored positions before you export, after
  registration work (needs Review rights).
- [Choose cells for a compartmental model](../how-to/choose-cells-for-a-compartmental-model.md): soma, one tree,
  sizes and synapses checked; ranked cells written as labelled SWC in µm.
- [Open a cell's skeleton in a neuron simulator](../how-to/open-a-cells-skeleton-in-a-neuron-simulator.md): one cell
  as a simulator-ready SWC in µm, checked with {term}`NeuroM`, with a passive NEURON test.
- [Place a cell's annotated synapses as inputs in a NEURON model](../how-to/place-a-cells-synapses-as-inputs-in-a-neuron-model.md):
  each postsynapse and gap junction on its model section and position, with the partner's class; synapses and
  coupling stubs with placeholder biophysics.
- [Couple two AII cells through their annotated gap junctions in NEURON](../how-to/couple-two-aii-cells-through-their-annotated-gap-junctions-in-neuron.md):
  each linked AII–AII junction placed on both cell models and coupled with LinearMechanism; soma-to-soma coupling
  coefficient against placeholder junction conductance.
- [Export molecular (CMP) channel intensities per cell](../how-to/export-cmp-channel-intensities-per-cell.md):
  GABA, glycine, AGB and taurine inside each soma, as type evidence.

## Connectivity

- [Find the partner classes of a cell class](../how-to/find-the-partner-classes-of-a-cell-class.md): which classes a
  class connects to.
- [Build a class-by-class connectivity matrix](../tutorials/build-a-connectivity-matrix.md): RC1's wiring, with how
  much of it is linked.
- [Check generic labels in a connectivity matrix](../how-to/check-generic-labels-in-a-connectivity-matrix.md):
  the matrix with broad labels (AC, yAC, GAC, BC, CB, GC) as rows and as no label; which shares move.
- [Put a confidence interval on one connectivity-matrix square](../how-to/put-a-confidence-interval-on-one-connectivity-matrix-square.md):
  resample cells, not synapses; mean against {term}`pooled share`.
- [Find reciprocal and serial motifs](../how-to/find-reciprocal-and-serial-motifs.md): loops such as rod bipolar →
  AI amacrine → rod bipolar, and how far apart their synapses are.
- [Find reciprocal synapses at a ribbon](../how-to/find-reciprocal-synapses-at-a-ribbon.md): partners that synapse back
  onto the same bipolar terminal within 1 µm of the ribbon, against chance on the same cell; per cell and class, and
  what stale positions do to a distance rule.
- [Map a gap-junction coupling network](../how-to/map-a-gap-junction-coupling-network.md): AII amacrine cells and
  their coupled ON cone bipolar cells, with how much is linked.
- [Find where two classes contact each other in the IPL](../how-to/find-where-two-classes-contact-each-other-in-the-ipl.md):
  depth of the linked synapses and gap junctions between two classes, by direction.
- [Find where along the IPL depth AII–cone bipolar gap junctions sit](../how-to/find-where-along-the-ipl-depth-aii-cone-bipolar-gap-junctions-sit.md):
  depth of each AII cell's gap junctions with each ON cone bipolar class and with other AII cells, compared within each AII cell.
- [Measure convergence and divergence of a pathway](../how-to/measure-convergence-and-divergence-of-a-pathway.md):
  how many cells of one class feed one cell of another, and the reverse, with linking-bias controls.
- [Count rod bipolar to AII convergence and divergence, per AII cell, matched on extent](../how-to/count-rod-bipolar-to-aii-convergence-and-divergence-per-aii-cell-matched-on-extent.md):
  per-cell counts in bands of locations and ribbons drawn, and what incomplete tracing on either side does to both.
- [Check rod bipolar terminal completeness before a rod pathway analysis](../how-to/check-rod-bipolar-terminal-completeness-before-a-rod-pathway-analysis.md):
  ribbons drawn and linked per terminal, which cells to leave out, and how the choice moves divergence onto AII cells.
- [Put a confidence interval on a per-band median](../how-to/put-a-confidence-interval-on-a-per-band-median.md):
  bootstrap over cells and an order-statistic interval for medians such as the convergence bands; when a band is too small.
- [Measure linking completeness per class before a partner analysis](../how-to/measure-linking-completeness-per-class-before-a-partner-analysis.md):
  the share of each cell's synapse halves linked to a partner; use it as an inclusion rule or a bias control.
- [Check for edge effects](../how-to/check-for-edge-effects-by-distance-from-the-volume-edge.md): partner counts by
  distance from the volume's lateral edge, and whether tracing or the edge explains a drop.

## Shape and position

- [Place cells by depth in the retina](../how-to/place-cells-by-depth-in-the-retina.md): stratification for a whole
  class.
- [Measure a cell's stratification profile](../how-to/measure-a-cells-stratification-profile.md): cable by IPL
  depth per cell, class profiles, and the depths two classes share.
- [Measure synapse size and position across a class](../how-to/measure-synapse-size-and-position.md): contact areas
  and depth per contact type.
- [Measure how consistently annotators size synapses](../how-to/measure-how-consistently-annotators-size-synapses.md):
  contact line length by anonymous annotator, handovers, and what the annotator mix does to a class.
- [Compare presynaptic and postsynaptic line lengths](../how-to/compare-presynaptic-and-postsynaptic-line-lengths-on-the-same-synapse.md):
  the two halves of each synapse, one annotator against two, and the copied lines.
- [Check that both halves of a gap junction agree](../how-to/check-that-both-halves-of-a-gap-junction-agree.md):
  unpartnered halves, one-way or wrong-type links, same-cell pairs, unequal sections, and how well the two lines agree.
- [Check that a cell's synapses and gap junctions lie on its traced cable](../how-to/check-that-a-cells-synapses-and-gap-junctions-lie-on-its-cable.md):
  3D distance from each contact to its parent cell; contacts off the cell or on unlinked pieces, before any analysis.
- [Compare a class's synapse depths with its arbor](../how-to/compare-synapse-depths-with-the-arbor.md): where a
  class makes and receives synapses beside where its cable runs.
- [Compare where AII cells get bipolar input with where they couple](../how-to/compare-where-aii-cells-get-bipolar-input-with-where-they-couple.md):
  depth of rod and cone bipolar ribbon input against gap-junction depth, within each AII cell.
- [Measure synapse density along a cell](../how-to/measure-synapse-density-along-a-cell.md): contacts per µm,
  with controls for incomplete tracing.
- [Measure distance along the cable](../how-to/measure-distance-along-the-cable.md): path distance from the soma and
  branch order of each synapse.
- [Measure morphometrics across a class](../how-to/measure-morphometrics-across-a-class.md): cable, branch points,
  Sholl and field size per cell, with root and spur checks.
- [Measure process calibre by IPL depth](../how-to/measure-process-calibre-by-ipl-depth-across-a-class.md): circle
  diameter per cell in each fifth of the IPL; why outlines are kept apart from circles, and the thin circles to check.
- [Find where synapses sit along a process](../how-to/find-where-synapses-sit-along-a-process-thick-or-thin-stretches.md):
  calibre at each synapse and gap junction ranked against the same cell's cable at the same IPL depth; circles only,
  forks checked.
- [Measure branch angles and taper](../how-to/measure-branch-angles-and-taper-across-a-class.md): 3D angle at each
  fork and calibre from parent to daughters (Rall's 3/2 rule as one use); forks near the soma or the volume's edge
  left out, and what 70 nm sections and hand-drawn circles can resolve.
- [Measure dendritic field coverage and tiling](../how-to/measure-dendritic-field-coverage-and-tiling.md): overlap and
  {term}`coverage factor` for one class.
- [Measure a class's mosaic](../how-to/measure-a-class-mosaic-regularity-and-density.md): soma density, regularity
  index and density recovery profile, corrected for the volume edge.
- [Check truncation at the top and bottom of the volume](../how-to/check-how-truncation-at-the-top-and-bottom-of-the-volume-biases-per-cell-measures.md):
  which cells the first and last sections cut, and what that does to per-cell measures.
- [Measure soma size per class](../how-to/measure-soma-size-per-class.md): en-face soma diameter, area and height,
  leaving out somata the volume cuts.
- [Measure soma volume and how much circles inflate it](../how-to/measure-soma-volume-and-how-much-circles-inflate-it.md):
  Cavalieri volume from the drawn sections, against the sphere shortcut and circle-versus-outline error.
- [Measure how consistently annotators draw soma circles](../how-to/measure-how-consistently-annotators-draw-soma-circles.md):
  each annotator's circles against the others', handovers, and circles against outlines on one cell.

## Compare and classify

- [Compare the cells of one class](../tutorials/compare-cells-of-one-class.md): synapse counts, and how far each
  cell was traced.
- [Compare two cell classes statistically](../how-to/compare-two-cell-classes-statistically.md): {term}`permutation tests <permutation test>`
  and effect sizes with cells as samples.
- [Put annotator variance into class comparisons](../how-to/put-annotator-variance-into-class-comparisons.md): a mixed
  model with cell and annotator as random effects, and what it does to the confidence interval.
- [Estimate how many cells you need to compare two classes](../how-to/estimate-how-many-cells-you-need-to-compare-two-classes.md):
  power by simulation from RC1's cell and annotator variance, and what mixing annotators buys.
- [Estimate how many cells you need to detect a correlation](../how-to/estimate-how-many-cells-you-need-to-detect-a-correlation.md):
  power by simulation from RC1's AII cells at equal tracing extent, against the textbook formula, and what it assumes.
- [Test many class pairs at once](../how-to/test-many-class-pairs-at-once.md): every square of the synapse matrix
  tested with cells as samples, and the false discovery rate kept at 5 % (Benjamini-Hochberg).
- [Test the gap-junction coupling matrix](../how-to/test-the-gap-junction-coupling-matrix.md): every class pair's
  coupling read from both classes, cells as samples, false discovery rate controlled.
- [Compute gap-junction coupling density per µm of cable](../how-to/compute-gap-junction-coupling-density-per-um-of-cable-matched-on-extent.md):
  gap junctions and AII coupling per µm for CBb5 and CBb6, self gap junctions left out, matched on tracing extent.
- [Plot AII coupling density against tracing extent, per cell](../how-to/plot-aii-coupling-density-against-tracing-extent-per-cell.md):
  one point per AII cell with a fitted trend and its 95 % band; compare cells by their distance from the trend, not by raw density.
- [Test whether AII cells trade one coupling partner for another](../how-to/test-whether-aii-cells-trade-one-coupling-partner-for-another.md):
  partial correlation of two partner classes' gap junctions at equal tracing extent, and what a null result can't show.
- [Check the gap-junction coupling matrix with doubtful cells counted](../how-to/check-the-gap-junction-coupling-matrix-with-doubtful-cells-counted.md):
  both runs from one snapshot; robust at the default 5-link rule, not when the rule is lowered.
- [Find cells whose partners differ from their class](../how-to/find-cells-whose-partners-differ-from-their-class.md):
  one cell's partner classes against its class's spread; outliers as tracing or classification checks.
- [Match an unlabelled cell to a class](../how-to/match-an-unlabelled-cell-to-a-class.md): stratification, field and
  partners against candidate classes; the result is a hypothesis.
- [Clustering cells into types, and why it can be circular](../explanation/clustering-cells-into-types-and-circularity.md):
  keep the evidence that defines a type apart from the evidence that tests it.
- [Cluster cells by stratification and test the clusters with their partners](../tutorials/cluster-cells-by-stratification-and-test-with-partners.md):
  candidate types from one kind of evidence, tested on held-out cells with another.
- [Check whether splitting a cell class is supported](../how-to/check-whether-splitting-a-cell-class-is-supported.md):
  held-out partner profiles and relabelling, e.g. CBb3 against CBb3n; evidence for a classification, not the decision.
- [Compare two cell classes' partner distributions](../how-to/compare-two-cell-classes-partner-distributions.md):
  one permutation test on each cell's whole partner profile, split into outputs, inputs and gap junctions.
- [Compare ribbon counts per terminal between two classes](../how-to/compare-ribbon-counts-per-terminal-between-two-classes.md):
  ribbon release sites per axon terminal and per varicosity, cells as samples, beside a trusted pair.
- [Count ribbon synapse partners (dyads and triads) per class](../how-to/count-ribbon-synapse-partners-dyads-and-triads-per-class.md):
  partner cells per ribbon, cells as samples, and how linking completeness drives the count.
- [Check whether unlabelled partners are fragments](../how-to/check-whether-unlabelled-partners-are-fragments.md):
  partner size (shapes, sections, cable) of unlabelled against labelled partners, and what fragments do to partner
  counts, convergence and composition.
- [List the generic-labelled partners to check in Viking for cells near a cut](../how-to/list-the-generic-labelled-partners-to-check-in-viking-for-cells-near-a-cut.md):
  the broad-labelled partners whose class decides whether a cell passes an inclusion cut, with a location to open with F12.
- [Compare ON and OFF bipolar classes on the reciprocal share](../how-to/compare-on-and-off-bipolar-classes-on-the-reciprocal-share.md):
  cells as samples, the 1 µm rule, and why RC1 has too few linked OFF cells for a firm answer.
- [Plot reciprocal share against linking for every bipolar cell](../how-to/plot-reciprocal-share-against-linking-for-every-bipolar-cell.md):
  one point per cone bipolar cell, ON against OFF, to see whether linking sets a cell's share.
- [Use self gap junctions per class as a tracing-quality check](../how-to/use-self-gap-junctions-per-class-as-a-tracing-quality-check.md):
  the self gap junction rate per class against what the papers expect; classes that should have none point to cells to audit.
- [Compare a share between two classes when most cells have none](../how-to/compare-a-share-between-two-classes-when-most-cells-have-none.md):
  a permutation test on "has any" plus the share among cells with any, e.g. self gap junctions in CBb4w against CBb5.
- [Match cells on tracing extent before comparing rates between classes](../how-to/match-cells-on-tracing-extent-before-comparing-rates-between-classes.md):
  compare classes within bands of halves, locations or cable; matching can hide or reveal a difference.
- [Compare two classes' band medians with a permutation test within extent bands](../how-to/compare-two-classes-band-medians-with-a-permutation-test-within-extent-bands.md):
  median counts compared within bands of tracing extent, labels shuffled only within bands; what to do when one class fills a band.
- [Check how a rod pathway result moves with the fragment cut](../how-to/check-how-a-rod-pathway-result-moves-with-the-fragment-cut.md):
  sweep the minimum-sections rule for a whole cell; report a cut chosen from the spans and the range over which the result is flat.
- [Report a result under every combination of inclusion rules](../how-to/report-a-result-under-every-combination-of-inclusion-rules.md):
  fragment, ribbon and linking cuts in one robustness table for rod bipolar to AII divergence; which rule moves it, and what to put in a paper.
- [Build a robustness table for convergence onto AII cells](../how-to/build-a-robustness-table-for-convergence-onto-aii-cells.md):
  every combination of the fragment, linking and partner ribbon cuts per AII cell; why the divergence defaults leave 3 cells, and why partners are better counted by span.
- [Compare a case series with published values cell by cell](../how-to/compare-a-case-series-with-published-values-cell-by-cell.md):
  each cell's fewest-to-most range beside cited published values; agreement judged cell by cell, without a test.
- [Use the rod bipolar share of AII inputs as the linking rule](../how-to/use-the-rod-bipolar-share-of-aii-inputs-as-the-linking-rule-for-convergence.md):
  only possible rod bipolar inputs count toward the linking cut; compared with the all-input share at each cut.
- [Measure divergence with the AII-only share of rod bipolar outputs as the linking rule](../how-to/measure-divergence-with-the-aii-only-share-of-rod-bipolar-outputs-as-the-linking-rule.md):
  ribbons linked to an AII cell out of those that could be, beside the all-output rule; with the ribbon cut, the median stays 3 under every rule.
- [Compare a median count between two classes with tracing extent as a covariate](../how-to/compare-a-median-count-between-two-classes-with-tracing-extent-as-a-covariate.md):
  quantile regression instead of extent bands, AII against AI cells; when it is better or worse, and the test of equal slopes.
- [Compute a synapse density per µm of cable, matched on tracing extent](../how-to/compute-a-synapse-density-per-um-of-cable-matched-on-tracing-extent.md):
  synapses per µm of a class's cable with cells as samples, compared within bands of cable or locations.
- [Check how a result moves when doubtful cells are counted](../how-to/check-how-a-result-moves-when-doubtful-cells-are-counted.md):
  rerun with doubt-marked cells in their stated class; when a result is robust and how to report both.
- [Report a pooled share or a median of cells](../how-to/choose-a-pooled-share-or-a-median-of-cells.md):
  which to report for which question, and a check of how far unequal tracing per cell moves the pooled share.
- [Screen a class for same-cell chemical synapses](../how-to/screen-a-class-for-same-cell-chemical-synapses.md): per-class
  rate of synapses linked to the same cell, and the cells and fragments to audit before a partner analysis.
- [Summarise a share when most cells have none](../how-to/summarise-a-share-when-most-cells-have-none.md): share of
  cells with any, median among those, or a bootstrap mean, instead of a median of 0.
- [Check how generic labels (AC, GAC, BC) move a pathway share](../how-to/check-how-generic-labels-move-a-pathway-share.md):
  the shares with broad-labelled partners counted as other classes and as unlabelled; only the broad labels that could hide the class (an AII cell behind AC or GAC, not the GABAergic yAC).
- [Which partner classes share a ribbon (dyad composition)](../how-to/which-partner-classes-share-a-ribbon-dyad-composition-per-bipolar-class.md):
  amacrine + ganglion against amacrine + amacrine per cell and class, and how unlabelled partners limit it.
- [Test whether a class tiles the retina](../how-to/test-whether-a-class-tiles-the-retina.md): nearest-neighbour and
  Voronoi regularity against random placement, and whether two labels form two mosaics or one.
- [Test whether two cell classes are placed independently](../how-to/test-whether-two-cell-classes-are-placed-independently.md):
  cross nearest-neighbour distance and cross density profile against random shifts; halves of one mosaic as the control.
- [Compare two labels' stratification profiles](../how-to/compare-two-labels-stratification-profiles.md):
  a permutation test on depth profiles with cells as samples; evidence for a split, not the decision.
- [Test whether two classes' dendritic fields overlap more than chance](../how-to/test-whether-two-classes-dendritic-fields-overlap-more-than-chance.md):
  coverage across classes against random shifts; halves of one type avoid each other, two types don't.
- [Bring the evidence for a class split together](../how-to/bring-the-evidence-for-a-class-split-together.md):
  partners, tiling, independence, field overlap, stratification and CMP in one table per split, beside a trusted pair.
- [Type an unlabelled cell from CMP, stratification and partners together](../tutorials/type-an-unlabelled-cell-from-cmp-stratification-and-partners.md):
  three kinds of evidence combined, tested by hiding labels.
- [Check that a class is complete](../how-to/check-that-a-class-is-complete-before-population-statistics.md): one
  checklist (spellings, somata, mosaic gaps, the section-305 stop, top, bottom and edge) before any number that pools a
  class.

## Publish

- [Make an analysis reproducible](../how-to/make-an-analysis-reproducible.md): save the rows, dates and versions;
  export to NetworkX or R; compare two dates.
- [Write the methods paragraph and supplementary table for a Viking-derived count](../how-to/write-the-methods-paragraph-and-supplementary-table-for-a-viking-derived-count.md):
  a template, a filled-in RC1 example, a per-cell table with why each cell was left out, script versions by git blob ID, and what reviewers ask for.
- [Deposit a snapshot with the methods table for a fully offline rebuild](../how-to/deposit-a-snapshot-with-the-methods-table-for-a-fully-offline-rebuild.md):
  rows, scripts, versions and results in one folder; a reader rebuilds every file offline and sees it is byte-identical.
- [Report a case series of a few well-linked cells](../how-to/report-a-case-series-of-a-few-well-linked-cells.md):
  each cell's value with its fewest-to-most range, when n is too small for any test, and how to show it.
- [Re-run an analysis after the volume positions are refreshed](../how-to/re-run-an-analysis-after-the-volume-positions-are-refreshed.md):
  snapshot before and after; which numbers a refresh moves and which it can't.
- [Preview what a volume-position refresh will change](../how-to/preview-what-a-volume-position-refresh-will-change-before-it-runs.md):
  run an analysis on stored and on freshly mapped positions before the refresh, and see which numbers it will move.
- [Cite the data and tools](../reference/cite-the-data-and-tools.md): papers to cite and what to record so your
  numbers can be reproduced.
