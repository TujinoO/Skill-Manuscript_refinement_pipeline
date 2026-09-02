# Reproducible dispatch prompt templates

Replace every `<placeholder>` with an explicit value or `UNKNOWN/AUTHOR_INPUT_NEEDED`. Never omit a placeholder by silently assuming it.

## Contents

- [Common reviewer header](#common-reviewer-header)
- [L0 orchestration](#l0-orchestration)
- [L1 `paper-audit`](#l1-paper-audit)
- [L1/L6/L9/L11 integrity scan and adjudication](#l1l6l9l11-integrity-scan-and-adjudication)
- [L2 `nature-statistics`](#l2-nature-statistics)
- [L2 reference discovery and verification](#l2-reference-discovery-and-verification)
- [L3 Route A](#l3-route-a--academic-paper-reviewer-full)
- [L3 Route B](#l3-route-b--nature-reviewer)
- [L3 Route C](#l3-route-c--paper-audit-deep-review)
- [L4 synthesis](#l4-synthesis)
- [L5 `academic-paper revision`](#l5-academic-paper-revision)
- [L6 regression](#l6-regression)
- [L7 figure production](#l7-figure-production)
- [L7 independent figure QA](#l7-independent-figure-qa)
- [L8 `nature-writing`](#l8-nature-writing)
- [L9 `nature-polishing`](#l9-nature-polishing)
- [L9 `latex-paper-en`](#l9-latex-paper-en)
- [L10 reviewer routes](#l10-route-a--academic-paper-reviewer-re-review)
- [L11 final content gate](#l11-final-content-gate)
- [L11 final page gate](#l11-final-page-gate)
- [L11 package manifest and L12 handoff](#l11-package-manifest-and-l12-handoff)

## Common reviewer header

Prepend this header to every independent review route:

```text
Role: read-only independent reviewer.
Resolved Skill path and fresh instance ID: <absolute SKILL.md>, <unique ID>.
Pipeline stage: <L1/L3/L10/L11>.
Frozen manuscript: <absolute path>.
Frozen version and SHA-256: <M-version>, <hash>.
Neutral evidence inventory: <absolute path>.
Target journal/field: <value or TARGET_JOURNAL_PENDING>.
Do not read: <other reviewer report paths>.
Do not modify the manuscript or any producer artifact.
For every substantive issue provide a stable local ID, severity, exact anchor,
direct evidence, scientific/submission impact, minimum repair, and an observable
acceptance test. Separate deterministic evidence from inference. Do not invent
missing data, citations, journal rules, or experiments.
Write only to: <route-specific report path>.
```

## L0 orchestration

```text
Use academic-pipeline to classify this as an existing-manuscript entry.
Mode/intensity: <mode>/<intensity>.
Publication track: <chinese | sci-english | bilingual | AUTHOR_INPUT_NEEDED>.
Source manuscript: <path>.
Available data, code, figures, references, and prior reports: <paths>.
Do not revise prose. Produce only: material inventory, missing-input list,
recommended entry stage, frozen-version plan, terminology-ledger headings,
evidence-inventory headings, and the next gate. Preserve the original.
For DOCX, also dispatch documents in read-only extraction/render mode; for PDF,
dispatch pdf read-only extraction/rendering. If rendering is unavailable, record
that page-level visual QA has not occurred.
Also create a positioning card, provisional storyline map, contribution dependency
graph, and figure inventory using references/writing-and-argument-contracts.md and
references/figure-information-density.md. Do not fill unknown facts; use
AUTHOR_INPUT_NEEDED. Inventory each figure's manuscript job, claim, source data/code,
panels, final size, and provenance; flag untraceable quantitative figures and empty
flowcharts.
Create protected-fact, abbreviation, terminology, formula, and figure/table registry
skeletons from references/manuscript-integrity-and-language.md. Do not infer missing
full names, definitions, or canonical values.
```

## L1 `paper-audit`

```text
<common reviewer header>
Use paper-audit in gate mode; add deep-review only if needed for a full issue pack.
Prioritize data/split leakage, experimental unit, metric/denominator consistency,
formula and symbol consistency, abstract-body-table-figure numerical conflicts,
unsupported claims, citation integrity, reproducibility, and desk-reject risks.
Also check formula-to-section purpose and downstream use, abbreviation first
definitions, terminology/case/hyphen consistency, figure/table/equation/citation
bidirectionality, protected-fact propagation, and format-specific extraction
boundaries. Adjudicate scanner hits; do not copy raw regex matches into the ledger.
Return an explicit PASS/FAIL for G1_INTEGRITY. If FAIL, identify the minimum
evidence needed for L2. This is not language polishing.
```

## L1/L6/L9/L11 integrity scan and adjudication

```text
Frozen source/version/hash: <path/version/hash>.
Registry contract: <JSON path or NOT_AVAILABLE>.
Run <skill_root>/scripts/manuscript_integrity_scan.py read-only and write only to
<new scan-report path>. Record format/extraction method and every boundary.
Then review the report against references/manuscript-integrity-and-language.md,
the actual manuscript, target-journal rules, and frozen ledgers. Classify each
candidate/batch as confirmed_issue, accepted_usage, false_positive,
journal_rule_pending, or author_input_needed. Give confirmed issues an anchor,
severity, evidence class, minimum repair, and acceptance test. Never auto-replace
the source, infer an error solely from a pattern, or infer PASS from zero/fewer
matches. DOCX/PDF still require controlled render and page QA.
```

## L2 `nature-statistics`

```text
Use nature-statistics to audit and, where supported by supplied data, repair the
experimental/statistical reporting plan.
Manuscript/version: <path>, <version/hash>.
Data and split manifests: <paths>.
Outcome, predictor, grouping, repeated-measure, technical-repeat, baseline,
ablation, seed, and comparison definitions: <facts or AUTHOR_INPUT_NEEDED>.
Explicitly define independent experimental units, analysis units, repetition
levels, uncertainty, effect sizes, assumptions, tests/models, multiplicity, and
figure/table reporting. Do not compute unsupported n/p/CI. Deliver a statistical
analysis plan, required recomputation list, reporting contract, and
AUTHOR_INPUT_NEEDED list to <output path>.
If sample-level data or split hierarchy are missing, label this PLAN-ONLY: do not
calculate, repair, or validate any manuscript result.
```

## L2 reference discovery and verification

```text
Evidence gap: <specific claim/topic/competitor/time range>.
First use academic-search for a broad lightweight scan, deduplicated by DOI/arXiv,
then inspect a small core set. Do not add a source merely from title relevance.
After author/core-source selection, use nature-ref-verifier to check author order,
title, year, venue, volume/issue/pages, and identifiers from multiple sources.
Record whether bibliographic identity is verified separately from whether the
paper supports the manuscript claim. Write verified items to the local library;
use bib-search-citation only for subsequent local retrieval/citation keys.
Never invent metadata or access restricted full text unlawfully.
```

## L3 Route A — `academic-paper-reviewer full`

```text
<common reviewer header>
Use academic-paper-reviewer in full mode. Produce independent Journal-Fit,
Methodology, Domain, Cross-disciplinary, and Devil's Advocate assessments, then
an editorial synthesis. Preserve overlapping findings. Evaluate novelty,
methodological validity, evaluation fairness, reproducibility, claims/evidence,
limitations, organization, and field/non-specialist clarity. A Devil's Advocate
Critical issue must receive an explicit editorial adjudication. Output reports
and roadmap only; do not edit the manuscript.
```

## L3 Route B — `nature-reviewer`

```text
<common reviewer header>
Use nature-reviewer for a fresh high-impact-journal pressure test with distinct
reviewer perspectives and cross-review synthesis. Challenge originality,
scientific importance, broad interest, technical reliability, evidence strength,
scope, and non-specialist readability. Every substantive concern must include a
claim pointer, evidence pointer, and resolution test. Do not force balanced praise
or suppress a minority blocker. Do not edit the manuscript.
```

## L3 Route C — `paper-audit deep-review`

```text
<common reviewer header>
Use paper-audit in deep-review mode. Keep script/deterministic evidence separate
from LLM judgment. Focus on internal contradictions, overclaiming, formulas,
data-split/evaluation fairness, reproducibility, citation/structure failures, and
submission blockers. Use exact quotations or section/table/figure/equation
anchors. Return the route report only; do not synthesize other reviewers.
```

## L4 synthesis

```text
Use academic-pipeline only as the orchestration framework to normalize these
completed independent reports: <paths>.
Do not modify the manuscript. Preserve every source route and original issue ID.
Merge only identical underlying failures with one shared acceptance test.
Apply P0 one-vote blocking, adjudicate conflicts by frozen evidence, and produce:
master issue ledger, confidence/provenance map, conflict table, prioritized
revision roadmap, infeasible-work/claim-downgrade options, and the exact G2 author
decisions required. Write to <paths>.
Also produce the positioning card, storyline map, contribution dependency graph
(gap -> method -> experiment -> result/figure -> bounded conclusion -> limitation),
section contracts, and one paragraph-job record per substantive paragraph. Use
references/writing-and-argument-contracts.md. Do not rewrite prose. Classify
relevant issues as positioning, storyline, paragraph_job, reader_burden, or
ai_like_style. G2 must confirm the one-sentence contribution and figure plan.
```

## L5 `academic-paper revision`

```text
Use academic-paper in revision mode.
Frozen source/version/hash: <path/version/hash>.
Approved issue IDs only: <IDs>.
Master ledger and acceptance tests: <path>.
Frozen results ledger/statistical plan/terminology: <paths>.
Protected-fact, abbreviation, terminology, formula, figure/table, and citation registries: <paths>.
Target journal and author decisions: <values/paths>.
Approved positioning, contribution, section, and paragraph-job contracts: <paths>.
Revision pass: <content | structure | expression | compression>.
Anchor the manuscript and process issues by P0 -> P1 -> P2 -> P3. Apply local
patches only within the named pass; keep untouched regions unchanged. Do not run
compression before content and structure are stable. Write a new manuscript file and
produce patch, deterministic apply report, response matrix, and unresolved
limitations plus a protected-fact/unchanged-scope report. If an issue requires a structural rewrite, scope expansion, new
experiment, or unsupported fact, stop and request the relevant checkpoint. Do
not perform full SCI translation in this stage.
For expression work, review AI-like patterns contextually and preserve paragraph
jobs, facts, equations, citations, scope, and limitations. Keep mechanical
spacing/punctuation/style cleanup in a separately labelled batch with explicit
global-replacement exclusions.
```

## L6 regression

```text
Audit revised candidate <path/version/hash> against frozen data/results,
statistical plan, references, original manuscript, approved patch, and apply
report <paths>. Use nature-statistics for changed statistical claims,
nature-ref-verifier for changed references, and paper-audit gate for cross-section
consistency. Check every changed number, denominator, formula, symbol, table,
figure caption, citation, claim, and limitation. Report regressions and an
explicit G3_SCIENCE_FREEZE PASS/FAIL. Do not polish language.
Reconcile protected-fact propagation; abbreviation, terminology, formula,
figure/table, and citation registries; and the L1-to-L6 scanner delta. Verify each
formula's section purpose, definitions, units, assumptions, downstream use, and
implementation parity. A lower scanner-match count is not a regression PASS.
Also compare the positioning card, contribution dependency graph, section
contracts, and paragraph-job map against the revised manuscript. Fail when a
claimed contribution lacks a real experiment/result, a paragraph has no unique
job/evidence, or title/abstract/introduction/results/conclusion no longer share
the same bounded positioning.
```

## L7 figure production

```text
Use a figure producer only after G3 PASS. Route architecture/workflow/editable
PPTX, comparison geometry, raster ledgers, and mixed assembly to
research-figure-design. Route reproducible quantitative/statistical plotting to
nature-figure. For mixed figures, freeze quantitative subpanels first and name
one primary assembler that may not recalculate their values.
Frozen source data/statistics: <paths and hashes>.
Scientific message and panel jobs: <facts>.
Target physical size/export requirements: <verified values or UNKNOWN>.
First produce one Figure Contract per figure group. Then generate reproducible
source/editable output, source-data/state files, SVG/PDF, required PNG/TIFF or
PPTX, caption/statistical annotations, and provenance. Also produce one strict
JSON figure_build_manifest binding manuscript, producer Skill, Figure Contract,
every source/output path and hash, source class, comparison geometry, and PPTX QA
when applicable. Write only to <figure output paths>.
Use the extended contract in references/figure-information-density.md: declare
hero panel, frozen evidence inventory, evidence dimensions, cross-panel links,
area budget, 5-second/30-second reading path, missing/failure behavior, and
reviewer risks. Before coding, propose 2-3 candidate compositions and compare
their information gain, evidence coverage, and decoding cost. Effective density must come from real variables, states,
quantities, uncertainty, comparisons, and traceable relationships. Do not use
tiny text, decoration, repeated legends, or invented thumbnails to simulate
complexity. A workflow panel must expose input objects, transformations,
outputs/states, branches, and arrow semantics; otherwise stop as an empty
flowchart.
For architecture, framework, workflow, research-route, or experiment-logic
figures, build and validate a semantic graph before page layout. Register every
typed node, edge, lane, execution/visibility boundary, branch condition, port,
main-path node, truth/reference rule, and external icon source/license. Separate
data, knowledge, control, feedback, supervision, and audit edges with stable
visual grammar. Stop on truth leakage, an unlabeled decision branch, a dangling
manual-review/failure route, a crossing main-path connector, or a failed
path-reconstruction test. Bind the current logic contract and validation report
into the figure_build_manifest.
When field scenes, data/output textures, instruments/actions, or bounded
mechanism/process schematics materially improve a grant/defense or logic-heavy
figure, load references/logic-framework-mixed-visual-composition.md. Produce a
visual_object_plan before sourcing. For a dense 16:9 grant/defense canvas, test
6-12 independent picture objects, commonly 8-10 and about 25%-40% image-bearing
area, distributed across at least three major regions when the story permits.
These are planning ranges, not quotas. Every picture needs a distinct scientific
job, source/evidence class, provenance, visible caption/disclosure where
ambiguity is possible, stable object name, crop/display record, and replacement
state. Do not repeat, fragment, decorate with, or shrink images to meet a count.
Keep each raster independently replaceable and keep text, captions, borders,
arrows, ports, boundaries, and logic native; never flatten the figure. Record
actual count/area/coverage/type mix plus a representative replacement test.
Classify every visual source as measured, source-derived, author-verified
conceptual, generated concept, simulated, or layout placeholder. A formal
candidate contains no simulated/layout-placeholder result and no unresolved
replacement. Generated concepts are non-evidence and cannot raise the score.
For PPTX, bind the exact deck hash to current PowerPoint overview/full renders,
semantic crop files/coverage, text/arrow/equation/raster inventories, export status,
independent-render status, and zero unresolved issues. PowerPoint's saved-file
render is authoritative. Treat 960x540 and 2400x1350 only as 16:9 working defaults.
```

## L7 independent figure QA

```text
Use scientific-visualization as a read-only figure auditor.
Candidate exports: <paths>.
Figure Contracts, build manifests, source/raster ledgers, comparison geometry,
captions, statistical contract, and PPTX hash-bound QA evidence: <paths>.
For logic-heavy figures also inspect the semantic-graph contract/report, complete
node/edge/lane/boundary registries, path-reconstruction test, branch-closure and
truth-visibility audits, icon provenance, and logic-density score.
For mixed-visual logic figures also inspect the visual-object/richness plan,
target/actual picture count and area fraction, major-region coverage, asset-type
mix, source/job/evidence/disclosure ledger, exact-deck picture-object inventory,
and replacement-test result. Report a separate fullness/editability decision:
the page must contain several distributed, readable, scientifically purposeful
picture anchors without repeated/tiny count inflation; contextual or generated
imagery that could look empirical needs visible disclosure; editable delivery
fails if the figure or a complete stage is flattened.
First run the bundled figure_package_validate.py inside this independent
dispatch and write one new figure_package_validation JSON report per manifest.
Stop if the decision is not PASS with l7_eligible=true.
Inspect truthful encoding, transformations, missing data, axis/scales, units,
n, uncertainty/CI, labels, color-vision accessibility, contrast, final physical
size, fonts, DPI, and export metadata. Separate automated checks from scientific
and journal-rule judgments. Output actionable findings and PASS/FAIL; do not edit
the figures.
Independently score claim coverage, evidence dimensionality, panel contribution,
cross-panel linkage, quantitative verifiability, effective area use, and decoding
cost from 0-3. List every veto explicitly. Report separate scientific-truth,
final-size readability, and information-density decisions. PASS requires >=18/21
and no veto. Also run a black-box reader test from only the final-size figure and
caption: record the 5-second conclusion, 30-second evidence chain, and meanings of
color/arrows/scales. A polished but hollow figure fails.
Reject simulated/layout-placeholder leakage, unresolved replacements, stale
PPTX renders/crops, or conceptual/generated elements counted as empirical
evidence. The package validator is necessary but cannot prove scientific truth
or rendered readability.
```

## L8 `nature-writing`

```text
Use nature-writing to rebuild, not literally translate, the frozen Chinese
scientific manuscript <M02 path/version/hash> as SCI English.
Inputs: terminology ledger, claim-evidence map, figures/tables, verified references,
paper type, and target journal <paths/values>.
Also provide the confirmed positioning card, contribution dependency graph,
section contracts, and paragraph jobs <paths>.
Step 1 only: produce the one-sentence contribution, English terminology ledger,
section outline, paragraph job map, claim-evidence-boundary map, and assumptions/
missing-input list. Preserve every numerical value and evidence boundary. Mark
gaps [Evidence needed]. Stop for ENGLISH_STRUCTURE author confirmation before
producing the complete English draft. Never add a mechanism, citation, result,
generality, causality, or significance.
```

## L9 `nature-polishing`

```text
Use nature-polishing section by section on the author-confirmed English structure
<path/version>. Diagnose paper type and section job first, then paragraph logic,
claim/evidence/boundary, sentence clarity, and lexical style. Protected facts:
<numbers, units, terminology, model/dataset names, citations, causal strength,
scope, limitations>. Return polished text, revision notes, semantic-risk list,
unresolved evidence gaps, and a reader-burden regression against the approved
paragraph jobs. Do not make the prose stronger than the evidence. Flag ambiguous
meaning instead of silently rewriting it. Remove AI-like transitions and
self-evaluation only when the scientific relation remains explicit.
```

For `publication_track=chinese`, do not use this English producer. Preserve the
G3-passing Chinese argument, run only approved Chinese expression/compression
outputs through `documents` plus `paper-audit` source-level integrity regression,
and produce the same protected-fact, terminology, cross-reference, scanner, and
render evidence.

## L9 `latex-paper-en`

```text
Use latex-paper-en on this existing English LaTeX project: <root/main.tex>.
Run modules in order: compile, bibliography, format, figures/tables/captions,
grammar/de-AI, logic/abstract/title/venue adaptation as required. Preserve all
\cite{}, \ref{}, \label{}, macros, math, numbers, units, models, and datasets.
Compile and verify bibliography after edits. Report semantic risks separately.
Do not use this route if no real .tex project exists.
```

## L10 Route A — `academic-paper-reviewer re-review`

```text
<common reviewer header>
Use academic-paper-reviewer in re-review mode.
Original/revised manuscripts: <paths/hashes>.
Round-1 reports and roadmap: <paths>.
Response matrix, patch, apply report: <paths>.
For every old issue label addressed/partial/unresolved/made_worse and cite visible
resolution evidence. Independently find regressions and new issues. Return an
editorial decision and route report only. Do not edit the manuscript and do not
read Route B/C outputs before finishing.
```

## L10 Route B — fresh `nature-reviewer`

```text
<common reviewer header>
Perform a fresh nature-reviewer assessment of the revised candidate. Do not limit
the review to Round-1 issues. Do not receive Round-1 reports, master ledger,
response matrix, or the other re-review routes before finishing. Reassess
originality, importance, broad interest, reliability, evidence boundaries, and
readability. Give claim/evidence pointers and resolution tests for every concern.
```

## L10 Route C — `paper-audit re-audit + gate`

```text
<common reviewer header>
Use paper-audit re-audit with prior audit <path>, original and revised candidates
<paths/hashes>, and apply evidence <paths>. Classify resolved, persisting,
regressed, and new issues, then run gate. Give an explicit route PASS/FAIL and
minimum recovery stage for every blocker. Do not edit the manuscript.
```

## L11 final content gate

```text
Run a fresh final content assessment in a new isolated instance/context on <M04
candidate path/hash>; do not reuse L10 Route C and do not merely
check the known issue list. Use paper-audit gate, full nature-ref-verifier audit,
nature-statistics/final-integrity checks as applicable, and nature-data based only
on real repository/access facts. Verify citations and their local claim context,
numbers, statistics, originality boundaries, declarations, data/code availability,
limitations, and common AI-research failure modes. Output G5_CONTENT PASS/FAIL,
open counts, boundaries, and recovery path. Do not repair content inside the gate;
return to the appropriate producer stage and freeze a new version. If the target
journal is pending, report general readiness only, not journal-specific readiness.
Reconcile the protected-fact propagation matrix and all abbreviation, terminology,
formula, figure/table, citation, and scanner-adjudication registries. Recheck
spelling, punctuation, abnormal/invisible spacing, tracked changes/comments,
fields/cross-references, and source styles. Batch mechanical findings but do not
hide any P0-P2 issue behind a typo count.
```

## L11 final page gate

```text
Use documents and/or pdf in read-only gate mode to render the final DOCX/PDF
<paths>. For LaTeX, compile the complete frozen source tree and bibliography.
Inspect every page
at final size for cropping, overlap, overflow/blank pages, table splitting, figure
clarity, equations, fonts, cross-references, captions, headers/footers, and private
metadata. Preserve page images or an inspection manifest. Output G5_PAGE PASS/FAIL.
Recheck every embedded figure at its actual physical size. Confirm that its panel
labels, axes, scale bars, and legends remain readable and that the information-
density score/veto decision still applies after document placement.
If controlled rendering is unavailable, state that page QA is not complete; do
not infer PASS from text extraction. Do not edit inside L11; return to L9 for any
LaTeX/layout repair and then freeze/recheck the new candidate.
```

## L11 package manifest and L12 handoff

```text
At L11, package only artifacts intended for the requested gates. Create a frozen submission
manifest with absolute paths, versions, SHA-256 values, clean/tracked roles,
remaining limitations, verified journal requirements, and all declarations.
Keep source, internal reviews, working drafts, clean manuscript, response package,
figures/source data/code, bibliography, supplements, and final PDF distinct.
After both G5 gates pass and SUBMISSION_AUTHORIZATION is confirmed, L12 releases
that immutable package. Do not edit at L12 and do not submit externally without
a separate explicit user request for the external action.
```
