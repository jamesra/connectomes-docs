---
page-kind: landing
---

# Start here: scientist

Start here if you want traced cells, their shapes or their connections from the volumes, to answer a question about
neural circuits. Viewing cells in Viking needs no programming and no account for RC1; the analysis pages give short
Python scripts to copy and run. An unfamiliar word ({term}`IPL`, {term}`CMP`, {term}`SWC`, {term}`tracing extent`) is
in the [Glossary](../reference/glossary.md).

## Read these first

In this order; the rest of the page is a catalogue to come back to.

1. [From tissue to circuit](../explanation/tissue-to-circuit.md): how tissue becomes a traced circuit.
2. [Your first Viking session: cell 180 in RC1](../tutorials/first-viking-session.md): open RC1 without an account and
   follow one cell to its synapses.
3. [Analyse cell 180's connections in Python](../tutorials/analyze-a-cell-network.md): from one cell to its partners
   and a network you can analyse.
4. [Statistics across cells and tracing bias](../explanation/statistics-across-cells-and-tracing-bias.md): one value
   per cell, choosing cells, and how unfinished tracing biases counts.
5. [Check that a class is complete before population statistics](../how-to/check-that-a-class-is-complete-before-population-statistics.md):
   one checklist before any number that pools a class.

## Understand the data

### How the volume was made

- [Example volumes](../reference/example-volumes.md): the volumes the documentation uses. RC1's stored
  {term}`volume space` positions are currently stale ({ref}`RC1 volume positions <rc1-volume-positions-stale>`).
- [What the Nornir TEM pipeline does to the images](../explanation/nornir-tem-pipeline.md): each step from raw {term}`tiles <tile>` to
  an aligned {term}`volume`.
- [Alignment theory](../explanation/alignment-theory.md): how a leftover alignment error looks when you trace.
- [Recognise structures in the tissue](../explanation/recognise-structures.md): what synapses, {term}`gap junctions <gap junction>` and
  common {term}`structure types <structure type>` look like.

### How cells were traced and how far to trust them

- [Viking: how annotators trace circuits](../explanation/viking.md): the ideas behind the tool.
- [How automatic segmentation works](../explanation/automatic-segmentation.md): what the proposals are and how far to
  trust them. A {term}`proposal` is the outline the model suggests.
- [How annotations are stored](../explanation/annotation-data-model.md): {term}`structures <structure>`, {term}`locations <location>` and {term}`links <structure link>`, and what
  they mean in the tissue.
- [Structure types and links](../reference/structure-types-and-links.md): which structure types exist and how they
  connect.
- [Which labels to trust](../explanation/which-labels-to-trust.md): label history, review {term}`tags <tag>` and tracing extent.

## Find and view cells

- [Install Viking](../how-to/install-viking.md): download and install the Viking client.
- [Connect to a volume and log in](../how-to/connect-to-a-volume.md): sign in and open the volume you need.
- [Find a cell by its number](../how-to/find-a-cell.md): go straight to a cell.
- [List the structures of a type, or a cell's children](../how-to/list-structures-by-type.md): every cell of a class,
  or every synapse of one cell, as a sortable table.
- [Share a location in a volume](../how-to/share-a-location.md): send a collaborator to a spot.
- [View the molecular channels of RC1](../how-to/view-molecular-channels.md): the CMP light-microscopy channels over
  the electron micrographs.

## Get a cell's geometry and annotations

- [Export a cell's synapses and gap junctions](../how-to/export-annotations.md): one cell's contacts as CSV.
- [Query annotations with OData](../how-to/query-annotations-with-odata.md): cells, synapses, partners and positions
  from a browser, Python, R or MATLAB, using {term}`OData` web queries.
- [Annotation records](../reference/annotation-records.md): the fields of each record in an export or OData query.
- [Get a cell's skeleton in Python](../how-to/get-a-cell-skeleton.md): one cell's {term}`skeleton` as an SWC file in nm, one row per
  drawn location.
- [Morphology export fields](../reference/morphology-export-fields.md): every field of a cell's 3D skeleton
  ({term}`TLP`, JSON) and its units.
- [Network export fields](../reference/network-export-fields.md): every field of the cell-and-connection export, its
  units, and a parser.
- [Corrected positions in exports, 3D and skeletons](../explanation/corrected-positions-in-exports.md): {term}`registered <registration>`
  or corrected positions, and which to use.
- [Check a cell's volume positions are current before an analysis](../how-to/check-a-cells-volume-positions-are-current-before-an-analysis.md):
  stored positions against freshly mapped ones.
- [Update volume positions](../how-to/update-volume-positions.md): refresh stored positions after registration work
  (needs Review rights).
- [Render a cell in 3D](../how-to/render-a-cell-in-3d.md): a true-scale figure or an interactive view.
- [Export molecular (CMP) channel intensities per cell](../how-to/export-cmp-channel-intensities-per-cell.md): GABA,
  glycine, AGB and taurine (small molecules) inside each {term}`soma`, as type evidence.

## Check the tracing before you measure

[Check that a class is complete before population statistics](../how-to/check-that-a-class-is-complete-before-population-statistics.md)
says which of these to run; each tests one cause of a wrong count.

### Where the volume or the images cut a cell

- [Estimate how much of a cell lies outside the volume before measuring it](../how-to/estimate-how-much-of-a-cell-lies-outside-the-volume-before-measuring-it.md):
  where the volume cuts a cell, and how much is missing.
- [Check how truncation at the top and bottom of the volume biases per-cell measures](../how-to/check-how-truncation-at-the-top-and-bottom-of-the-volume-biases-per-cell-measures.md):
  cells the first and last sections cut.
- [Check for edge effects: partner counts by distance from the volume's lateral edge](../how-to/check-for-edge-effects-by-distance-from-the-volume-edge.md):
  whether tracing or the edge explains a drop.
- [Rank cells whose tracing stops short of their synapses](../how-to/rank-cells-whose-tracing-stops-short-of-their-synapses.md):
  contacts on sections beyond a cell's own first or last section.
- [Find cells whose tracing stops at a hole of missing tiles](../how-to/find-cells-whose-tracing-stops-at-a-hole-of-missing-tiles.md):
  open ends at a gap in a section's {term}`mosaic`.
- [Find synapses that sit over a hole of missing tiles](../how-to/find-synapses-that-sit-over-a-hole-of-missing-tiles.md):
  contacts drawn where the section has no image.

### Annotation errors in synapses and gap junctions

- [Check that a cell's synapses and gap junctions lie on its traced cable](../how-to/check-that-a-cells-synapses-and-gap-junctions-lie-on-its-cable.md):
  contacts off the cell or on unlinked pieces.
- [Check that both halves of a gap junction agree](../how-to/check-that-both-halves-of-a-gap-junction-agree.md):
  unpartnered, one-way, wrong-type and same-cell links.
- [Screen a class for same-cell chemical synapses](../how-to/screen-a-class-for-same-cell-chemical-synapses.md): cells
  and {term}`fragments <fragment>` to audit before a partner analysis.
- [Audit same-cell chemical synapses: autapse or merged cells](../how-to/audit-same-cell-chemical-synapses-autapse-or-merged-cells.md):
  decide for each whether the tissue shows an {term}`autapse` or the annotation is wrong.
- [Use self gap junctions per class as a tracing-quality check](../how-to/use-self-gap-junctions-per-class-as-a-tracing-quality-check.md):
  classes that should have none point to cells to audit.
- [Audit a cell's self gap junctions: keyhole or annotation error](../how-to/audit-a-cells-self-gap-junctions-keyhole-or-annotation-error.md):
  decide for each whether the tissue shows a {term}`keyhole` or the annotation is wrong.

### Annotators and history

- [Measure how consistently annotators size synapses](../how-to/measure-how-consistently-annotators-size-synapses.md):
  contact line length by anonymous annotator.
- [Compare presynaptic and postsynaptic line lengths on the same synapse](../how-to/compare-presynaptic-and-postsynaptic-line-lengths-on-the-same-synapse.md):
  the two halves of each synapse, one annotator against two.
- [Measure how consistently annotators draw soma circles](../how-to/measure-how-consistently-annotators-draw-soma-circles.md):
  each annotator's circles against the others' and against outlines.
- [Read a cell's history: who changed what and when](../how-to/read-a-cells-history-who-changed-what-and-when.md):
  whose tracing a cell is and when it last changed, before you measure it.

## Measure cells and classes

### Shape and size

- [Measure morphometrics across a class](../how-to/measure-morphometrics-across-a-class.md): {term}`cable length`, {term}`branch points <branch point>`,
  {term}`Sholl analysis` and field size per cell.
- [Measure process calibre by IPL depth across a class](../how-to/measure-process-calibre-by-ipl-depth-across-a-class.md):
  circle diameter per cell in each fifth of the IPL.
- [Measure branch angles and taper across a class](../how-to/measure-branch-angles-and-taper-across-a-class.md):
  3D fork angles and calibre from parent to daughters, within what 70 nm sections resolve.
- [Measure soma size per class](../how-to/measure-soma-size-per-class.md): {term}`en face` diameter, area and height of
  somata the volume does not cut.
- [Measure soma volume from outlined cells (Cavalieri) and how much circles inflate it](../how-to/measure-soma-volume-and-how-much-circles-inflate-it.md):
  Cavalieri volume (outline areas summed over sections) against the sphere shortcut.

### Depth, fields and mosaics

- [Place cells by depth in the retina](../how-to/place-cells-by-depth-in-the-retina.md): {term}`stratification` for a whole
  class.
- [Measure a cell's stratification profile](../how-to/measure-a-cells-stratification-profile.md): cable by IPL depth
  per cell and per class.
- [Measure dendritic field coverage and tiling](../how-to/measure-dendritic-field-coverage-and-tiling.md): overlap and
  {term}`coverage factor` for one class.
- [Measure a class's mosaic: soma density and regularity](../how-to/measure-a-class-mosaic-regularity-and-density.md):
  regularity index (how evenly cell bodies are spaced) and density recovery profile, corrected for the volume edge.
- [Test whether a class tiles the retina](../how-to/test-whether-a-class-tiles-the-retina.md): nearest-neighbour and
  Voronoi (cell-territory) regularity against random placement.
- [Test whether two cell classes are placed independently](../how-to/test-whether-two-cell-classes-are-placed-independently.md):
  cross nearest-neighbour distance and density profile against random shifts.
- [Test whether two classes' dendritic fields overlap more than chance](../how-to/test-whether-two-classes-dendritic-fields-overlap-more-than-chance.md):
  coverage across classes against random shifts.

### Synapses along the cell

- [Measure synapse size and position across a class](../how-to/measure-synapse-size-and-position.md): contact areas
  and depth per contact type.
- [Compare a class's synapse depths with its arbor](../how-to/compare-synapse-depths-with-the-arbor.md): where a class
  makes and receives synapses beside where its cable runs.
- [Measure synapse density along a cell](../how-to/measure-synapse-density-along-a-cell.md): contacts per µm of one
  cell's cable.
- [Compute a synapse density per µm of cable, matched on tracing extent](../how-to/compute-a-synapse-density-per-um-of-cable-matched-on-tracing-extent.md):
  a class's density with cells as samples, within bands of extent.
- [Measure distance along the cable](../how-to/measure-distance-along-the-cable.md): path distance from the soma and
  branch order of each synapse.
- [Find where synapses sit along a process: thick or thin stretches](../how-to/find-where-synapses-sit-along-a-process-thick-or-thin-stretches.md):
  calibre at each contact against the same cell's cable at the same depth.

### Compare classes with cells as samples

- [Compare the cells of one class](../tutorials/compare-cells-of-one-class.md): synapse counts, and how far each cell
  was traced.
- [Compare two cell classes statistically](../how-to/compare-two-cell-classes-statistically.md):
  {term}`permutation tests <permutation test>` and effect sizes.
- [Match cells on tracing extent before comparing rates between classes](../how-to/match-cells-on-tracing-extent-before-comparing-rates-between-classes.md):
  compare within bands of halves, locations or cable.
- [Compare two classes' band medians with a permutation test within extent bands](../how-to/compare-two-classes-band-medians-with-a-permutation-test-within-extent-bands.md):
  labels shuffled only within bands.
- [Compare a median count between two classes with tracing extent as a covariate](../how-to/compare-a-median-count-between-two-classes-with-tracing-extent-as-a-covariate.md):
  quantile regression instead of extent bands.
- [Put a confidence interval on a per-band median](../how-to/put-a-confidence-interval-on-a-per-band-median.md):
  {term}`bootstrap interval` over cells and an order-statistic interval.
- [Put annotator variance into class comparisons](../how-to/put-annotator-variance-into-class-comparisons.md): a mixed
  model with cell and annotator as random effects.
- [Estimate how many cells you need to compare two classes](../how-to/estimate-how-many-cells-you-need-to-compare-two-classes.md):
  {term}`statistical power` by simulation from cell and annotator variance.
- [Estimate how many cells you need to detect a correlation](../how-to/estimate-how-many-cells-you-need-to-detect-a-correlation.md):
  power by simulation at equal tracing extent.

### Report shares and medians

- [Report a pooled share or a median of cells](../how-to/choose-a-pooled-share-or-a-median-of-cells.md): which to
  report for which question: a {term}`pooled share` (all synapses counted together) or a median over cells.
- [Summarise a share when most cells have none](../how-to/summarise-a-share-when-most-cells-have-none.md): share of
  cells with any, median among those, or a bootstrap mean.
- [Compare a share between two classes when most cells have none](../how-to/compare-a-share-between-two-classes-when-most-cells-have-none.md):
  a test on "has any" plus the share among cells with any.
- [Check how a result moves when doubtful cells are counted](../how-to/check-how-a-result-moves-when-doubtful-cells-are-counted.md):
  rerun with doubt-marked cells in their stated class.

### Classify cells

- [Clustering cells into types, and why it can be circular](../explanation/clustering-cells-into-types-and-circularity.md):
  keep the evidence that defines a type apart from the evidence that tests it.
- [Match an unlabelled cell to a class](../how-to/match-an-unlabelled-cell-to-a-class.md): stratification, field and
  partners against candidate classes.
- [Type an unlabelled cell from CMP, stratification and partners together](../tutorials/type-an-unlabelled-cell-from-cmp-stratification-and-partners.md):
  three kinds of evidence, tested by hiding labels.
- [Cluster cells by stratification and test the clusters with their partners](../tutorials/cluster-cells-by-stratification-and-test-with-partners.md):
  candidate types tested on held-out cells.
- [Find cells whose partners differ from their class](../how-to/find-cells-whose-partners-differ-from-their-class.md):
  outliers as tracing or classification checks.
- [Compare two labels' stratification profiles](../how-to/compare-two-labels-stratification-profiles.md): a
  permutation test on depth profiles; evidence for a split.
- [Check whether splitting a cell class is supported](../how-to/check-whether-splitting-a-cell-class-is-supported.md):
  held-out partner profiles and relabelling.
- [Bring the evidence for a class split together](../how-to/bring-the-evidence-for-a-class-split-together.md): one
  table per split, beside a trusted pair.

## Measure connectivity

### Partners and the connectivity matrix

- [Find the partner classes of a cell class](../how-to/find-the-partner-classes-of-a-cell-class.md): which classes a
  class connects to.
- [Measure linking completeness per class before a partner analysis](../how-to/measure-linking-completeness-per-class-before-a-partner-analysis.md):
  the share of each cell's synapse halves linked to a partner.
- [Check whether unlabelled partners are fragments](../how-to/check-whether-unlabelled-partners-are-fragments.md):
  what {term}`fragments <fragment>` do to partner counts and composition.
- [Build a class-by-class connectivity matrix for RC1](../tutorials/build-a-connectivity-matrix.md): RC1's wiring,
  with how much of it is linked.
- [Put a confidence interval on one connectivity-matrix square](../how-to/put-a-confidence-interval-on-one-connectivity-matrix-square.md):
  resample cells, not synapses; mean against {term}`pooled share`.
- [Test many class pairs at once](../how-to/test-many-class-pairs-at-once.md): every square tested, with the expected share of false positives (false discovery
  rate) kept at 5 %.
- [Compare two cell classes' partner distributions](../how-to/compare-two-cell-classes-partner-distributions.md): one
  permutation test on each cell's whole partner profile.
- [Check generic labels in a connectivity matrix](../how-to/check-generic-labels-in-a-connectivity-matrix.md): broad
  ({term}`generic <generic label>`) labels (AC, yAC, GAC, BC, CB, GC) as rows and as no label.
- [Check how generic labels (AC, GAC, BC) move a pathway share](../how-to/check-how-generic-labels-move-a-pathway-share.md):
  broad-labelled partners counted as other classes and as unlabelled.
- [List the generic-labelled partners to check in Viking for cells near a cut](../how-to/list-the-generic-labelled-partners-to-check-in-viking-for-cells-near-a-cut.md):
  the partners whose class decides whether a cell passes a cut.
- [Find where two classes contact each other in the IPL](../how-to/find-where-two-classes-contact-each-other-in-the-ipl.md):
  depth of their linked synapses and gap junctions, by direction.

### Ribbon synapses and motifs

- [Compare ribbon counts per terminal between two classes](../how-to/compare-ribbon-counts-per-terminal-between-two-classes.md):
  {term}`ribbons <synaptic ribbon>` per {term}`axon terminal` and per {term}`varicosity`.
- [Count ribbon synapse partners (dyads and triads) per class](../how-to/count-ribbon-synapse-partners-dyads-and-triads-per-class.md):
  partner cells per ribbon ({term}`dyad`: two partners), and how linking drives the count.
- [Which partner classes share a ribbon (dyad composition) per bipolar class](../how-to/which-partner-classes-share-a-ribbon-dyad-composition-per-bipolar-class.md):
  amacrine + ganglion against amacrine + amacrine.
- [Find reciprocal and serial motifs](../how-to/find-reciprocal-and-serial-motifs.md): loops such as {term}`rod bipolar cell` → AII
  amacrine → rod bipolar.
- [Find reciprocal synapses at a ribbon](../how-to/find-reciprocal-synapses-at-a-ribbon.md): synapses back onto the
  same terminal within 1 µm of the ribbon, against chance.
- [Compare ON and OFF bipolar classes on the reciprocal share](../how-to/compare-on-and-off-bipolar-classes-on-the-reciprocal-share.md):
  cells as samples, and why RC1 has too few linked OFF cells.
- [Plot reciprocal share against linking for every bipolar cell](../how-to/plot-reciprocal-share-against-linking-for-every-bipolar-cell.md):
  whether linking sets a cell's share.

### Gap-junction coupling

- [Map a gap-junction coupling network](../how-to/map-a-gap-junction-coupling-network.md): {term}`AII amacrine cells <AII amacrine cell>` and their
  coupled {term}`ON cone bipolar cells <ON cone bipolar cell>`.
- [Test the gap-junction coupling matrix](../how-to/test-the-gap-junction-coupling-matrix.md): each class pair read
  from both classes, false discovery rate controlled.
- [Check how a result moves when doubtful cells are counted: the coupling matrix](../how-to/check-how-a-result-moves-when-doubtful-cells-are-counted.md#doubtful-cells-coupling-matrix):
  robust at the default 5-link rule, not below it.
- [Compute gap-junction coupling density per µm of cable, matched on extent](../how-to/compute-gap-junction-coupling-density-per-um-of-cable-matched-on-extent.md):
  CBb5 and CBb6, self gap junctions left out.
- [Plot AII coupling density against tracing extent, per cell](../how-to/plot-aii-coupling-density-against-tracing-extent-per-cell.md):
  compare cells by their distance from the trend.
- [Test whether AII cells trade one coupling partner for another](../how-to/test-whether-aii-cells-trade-one-coupling-partner-for-another.md):
  partial correlation at equal tracing extent.
- [Find where along the IPL depth AII–cone bipolar gap junctions sit](../how-to/find-where-along-the-ipl-depth-aii-cone-bipolar-gap-junctions-sit.md):
  depth per ON cone bipolar class, within each AII cell.
- [Compare where AII cells get bipolar input with where they couple](../how-to/compare-where-aii-cells-get-bipolar-input-with-where-they-couple.md):
  ribbon input depth against gap-junction depth.

### Rod pathway convergence and divergence

- [Measure convergence and divergence of a pathway](../how-to/measure-convergence-and-divergence-of-a-pathway.md):
  {term}`convergence` (how many cells of one class feed one cell of another) and {term}`divergence` (the reverse).
- [Check rod bipolar terminal completeness before a rod pathway analysis](../how-to/check-rod-bipolar-terminal-completeness-before-a-rod-pathway-analysis.md):
  ribbons drawn and linked per terminal; which cells to leave out.
- [Count rod bipolar to AII convergence and divergence, per AII cell, matched on extent](../how-to/count-rod-bipolar-to-aii-convergence-and-divergence-per-aii-cell-matched-on-extent.md):
  per-cell counts in bands of tracing extent.
- [Use the rod bipolar share of AII inputs as the linking rule for convergence](../how-to/use-the-rod-bipolar-share-of-aii-inputs-as-the-linking-rule-for-convergence.md):
  only possible rod bipolar inputs count toward the cut.
- [Measure divergence with the AII-only share of rod bipolar outputs as the linking rule](../how-to/measure-divergence-with-the-aii-only-share-of-rod-bipolar-outputs-as-the-linking-rule.md):
  ribbons linked to an AII cell out of those that could be.
- [Check how a rod pathway result moves with the fragment cut](../how-to/check-how-a-rod-pathway-result-moves-with-the-fragment-cut.md):
  sweep the minimum-sections rule for a whole cell.
- [Report a result under every combination of inclusion rules](../how-to/report-a-result-under-every-combination-of-inclusion-rules.md):
  one robustness table for rod bipolar to AII divergence.
- [Build a robustness table for convergence onto AII cells](../how-to/build-a-robustness-table-for-convergence-onto-aii-cells.md):
  every combination of the fragment, linking and ribbon cuts per AII cell.

## Build models and export skeletons

- [Choose cells for a compartmental model](../how-to/choose-cells-for-a-compartmental-model.md): cells that suit a {term}`compartmental model`: soma, one tree,
  sizes and synapses checked; ranked cells as labelled SWC in µm.
- [Open a cell's skeleton in a neuron simulator](../how-to/open-a-cells-skeleton-in-a-neuron-simulator.md): one cell
  as a simulator-ready SWC in µm, checked with {term}`NeuroM`.
- [Export a class's skeletons to navis or NEURON](../how-to/export-a-class-of-skeletons-to-navis-or-neuron.md): SWC
  in µm for every cell of a class, for {term}`NEURON` or navis, with root checks.
- [Label axon and dendrite in an exported skeleton](../how-to/label-axon-and-dendrite-in-a-skeleton.md): SWC types
  inferred from each process's synapses; an inference, not an annotation.
- [Place a cell's annotated synapses as inputs in a NEURON model](../how-to/place-a-cells-synapses-as-inputs-in-a-neuron-model.md):
  each contact on its model section, with placeholder biophysics.
- [Couple two AII cells through their annotated gap junctions in NEURON](../how-to/couple-two-aii-cells-through-their-annotated-gap-junctions-in-neuron.md):
  soma-to-soma coupling coefficient against placeholder junction conductance.

## Reproduce and publish

- [Make figures from a volume](../how-to/capture-images-and-frames.md): images for a paper, with their scale and
  citation.
- [Make an analysis reproducible](../how-to/make-an-analysis-reproducible.md): save the rows, dates and versions;
  compare two dates.
- [Preview what a volume-position refresh will change before it runs](../how-to/preview-what-a-volume-position-refresh-will-change-before-it-runs.md):
  stored against freshly mapped positions.
- [Re-run an analysis after the volume positions are refreshed](../how-to/re-run-an-analysis-after-the-volume-positions-are-refreshed.md):
  which numbers a refresh moves and which it can't.
- [Report a case series of a few well-linked cells](../how-to/report-a-case-series-of-a-few-well-linked-cells.md):
  each cell's value with its fewest-to-most range, when n is too small for a test.
- [Compare a case series with published values cell by cell](../how-to/compare-a-case-series-with-published-values-cell-by-cell.md):
  agreement judged cell by cell, without a test.
- [Write the methods paragraph and supplementary table for a Viking-derived count](../how-to/write-the-methods-paragraph-and-supplementary-table-for-a-viking-derived-count.md):
  a template, an RC1 example, and what reviewers ask for.
- [Deposit a snapshot with the methods table for a fully offline rebuild](../how-to/deposit-a-snapshot-with-the-methods-table-for-a-fully-offline-rebuild.md):
  a reader rebuilds every file offline, byte-identical.
- [Cite the data and tools](../reference/cite-the-data-and-tools.md): papers to cite and what to record.
