# Refining mixed-evidence scientific figures

Read this guide when a user asks for richer or more varied paper figures, rejects a repetitive composite, combines main and supplementary figures, or requests a dense editable bilingual figure with real-data examples. Use it alongside the existing Figure Contract and the task’s evidence checks. A standalone request follows `SKILL.md`’s bounded figure scope; full-pipeline L7 still requires G3. Neither route authorizes an unrequested experiment, source-policy change or whole-manuscript rewrite.

## Contents

- [Diagnose and compose](#diagnose-and-compose)
- [Choose representations by data meaning](#choose-representations-by-data-meaning)
- [Prepare a source-bound asset library](#prepare-a-source-bound-asset-library)
- [Keep comparisons and mappings honest](#keep-comparisons-and-mappings-honest)
- [Separate provenance, trust and independence](#separate-provenance-trust-and-independence)
- [Build and inspect editable bilingual figures](#build-and-inspect-editable-bilingual-figures)
- [Close the figure and document revision](#close-the-figure-and-document-revision)
- [Transferable lessons from a core-logging composite](#transferable-lessons-from-a-core-logging-composite)

## Diagnose and compose

When the feedback is “more beautiful / richer / less monotonous,” first distinguish missing evidence, repeated representations, weak hierarchy, and poor final-size decoding. Adding thumbnails only repairs the first problem when the new thumbnails contribute actual missing evidence.

Use the existing composition comparison to test a change in hierarchy or representation. For a revision, compare the current version with the most promising alternatives at the same physical size; do not restart a completed scientific audit or require the author to reapprove routine layout choices already authorized.

For each major region, record a short planning row:

| Question | Frozen evidence | Primary visual form | Supporting form | Shared identifier | Reader takeaway |
|---|---|---|---|---|---|
| What was observed and where? | Physical overview and matched crop | Hero photograph or spatial map | Locator and detail | Sample/site/ROI | Recognize the observed object |
| What changed under processing? | Matched input/output and diagnostics | Shared-reference comparison | Paired scores or residuals | Same ROI and metric definition | Distinguish states and their limits |
| How is the sample constructed? | Actual interval/time/depth records | Scaled interval or alignment diagram | Corresponding image and measurements | Physical interval | Understand recovery, absence and windows |
| How is evaluation isolated? | Frozen membership and exclusions | Group strip or spatial partition | Boundary example and retained counts | Physical group | See the isolation unit and buffer |
| What do the references contain? | Reviewed records and typed labels | Schema plus suitable statistics | Readable source excerpt | Reference record | Understand provenance and label structure |

These are example jobs, not required panels. Allocate area to the strongest visual evidence and give every support element a different job. Prefer a hero plus locators, thin sensor strips, compact diagnostics and statistical plots over equal-sized repeated tiles. Use restrained semantic colors, stable alignments, separate caption bands and intentional whitespace.

When merging figures, retain a figure-ID map: original figure -> transferred content -> destination panel -> remaining supplementary or results role. Combining a Methods example with a future results figure does not establish that the unrun result now exists. Verify the requested figure ID in the source, contract, output filename and caption.

## Choose representations by data meaning

Use the subset justified by available evidence; visual diversity is not a chart quota.

| Evidence/task | Useful representation | Interpretation to protect |
|---|---|---|
| Physical object and local detail | Overview, visible locator and matched zoom | A cropped detail is not another independent sample |
| Corresponding sensor views | One shared reference plus aligned modality strips | Lock extent, orientation and display transforms within the comparison |
| Spatial registration diagnostics | Checkerboard, edge overlay, displacement vectors | Label fitting diagnostics separately from independent validation |
| Before/after values for the same units | Paired dots or connected points | Match sample, ROI, metric, aggregation and denominator |
| Continuous measured signal | Line plus correctly named variability band | SD, SE and confidence intervals are different quantities |
| Compact wavelength/time signal context | A one-dimensional signal ribbon | Same scalar data in a second encoding are not new spatial evidence |
| Mutually exclusive composition | Bars; optionally a donut for a simple part-to-whole message | Name what is counted and the complete denominator |
| Single-label category distribution | Ordered frequency bars, with an explicit tail group when needed | “Other” must conserve the full count and disclose its category count |
| Multilabel references | Support bars and co-occurrence matrix | Counts can exceed the number of records; do not make a mutually exclusive pie |
| Physical grouping and exclusions | Membership strips, boundary photos and before/after totals | A cell's unit and excluded status must be unambiguous |

For co-occurrence, define the diagonal and off-diagonal separately, deduplicate labels within a record when the statistic counts records, and give the full matrix as supplementary data if the main figure shows only selected components. A source-table thumbnail may orient the reader, but unreadable cells cannot carry the only evidence for a claim or earn density credit.

## Prepare a source-bound asset library

Reuse verified outputs or run existing code only over the bounded examples needed for the requested figure. Do not rerun model training, change evaluation splits, or launch a full experiment merely to obtain illustrative material. Record selection criteria and retain relevant poor, incomplete or failed cases; do not select examples by attractive post-processing scores alone.

Prepare reusable alternatives before assembly when they are scientifically useful: raw/display views, overview/detail crops, pre/post states, checkerboards, edges, masks with their actual status, vector diagnostics, signal plots, source excerpts and statistical tables. Preserve the originals and separate the few selected main-figure assets from the larger library.

For each asset, record the existing source/job fields plus the applicable details:

- stable asset, sample, group and ROI IDs;
- direct parent paths and hashes; exact JSON pointer, table column or record key for a plotted value;
- generation command, code version/hash and parameters;
- crop bounds, coordinate convention, orientation, reference frame and transform chain;
- channel/band choices, signal units, display normalization and color range;
- dimensions, statistical unit, aggregation, denominator and uncertainty definition;
- candidate/verified status and allowed interpretation;
- output formats, paths and hashes.

Keep numeric arrays shared by the plotting and editable-assembly steps. The quantitative producer owns the frozen values and encoding contract (axes, transforms, units and normalization). The assembler may re-encode those arrays as native objects, verifying data equivalence and naming that producer. This is not a new calculation. Do not manually retype values or independently estimate a native curve from its raster appearance. Figure filenames, language copies and export formats are file counts, not sample counts.

For a large library, a relative-path visual index with thumbnails, search and links to PNG/SVG/PDF/data can make the work usable. Verify local links and source-copy hashes. Make package size and the location of uncopied raw data clear; a library is optional for a small standalone figure.

## Keep comparisons and mappings honest

**Registration.** Trace ambiguous metric names to the implementation or saved field pointers before declaring them wrong. A group transform evaluated on a particular ROI can be compared with a local refinement evaluated on that same ROI; a full-scan aggregate generally cannot. Keep negative scores and all selected points inside the axes. Automatic tie points, fitted displacements and correlation gains do not measure independent accuracy without independent reference observations.

Transform both vector origins and components when rotating or changing coordinate frames. Declare any visual magnification of arrow lengths. Checkerboards and edge overlays need named states; otherwise readers may compare different processing stages as if they were one result.

**Signals.** Preserve confirmed units; an unknown header unit is not permission to label a wavelength axis in nm or a sensor signal as reflectance. Label a spatial SD envelope as spatial dispersion across pixels, not uncertainty over independent experiments. Do not invent a spatial/depth heatmap from a mean spectrum. A wavelength ribbon is valid when it encodes actual band values; document its exact normalization, including whether it uses the plot range or the mean-value range. Do not award additional evidence-dimensionality credit for the ribbon and the same curve.

**Physical mappings.** Distinguish verified identity, approximate ROI correspondence, recovered-length arithmetic and calibrated pixel-to-depth mapping. A physical marker can identify an interval without independently locating centimetre boundaries. Show measured recovery and the declared missing-material convention accurately; do not silently stretch observed material across the entire logged interval. Do not equate physical material loss with missing observations in a file.

**Isolation.** Derive fixed group roles from the existing rule and manifest, then draw them. Show a concrete boundary and excluded units when that explains leakage control better than an abstract rectangle. Verify before = retained + excluded, disjoint retained memberships, and inheritance of roles by linked modalities/derived samples. Group-count or box-count balance does not establish depth-window balance, class coverage or a valid independent evaluation; do not infer unavailable downstream counts.

## Separate provenance, trust and independence

Store and describe these as separate concepts:

1. **Provenance:** how a value was obtained, such as a direct field or an extraction/refinement of a prior record.
2. **Review/trust policy:** what expert verification establishes and which values qualify for the stated use.
3. **Information independence:** whether model inputs or processing could expose the target/reference.

A provenance category is not automatically a confidence tier, sample weight or exclusion criterion. When the author establishes equal expert review, propagate that decision consistently; permit per-record provenance exceptions if the data contain mixed sources. Conversely, expert approval alone does not demonstrate independence from model-visible descriptions. Do not impose the core-logging case's attribute names, weights or trust policy on another dataset.

Use source-composition colors to indicate origin, not “good” and “bad” labels. Name whether a chart counts attributes, attribute values, records, windows or experts. Keep a confirmed policy in the project's designated contract, and synchronize affected code/docs only within the user's authorized scope; a figure request alone does not authorize changing label policy.

## Build and inspect editable bilingual figures

Keep text, axes, points/curves, legends, simple statistical marks, depth windows, partition cells and logical connections native when the requested format supports them. Use native Office charts with embedded data where helpful. Keep photos and computed spatial rasters as individual replaceable picture objects. If a supporting plot is embedded as an image, state that boundary and supply its plotting source/data and vector export where available.

Compute legibility at the publication size: final font size scales by final width / source-canvas width; effective raster PPI is native pixels / final displayed inches. A 600 dpi whole-figure export cannot add information to a small sensor ROI. Enlarge or simplify only where the data and layout permit; otherwise reduce that inset's claim or move it to the supplement. No canvas dimensions, font family, picture count or aspect ratio from one successful figure is a universal default.

Use the PowerPoint-native QA sequence already specified by this skill. The following repairs proved useful:

- Reserve independent bands for plot titles, tick labels, sensor names and legends. Adequate text-box bounds do not rule out collision with a neighboring box.
- If a label wraps, shorten the wording, widen/reposition its box or allocate the intended number of lines before reducing font size. Re-render after changing fonts or layout.
- Generate each language from the same numeric and object definitions, but inspect both languages independently. Chinese fit does not prove English fit, or vice versa.
- Inspect whole composition and detailed semantic crops; do not infer visual QA from object counts, a contact sheet or hash equality alone. Record which views were actually inspected.
- If a viewer cannot display a large native render, preserve it and use a smaller viewing copy plus exact full-resolution crops. Describe this accurately.
- Test picture replacement in a disposable copy. Check linked/shared image uses and verify that unintended objects or regions are unchanged. A changed ZIP media part proves structure; a rendered comparison tests the visible result.
- Label PDFium rendering of an Office-exported PDF as secondary PDF display QA, not an independent PPTX layout engine.

## Close the figure and document revision

Work in versioned outputs and fix observed issues rather than repeatedly rebuilding without a diagnosis. After a change, refresh the affected rendering, source hashes, inventories, captions and review bindings. Preserve initial validation failures and superseded evidence as history; do not relabel old reports as current passes.

Read the current manifest schema before assembly. Use the actual established manuscript version in schema form (for example `M02`); keep a human-readable figure revision in a separate field. Never invent a passed pipeline stage to satisfy validation. An export-loop pattern can cause a static checker to miss existing SVG/PDF files: retain the raw finding, verify the actual artifacts and record a separate adjudication rather than hiding the failure.

Where authorized, synchronize figure terminology, panel descriptions, captions and main/supplement references in new manuscript and guide copies. Verify numbers, limitations and figure roles together. Render the edited documents: a longer caption may create a short continuation page, displaced heading or awkward break. Repair only the affected passage/layout, preserve scientific qualifiers, then refresh the final document hashes and delivery copies. Do not insert a figure or rewrite unrelated sections merely because captions were updated.

Independent QA should reconstruct what each panel proves and what it cannot prove, recheck selected numeric source paths and interpretive boundaries, inspect final-size decoding and score the existing seven dimensions honestly. Count no extra evidence for duplicate modalities, language copies, a tiny source table or a second display of the same signal. An informed reviewer's reconstruction is not an externally timed 5-second/30-second reader study. A score at the gate threshold can still have nonblocking visual tradeoffs.

Freeze the caption and review report before binding final manifests. Later changes require fresh affected evidence or a new report, not editing an independently signed report in place. Deliver the requested editable figures, previews and data/asset sources, with the actual remaining limitations. A figure-package PASS establishes only its declared scope; it is not manuscript-wide G3, completed experiments, independent registration acceptance or external submission authorization.

## Transferable lessons from a core-logging composite

One successful revision combined a physical hero and texture locator, a shared RGB reference with spectral sensor candidates, spatial diagnostics and paired matching scores, a recovery/depth example, physical split strips with actual boundary photos, and expert-label provenance and co-occurrence summaries. The improvement came from role diversity and explicit links, despite using fewer picture objects than the earlier repetitive layout.

The same case also exposed limits: a tiny sensor inset could not prove fine alignment; a table thumbnail was only an evidence anchor; mean signal and its color ribbon were one information source; fixed physical groups did not determine final window counts. Preserve those reasoning lessons, not the case's sample counts, attribute taxonomy, split seed, canvas geometry or filenames.
