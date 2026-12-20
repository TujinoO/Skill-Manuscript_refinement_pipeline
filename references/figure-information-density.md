# Figure information density and visual-argument gate

Use this reference at L0, L4-L7, and L11 whenever manuscript figures are inventoried, planned, produced, revised, audited, or inserted into the final document.

The objective is high **effective information density** with a compact, visibly full composition following the author's preference. “挤一些” means tighter meaningful grouping and less unused area, with readable labels, data and relationships. “Information entropy” is used here as a practical metaphor for independent, relevant, traceable information carried per unit of figure area—not as a Shannon-entropy calculation. Use the [composition preference](figure-design-style.md#紧凑饱满与小图组合的默认偏好) and the mandatory review questions below.

## Contents

- [Core distinction](#core-distinction)
- [Extended Figure Contract](#extended-figure-contract)
- [Evidence admission and producer routing](#evidence-admission-and-producer-routing)
- [Formal build manifest](#formal-build-manifest)
- [Evidence dimensions](#evidence-dimensions)
- [Seven-dimension scoring gate](#seven-dimension-scoring-gate)
- [Veto conditions](#veto-conditions)
- [Composite and workflow figures](#composite-and-workflow-figures)
- [Mixed-visual logic and framework figures](#mixed-visual-logic-and-framework-figures)
- [Logic-heavy figure contract and gate](#logic-heavy-figure-contract-and-gate)
- [Final-size and export gate](#final-size-and-export-gate)
- [Audit output](#audit-output)
- [Composition review required questions](#composition-review-required-questions)
- [Reference transfer review](#reference-transfer-review)

## Core distinction

Repeated visual grammar across genuinely different data is not redundant evidence: it reduces decoding cost and enables systematic comparisons. For applicable multi-condition composites, load [small-multiples production and review rules](scientific-small-multiples.md). Distinguish crossed factors from a wrapped single sequence, and allow a uniform matrix to carry the main claim.

Effective density increases when a figure adds an independently useful variable, comparison, state, quantity, uncertainty, relationship, or boundary. It does not increase when a figure adds decorative icons, gradients, repeated legends, redundant panels, tiny labels, or unexplained arrows.

```text
effective density = relevant evidence + cross-panel explanation
                    + quantitative traceability
                    - redundancy - decoration - decoding burden
```

This expression is a design heuristic, not a numeric scientific formula.

## Extended Figure Contract

Write one contract per figure group before code or layout:

```yaml
figure_id: stable ID
figure_kind: architecture_pptx | workflow_pptx | quantitative | qualitative | map | mixed | graphical_abstract
submission_status: formal_candidate | prototype
core_conclusion: one falsifiable or bounded sentence
manuscript_job: discovery | method | mechanism | validation | comparison | robustness | boundary
archetype: quantitative_grid | schematic_led_composite | image_plate_quant | asymmetric_mixed_modality
hero_panel: optional; N/A when an equally weighted comparison matrix is the main evidence
claim_dependencies: issue/claim IDs supported by this figure
evidence_inventory: frozen evidence that is actually available; list gaps explicitly
source_classification: measured/source-derived/conceptual/generated/simulated/placeholder per source unit
producer_route: research-figure-design | nature-figure | matlab | mixed with declared primary assembler
panel_map:
  a: {question, evidence, unique_contribution, source, transformation}
  b: {question, evidence, unique_contribution, source, transformation}
cross_panel_links: shared sample/time/space/method/color/scale identifiers
evidence_dimensions: selected dimensions from the list below
statistics: n/unit/center/spread/test/correction/baseline
missing_failure_behavior: how missing, negative, failed, or manual cases appear
encoding: axes/units/colors/shapes/lines/arrows/area semantics
comparison_geometry: locked crop/extent/scale/axes/normalization/color/method order/post-processing fields
area_budget: percentage/relative area per panel, legends, and necessary whitespace with reasons
reading_path: what the reader should see in 5 s and verify in 30 s
final_size: verified width and height or UNKNOWN
font_line_policy: final-size values
export: SVG/PDF plus journal raster requirements
editable_delivery: requested source format and editability boundaries
visual_object_plan: picture IDs, scientific jobs, source/evidence roles, intended subjects, captions/disclosures, crop slots, and replacement states
mixed_visual_richness: target/actual picture count, picture-area fraction, major-region coverage, asset-type mix, repeated-asset count, and exceptions
build_manifest: strict JSON output path
caption_job: standalone interpretation without repeating the Results section
reviewer_risks: likely challenges and observable tests
```

Do not draw when the core conclusion, source data, statistical unit, or transformation is unknown. Mark `AUTHOR_INPUT_NEEDED`.

Before drawing, propose two or three candidate compositions and compare their information gain, evidence coverage, and decoding cost. Select a composition because it best serves the frozen claim and evidence hierarchy, not because it looks fashionable.

## Evidence admission and producer routing

Classify every visual source before production:

| Source mode | Formal role | Counts toward information density? |
|---|---|---:|
| `measured` | direct study evidence | Yes |
| `source-derived` | reproducible transformation of traceable study evidence | Yes |
| `numerical-simulation` | documented formal simulation with code/configuration and bounded validation | Yes, for simulation claims only |
| `author-verified-conceptual` | method/relationship only; never performance | No |
| `generated-concept` | bounded non-evidence schematic with author verification/disclosure | No |
| `simulated` | prototype only | No |
| `layout-placeholder` | prototype only | No |

A formal candidate contains no simulated/layout-placeholder asset and no unresolved replacement. Generated concepts cannot depict result-like activations, maps, masks, metrics, error distributions, or performance comparisons. Notes or metadata cannot convert a prototype into evidence.

Route producers by semantic job:

- `research-figure-design`: architecture/workflow, editable PPTX, evidence storyboard, comparison geometry, raster ledger, mixed assembly;
- `nature-figure`: reproducible Python/R quantitative/statistical plotting from frozen data;
- `matlab`: MATLAB-native plotting from frozen data under [the plotting-library adapter](plot-library-workflow.md), with the same evidence and independent-QA requirements;
- mixed: freeze the selected quantitative producer's outputs first, then assemble without recalculation under a declared primary assembler;
- `scientific-visualization`: independent auditor/gate only.

Respect an explicit editable-source request. PPTX is a preference for dense architecture/workflow figures when no format is specified, not a universal requirement.

For grant/defense or logic-heavy figures in which real scenes, data textures, instruments, actions, outputs, or mechanisms can materially improve comprehension, also load `logic-framework-mixed-visual-composition.md`. Plan multiple meaningful picture objects and distribute them across the scientific path. Their contextual richness does not make conceptual imagery empirical evidence.

## Formal build manifest

Produce one strict UTF-8 JSON `figure_build_manifest` per figure group. Bind:

- manuscript path/version/hash;
- producer Skill path/hash;
- Figure Contract path/hash;
- every source ID, path/hash, source mode, scientific role, claim IDs, transformation, density eligibility, and replacement state;
- every output path/hash/format/role;
- comparison-geometry applicability and locked fields;
- PPTX QA when applicable.

For PPTX, bind the exact deck hash to:

- a current low-resolution PowerPoint whole-slide composition render;
- a materially higher-resolution PowerPoint whole-slide render;
- semantic crop files and coverage; dense one-slide frameworks require at least 12 and normally 16–20, while simpler figures may use fewer only with complete documented coverage;
- text, arrow, equation, and raster inventories;
- for mixed-visual logic figures, target/actual picture count and area fraction, major-region coverage, source/job/disclosure/object-name ledger, independent-picture-object inventory, and representative replacement-test result;
- PowerPoint export status, independent-render status/boundary, and zero unresolved visual issues.

`960 × 540` and `2400 × 1350` are useful 16:9 working defaults, not universal canvas rules. Any edit invalidates the previous renders, crops, inventories, manifest hashes, and approvals.

Validate the manifest in the independent figure-QA dispatch:

```text
python <skill_root>/scripts/figure_package_validate.py <manifest.json> \
  --output <new-validation-report.json>
```

Only `PASS` with `l7_eligible=true` may be registered as `figure_package_validation`. Require one report per registered build manifest, and require every manifest contract/output to match a registered frozen current-visit Figure Contract/export. Duplicate figure IDs and dangling contract/export artifacts block the gate. This deterministic report does not prove scientific truth or visual quality.

## Evidence dimensions

Choose dimensions required by the claim; do not add all dimensions mechanically.

- spatial context or localization;
- temporal evolution;
- magnitude/effect size;
- distribution/heterogeneity;
- uncertainty/error/residual;
- comparator/baseline/control;
- mechanism/contribution/explainability;
- robustness/sensitivity/ablation;
- failure/negative/manual cases;
- workflow/state/decision transition;
- sample/design/provenance;
- boundary/limitation/generalization scope.

A main results figure normally needs more than a lone mean/bar/map. If only one evidence dimension is scientifically available, keep the figure honest and record the limitation rather than fabricating richness.

## Seven-dimension scoring gate

Select the type-appropriate profile in `policies/figure-types.md`. `writing_contracts.py` supports `scoring_profile=quantitative` (default), `logic`, or `single-panel`. For logic, evidence_dimensionality, quantitative_verifiability and cross_panel_linkage may be null with an explicit `score_not_applicable` reason; single-panel permits only cross_panel_linkage N/A. Normalize applicable points to the existing 21-point scale; N/A earns no free points. An independent reviewer must confirm applicability, truthfulness, logic and readability.

Score each dimension 0-3 after rendering at final physical size, relative to the figure's scientific question and required evidence. Complexity is not a goal: an appropriate two-panel figure can earn full scores without extra modalities, photos or experiments. Do not grant points for polish, repeated encodings or irrelevant additions; justify what evidence and linkage are actually necessary.

| Dimension | 0 | 1 | 2 | 3 |
|---|---|---|---|---|
| Claim coverage | no panel directly supports the conclusion | objects shown but claim unsupported | principal claim supported, relevant context incomplete | stated claim, necessary comparison and applicable boundary supported |
| Evidence dimensionality | labels/concepts only | necessary evidence missing | evidence mostly sufficient, one relevant aspect weak | all evidence dimensions necessary for this bounded question are supplied; no count quota |
| Independent panel contribution | most panels removable | substantial repetition | most panels have a distinct job | every panel supplies indispensable evidence |
| Cross-panel linkage | unrelated panels | cosmetic linkage only | shared scale/index/encoding | panels jointly explain the same question through appropriate objects, conditions or scales; multiple modalities not required |
| Quantitative verifiability | no quantities/units | axes exist but definitions weak | unit/n/statistics mostly complete | source, transformations, n, uncertainty, failures traceable |
| Effective area use | large empty/decorative area | weak area-to-evidence match | clear hierarchy, useful grouping and reasonable whitespace | compact, visibly full groups where evidence permits; area matches each job, necessary clearances remain readable, exceptions explained |
| Decoding cost, reverse-scored | confusing legends/colors/arrows | repeated lookup needed | reading path mostly clear | main conclusion visible in 5 s; evidence chain readable in 30 s |

Decision:

- `18-21`: PASS if no veto applies;
- `15-17`: REVISE;
- `0-14`: FAIL.

Record both the total and each component. Never inflate the score merely because the layout looks polished.

## Veto conditions

Any veto fails L7 figure QA regardless of score:

1. no one-sentence central conclusion;
2. a headline value cannot be traced to frozen data/results;
3. a key comparison lacks unit, baseline, n, or uncertainty definition where applicable;
4. representative imagery lacks transparent selection and quantitative/provenance linkage;
5. text, panel labels, scale bars, axes, or legends are unreadable at final size;
6. color, axis, area, filtering, aggregation, or cropping materially misleads;
7. a workflow/schematic is an “empty flowchart”: mostly concept nouns, icons, thick arrows, and whitespace, with no objects, variables, transformations, states, quantities, branches, or verifiable outputs;
8. a formal candidate contains simulated, layout-placeholder, invented, unresolved-replacement, or AI-generated result-like content; disclosure does not remove this veto, and conceptual/generated non-evidence cannot raise the score;
9. panels invite comparison while using incompatible hidden scales/denominators;
10. missing, negative, failed, or manual cases are silently omitted.
11. a contextual/public/generated picture could be mistaken for study evidence and lacks a visible boundary label;
12. editable delivery was requested but the whole figure, a complete stage, or picture-plus-logic unit was flattened into a raster.

## Composite and workflow figures

### Information-budget gate before production

Do not dispatch a figure producer until the contract answers all of these:

```text
claim -> frozen evidence inventory -> indispensable panel jobs
      -> cross-panel identifiers -> area budget -> reading path -> final size
```

If evidence is scientifically unavailable, record the limitation or reduce the claim. Never use simulated curves, decorative tiles, repeated icons, or tiny labels to make a sparse evidence base appear rich.

Classify the candidate's maturity:

1. decorative diagram: concept nouns, icons, arrows, and whitespace;
2. explicit workflow: real inputs/outputs but weak variables/conditions;
3. verifiable method figure: transformations, states, branches, quantities, and validation outputs;
4. linked composite: panels have unique jobs and shared identifiers;
5. visual argument: phenomenon, magnitude, uncertainty, mechanism, and relevant failure/boundary evidence form one readable chain.

Main-text submission figures should normally reach level 4 or 5 unless the scientific task genuinely requires a simpler representation.

### Composite results figure

Merge by scientific question, never by file count. For a repeated comparison, use an equally weighted matrix as the primary evidence under [small-multiples rules](scientific-small-multiples.md); no hero is needed. For heterogeneous evidence with unequal roles, another useful pattern is:

```text
hero: primary result or spatial object
support 1: magnitude/distribution
support 2: uncertainty/residual
support 3: mechanism/explainability
support 4: robustness/failure boundary
```

Use a shared legend/colorbar and stable sample, time, spatial, or method identifiers. Avoid equal panel areas when the evidence hierarchy is unequal.

For real-image/data composites and visual-richness revisions, use [mixed-evidence-figure-refinement.md](mixed-evidence-figure-refinement.md) to select complementary representations, preserve metric/ROI identity, and assemble a reusable asset library. Fewer picture objects can carry more useful information; repeated signal encodings and unreadable source thumbnails earn no extra evidence credit.

### Geoscience mixed-modality figure

Use maps/remote-sensing/core imagery for context and localization, quantitative panels for magnitude and distribution, error/uncertainty panels for credibility, and explanatory/transition panels for mechanism. Reuse spatial indices, scale, time periods, and color semantics.

### Workflow/method figure

Every stage must show at least:

```text
input object -> key transformation/decision -> output artifact/state
```

Add real representative thumbnails only when they correspond to actual data or outputs. Label branch conditions and arrow semantics (`data`, `control`, `feedback`, `provenance`). Show sample counts, dimensions, state variables, model/data versions, or validation outputs where they are central and known. Do not paste large prompts, code, terminal screenshots, or unreadable tables.

Use `research-figure-design` for the architecture/workflow and editable-PPTX route. Keep every local panel's `input -> operation/decision -> output/state` grammar explicit, reserve connector gutters, and make texture-bearing states independently replaceable. Route embedded quantitative plots to the selected Python/R or MATLAB producer first.

## Mixed-visual logic and framework figures

Use `logic-framework-mixed-visual-composition.md` when a logic figure benefits from real scenes, data/output textures, instruments/actions, or bounded mechanism/process schematics.

For a dense 16:9 grant or defense framework with 3-5 major regions, begin composition testing with 6-12 independent picture objects, commonly 8-10, and about 25%-40% image-bearing area. Treat these as adjustable planning ranges: final-size readability, lawful/truthful asset availability, and distinct scientific jobs control the actual count. Distribute image anchors across at least three major regions when the story permits. Prefer hero-plus-support for narrative context blocks where one object deserves emphasis; scientific comparison blocks may instead use equal-sized matrices without this count preference.

Every picture requires a distinct `scientific_job`, source/evidence classification, provenance, visible caption/disclosure when ambiguity is possible, stable object name, crop/display record, and replacement state. Count no duplicated, fragmented, decorative, or unreadably small image toward richness. In editable PPTX, pictures remain independent replaceable objects and the logic layer remains native; never flatten the page.

## Logic-heavy figure contract and gate

Apply this section to architecture, framework, workflow, research-route, experiment-logic, governed-AI, multi-agent, and human-in-the-loop figures.

### Semantic graph before layout

Freeze a machine-readable semantic graph before selecting the final composition. Include:

```yaml
figure_claim: one bounded sentence
stage_order: 3-5 top-level stages when the science permits
boundaries: training/inference/human_review/evaluation/deployment visibility and execution rules
lanes: data/model/knowledge/control/human/audit roles
nodes: id/label/role/scientific_job/stage/lane/boundary/source_status/inputs/outputs/input_bindings
edges: id/source/target/flow_type/payload/payload_items/condition/ports/route
main_path: ordered node IDs
terminal_nodes: named merge or terminal states
ground_truth_policy: blind-inference rule, output-freeze node, reference nodes, truth-join stage
visual_grammar: unique style for every used node role and edge type
icons: source URL/author/license/attribution/modification/scientific role
```

Use `research-figure-design/scripts/validate_logic_diagram.py` before layout. The producer must retain the contract and report, and the build manifest must bind both under `logic_qa`. Any edit to graph meaning invalidates the layout plan and logic report.

Conserve the semantic payload before drawing. Require every node to declare non-empty `inputs` and `outputs`, and require `input_bindings` to bind each input exactly to one or more incoming edge IDs or an explicit `external:`, `parameter:`, or `internal:` source. Require every edge to declare machine-checkable `payload_items`, and require each payload item to be emitted by the edge source. Treat any consumed but unproduced action, modality mask, uncertainty, candidate, confidence, threshold, reason code, state, probability, or reference token as a causal break. Labels such as “passes decision” do not repair an unregistered payload.

### Required edge semantics

Distinguish at least the used subset of:

- `data`: observations, representations, states, or outputs;
- `knowledge`: rules, retrieved evidence, or constraints;
- `control`: decisions, thresholds, actions, routing, or stopping;
- `feedback`: a downstream state returns to an earlier operation;
- `supervision`: training-only target/loss/optimization influence;
- `audit`: frozen outputs, provenance, reference joins, ledgers, and metrics.

Pair color with line style and a short label. Do not reuse one indistinguishable style for two meanings. Use one connector per logical edge, explicit ports for multi-input nodes, and dedicated gutters. Require zero connector crossings and zero label intrusions on the final render.

After rendering, bind every semantic edge to its actual PowerPoint object or named orthogonal segments. Record `edge_id`, rendered `object_names`, declared and actual source/target ports, visible-arrowhead status, connector crossings, and label intrusions under `qa.edge_render_bindings`. Require complete edge coverage, zero crossings/intrusions, a visible terminal arrowhead, and exact agreement between contract ports and rendered ports. A stored connector, shaft without a visible head, or visually plausible line landing on another port is not a passing edge.

### Causal-completeness gate

Every stage must expose:

```text
input -> operation or rule -> state/output -> next consumer
```

Every decision must expose mutually distinguishable branch conditions and named merge/terminal states. Show reject, manual-review, failure, abstention, and selective-stop branches when they materially exist. A feedback arrow that disappears at a border or a manual-review label without a return/terminal path is a veto.

Separate training, blind inference, human review, and post-freeze evaluation whenever they exist. For reference-blind experiments:

- no reference node or reference-derived edge may enter blind inference;
- output freeze must precede the first truth join;
- reference edges must be typed `audit` and enter evaluation/audit nodes only;
- the join rule must be visible in the figure or legend;
- training-time supervision must not look like an inference-time input.

### Logic-density score

Score 0-3 after final-size rendering:

| Dimension | 0 | 1 | 2 | 3 |
|---|---|---|---|---|
| Causal completeness | headings/icons only | some input/output states | main transformations explicit | every stage exposes input, operation, state, consumer |
| Main-path clarity | cannot reconstruct | frequent backtracking | mostly monotonic | one unmistakable path with explicit handoffs |
| Boundary integrity | phases mixed | boundaries labeled but porous | phase visibility mostly clear | training/inference/human/evaluation and truth access are exact |
| Branch closure | branches disappear | some outcomes unnamed | major outcomes close | every decision condition closes at a merge/terminal state |
| Edge semantics | arrows interchangeable | inconsistent cueing | most flow types stable | every used flow type has unique, decoded grammar |
| Final-size legibility | essential logic unreadable | several conditions/heads weak | minor burden | all conditions, ports, heads, legends readable |
| Visual restraint | decoration dominates | repeated/nonfunctional elements | mostly functional | every visual variable carries a necessary meaning |

Require at least 18/21 and no veto for a formal logic figure. Use the logic scoring profile and semantic-graph checks for conceptual diagrams; do not require fabricated empirical dimensions. Conceptual assets still contribute no empirical evidence.

### Logic vetoes

Any of these fails a formal logic figure:

1. failed or stale semantic-graph validation;
2. reference/ground-truth leakage into blind inference;
3. an unlabeled decision branch or unresolved manual/failure route;
4. a main-path reversal without explicit feedback semantics;
5. indistinguishable visual styles for different edge meanings;
6. connector crossing, label intrusion, hidden arrowhead, or ambiguous port on a critical path;
7. a node with no scientific job or a decorative icon standing in for mechanism/evidence;
8. external icon rights or provenance unresolved;
9. training, inference, human review, or evaluation boundary implied but undeclared;
10. failure of the rendered path-reconstruction or 5-second/30-second reader test.

## Final-size and export gate

- Establish verified journal width/height when available; otherwise mark requirements unknown and use conservative working exports.
- Record the physical-size check numerically: `final_size_checked`, positive `target_width_mm`, `minimum_text_pt`, and the applicable `required_minimum_text_pt` with its policy source. Follow verified journal requirements and explicit user font constraints; absent these, use 7.5 pt as a working minimum recommendation. Check `minimum_text_pt >= required_minimum_text_pt` and inspect actual legibility; a smaller documented requirement is not automatically a prototype. Do not enlarge fonts against user instructions or weaken a requirement just to pass. If final placement is unknown, label the chosen width provisional and do not claim final-size or journal-specific acceptance.
- Compute the rendered minimum text size after scaling the source canvas to the declared physical width. A 2400-pixel export or a large 16:9 editing canvas does not prove physical legibility.
- Inspect the actual single/double-column physical size, not only a zoomed canvas.
- Prefer editable SVG/PDF for line art and plots; provide required PNG/TIFF from the same frozen source.
- Use at least 300 dpi for required raster exports; 600 dpi may be appropriate for line-heavy maps/plots when required or useful. DPI never repairs an unreadable layout.
- Keep font family, sizes, line weights, panel labels, legends, color semantics, and decimal/units policy stable across the manuscript.
- Disable document image compression when Word is the delivery surface.
- Check grayscale and color-vision accessibility; do not rely on red/green alone.
- For PPTX, require a current PowerPoint render from the exact deck hash. OOXML/COM counts and independent renders are supplemental storage/parser evidence, not proof that PowerPoint painted every object.

## Audit output

The independent QA report must contain:

```yaml
figure_id:
candidate_hash:
build_manifest_hash:
package_validation: PASS | FAIL | PROTOTYPE_ONLY
final_size_checked:
information_density_scores:
  claim_coverage:
  evidence_dimensionality:
  panel_contribution:
  cross_panel_linkage:
  quantitative_verifiability:
  effective_area_use:
  decoding_cost:
total:
vetoes: []
scientific_truthfulness: PASS | FAIL
render_readability: PASS | FAIL
density_gate: PASS | REVISE | FAIL
composition_review: separate white-box and black-box answers, evidence anchors, decisions and exceptions as specified below
source_policy: PASS | FAIL
findings: issue IDs with anchors, evidence, repair, acceptance tests
```

Use issue categories `figure_contract` and `figure_information_density`. Figure QA must remain independent of the producer, and a rendering check cannot prove scientific truth.

Run two complementary checks:

- **white-box audit:** inspect the contract, frozen sources, transformations, statistics, provenance, density score, and vetoes;
- **black-box reader test, first pass:** show only the rendered final-size figure and caption, then record the 5-second main conclusion, 30-second evidence chain, and interpretations of color/arrows/scales. Freeze this record before the optional reference comparison described below.

Both checks must answer the composition questions below. Give the black-box reviewer the neutral author brief and intended physical size, without producer self-scores, white-box conclusions or suggested answers. The two checks are complementary perspectives; do not claim two independent people or an externally timed reader study unless that actually occurred.

White-box PASS plus black-box FAIL means decoding cost or hierarchy requires revision. Black-box PASS plus white-box FAIL means the figure may be persuasive but is not sufficiently traceable or truthful. A package-validation PASS is necessary but not sufficient. Source policy, white-box audit, and black-box reader test must all pass for a main-text figure.

## Composition review required questions

For every production/revision candidate, the independent report must explicitly address the following in both perspectives. These are author-specific acceptance questions inside the existing `figure_qa`, not a new manuscript gate or a new numeric score.

| Question | White-box: inspect sources and design records | Black-box: inspect only the final-size figure, caption and neutral brief |
|---|---|---|
| Is the figure sufficiently compact and full? | Are relevant available states/evidence represented, and does the area budget explain major blank regions? | Identify sparse/empty regions or confirm that the whole composition feels full while retaining hierarchy. |
| Are small images combined into useful groups? | For workflow stages check roles and links; for comparison arrays apply the [small-multiples checks](scientific-small-multiples.md): row/column or sequence semantics, cell/source coverage, shared scales, matched geometry, missing/failed cells and final-size budget. | Can the reader explain group boundaries and either the stage job or the across-row/down-column comparisons? Check meaningful changes, scale interpretation, missingness and orderly fullness using the small-multiples questions. |
| Does the compactness remain readable? | Check intended size, comparison geometry, necessary label/connector space and unique contribution; identify duplication or filler. | Inspect actual labels, scales, small targets, overlaps and main path. Point to unreadable or colliding elements, if any. |
| Is a sparse or simplified treatment justified? | Give the actual material, scientific, format or task-scope constraint for each exception. | State whether the visible result still communicates enough for the bounded task; do not infer missing evidence from an unseen source. |

For each perspective record explicit answers, the candidate/render identity, panel or region anchors, and a conclusion of `PASS`, `REVISE` or `NOT_CHECKED`. A grouping question may be `N/A` for a genuinely single-panel task, with a reason; fullness and readability still receive scoped answers. An unviewed render is `NOT_CHECKED`, never an inferred PASS.

If relevant material and space permit richer grouping but the figure remains an empty flowchart, loosely scattered thumbnails or large mostly empty containers, require revision with a concrete regrouping/area-allocation action. A seven-dimension total of 18 or more does not override a missing answer, `REVISE` or `NOT_CHECKED`. Conversely, do not fail a scientifically adequate simple figure solely for missing an arbitrary image quota: record the specific justified exception. Formal truthfulness and readability vetoes still apply.

For an approved layout receiving a small label/color repair, reuse the frozen earlier composition assessment only if its unchanged scope is verifiable. Inspect the current render for affected regions and overall regression, identify the reused evidence and record the current answers. New/major layouts receive a full composition review. Do not force a redesign outside the authorized scope.

## Reference transfer review

For a new design, substantial redesign or a task to remedy superficial reference use, apply [the deep-transfer workflow](figure-reference-transfer.md) and record the following in the existing figure QA. These are qualitative acceptance checks, not a new numeric score or manuscript gate.

| Aspect | White-box: source, mapping and implementation | Black-box: actual visible result |
|---|---|---|
| Data expression | Did the producer search by data structure across domains, inspect actual panels and consider meaningful alternative forms? Does each adopted axis/color/size/facet map to a real target field with appropriate units, ordering, normalization and uncertainty? | In the blind first pass, can the reader make the intended comparisons and distinguish patterns/distributions/changes? Identify information obscured by the chosen form or unnecessary complexity. |
| Color use | Are reference color roles and any sampled regions documented, mapped to target identities or quantitative scales, and preserved in the actual output? Generic defaults cannot silently replace that choice. | Can the reader interpret classes, magnitude, sign, emphasis and missingness from the figure? Check actual contrast, color area, legends and cross-panel consistency. |
| Composition and realization | Does the reference-to-target mapping identify actual panels/objects, useful grouping and related data? Verify that the claimed design appears in the saved render. | Does the full figure communicate hierarchy and useful relationships at final size, with compact, readable image groups where applicable? A similar outer frame alone is insufficient. |

After the blind reader record is fixed, the black-box route may inspect the neutral source reference images/panels to compare the three aspects. For these design tasks, perform this second comparison when the references are available; do not include the producer's intended answers, self-scores, preferred verdict or white-box conclusions. Keep blind observations and reference comparison distinguishable. A reference should inspire improvements, not dictate an identical panel count, color scheme or scientific meaning.

Report panel-level evidence and PASS/REVISE/NOT_CHECKED in each applicable aspect. A list of retrieved IDs, an unviewed contact sheet, a generic palette swap or a completed form cannot establish PASS. Conversely, reject a more elaborate form when the actual data/reading task favors a simpler one, and state that reason. A bounded small edit can reuse the validated design scope and check only the affected mapping/render; missing libraries or unavailable captions retain the adapter's explicit limitation and recovery path.

