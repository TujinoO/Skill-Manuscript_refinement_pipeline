# Reproducible manuscript workflow

Workflow version: `1.4.0`

This reference defines the canonical L0-L12 state machine. The orchestrator may enter at a later stage only when the required upstream artifacts and gate evidence already exist.

## Contents

- [Control model](#control-model)
- [Canonical stage map](#canonical-stage-map)
- [Detailed stage cards](#detailed-stage-cards)
- [Legal loops](#legal-loops)
- [Parallel and serial work](#parallel-and-serial-work)
- [Version and artifact layout](#version-and-artifact-layout)
- [Intensity profiles](#intensity-profiles)

## Control model

Keep four roles separate:

| Layer | Responsibility | May edit manuscript? |
|---|---|---|
| Orchestration | Route stages, freeze versions, manage state, merge reports, enforce checkpoints | No substantive prose edits |
| Evidence/production | Analyze data, revise approved text, build figures, prepare deliverables | Only within the dispatched artifact scope |
| Independent review | Challenge evidence, claims, methods, figures, and readability | No |
| Final gate | Decide readiness and inspect rendered delivery | No scientific-content edits |

The same Skill may appear in more than one stage, but it must not be the only final checker of an artifact it produced.

## Canonical stage map

| Stage | Purpose | Primary dispatch | Required output | Exit rule |
|---|---|---|---|---|
| L0 | Inventory, preserve source, freeze version, publication track, positioning, terminology, and argument/integrity contracts | `academic-pipeline`; `documents`/`pdf` read-only is mandatory for matching DOCX/PDF input | project manifest, M00 hash, positioning card, contribution/storyline map, evidence and consistency registries | G0 materials |
| L1 | Find deterministic desk-reject blockers and consistency/cleanliness candidates before expensive work | `paper-audit gate`, bundled read-only scanner, optional `deep-review` | anchored blocker report, adjudicated scan, and initial ledger | G1 integrity |
| L2 | Repair facts that prose editing cannot fix | `nature-statistics`, `nature-ref-verifier`, `academic-search`, author data/code | evidence-fixed M01, statistical plan, verified references, unique results ledger | return to L1 |
| L3 | Obtain independent reviewer perspectives on one frozen version | three isolated review routes (`quick`: one targeted route) | raw read-only reports | L3 review-completion check |
| L4 | Convert reports into one executable problem set and argument map | orchestrator/`academic-pipeline` | master issue ledger, conflict decisions, contribution dependency graph, paragraph-job map, revision roadmap | G2 author scope |
| L5 | Repair Chinese scientific content, structure, expression, and compression in separate patch passes | `academic-paper revision` | M02 candidate, pass-labelled patches, apply report, response matrix | L5 patch-applied check |
| L6 | Detect regression in evidence, numbers, statistics, formulas, citations, protected facts, abbreviations, terminology, objects, positioning, storyline, and paragraph jobs | `nature-statistics`, `nature-ref-verifier`, `paper-audit gate` plus bundled scanner | scientific/argument/integrity regression report, frozen M02 | G3 science freeze |
| L7 | Route, reconstruct, assemble, and independently audit truthful high-density figures | `research-figure-design` for architecture/PPTX/assembly; `nature-figure` for quantitative plots; then `scientific-visualization` | figure contracts, strict build manifests, source data/scripts, exports, package validation, density/veto and QA reports | L7 figure-QA check |
| L8 | Rebuild the argument as SCI English, not sentence-by-sentence translation; skip only for the recorded `chinese` track | `nature-writing` | M03 structure, one-sentence claim, section/paragraph jobs, claim-evidence map | author confirms English structure |
| L9 | Run track-appropriate paragraph polish/de-AI review, deterministic cleanliness regression, and Word/LaTeX preparation | `nature-polishing` for English; `documents`/approved Chinese output for Chinese; conditional `latex-paper-en` | M04 candidate, semantic/reader-burden/integrity regression report, compilable/formatted source | L9 candidate-freeze check |
| L10 | Verify old fixes and search for new failures | independent re-review routes | addressed/partial/unresolved/regressed/new matrix | G4 re-review |
| L11 | Re-run integrity from scratch and inspect every rendered page | `paper-audit`, `nature-ref-verifier`, `nature-data`, `documents`, `pdf` | content-gate report and page-gate report | both G5 gates pass |
| L12 | Release the already gated traceable package | orchestrator | immutable M05 handoff | author submission authorization already confirmed at L11 |

## Detailed stage cards

### L0 — initialize and freeze

Inputs:

- source DOCX, PDF, Markdown, Typst, or LaTeX project;
- raw or summarized data paths;
- figure source files and scripts;
- reference library or bibliography;
- target journal if known.
- publication track: `chinese`, `sci-english`, or `bilingual`.

Actions:

1. Preserve the original as read-only input; do not rename or overwrite it.
2. Record an absolute path, SHA-256, timestamp, and manuscript version `M00`.
3. Inventory paragraphs, tables, equations, figures, comments, tracked changes, supplementary files, data, code, and references.
4. Create separate protected-fact, abbreviation, terminology, formula, and figure/table registries using `manuscript-integrity-and-language.md`.
5. Create an evidence inventory mapping each major claim to data, analysis, figure/table, and citation sources.
6. Create a positioning card: paper type, reader, target journal/status, problem, exact gap, one-sentence contribution, scope, and comparators.
7. Create a provisional storyline map and contribution dependency graph (`gap -> method -> experiment -> result/figure -> conclusion -> limitation`).
8. Inventory existing figures with their manuscript job, claim, source data/code, panel structure, final size, and provenance; flag hollow schematics and untraceable quantitative figures.
9. List missing inputs explicitly.

For DOCX input, dispatch `documents` read-only extraction and controlled rendering when available; for PDF input, dispatch `pdf` extraction/rendering. A text-only fallback must state that page-level visual inspection has not occurred.

For LaTeX, freeze and hash the complete self-contained source directory—`main.tex`, every included `.tex`, `.bib`, figures, class/style files, and local assets—not only the main file. Keep pipeline state and generated build files outside the frozen directory unless they are intentionally part of the immutable candidate.

G0 passes only when the manuscript is recoverable, sources can be located, and missing evidence is not being silently assumed.

### L1 — deterministic integrity gate

Run a cheap, reproducible inspection first. For DOCX, render to PDF when the `documents` environment supports it. If rendering is unavailable, state that the inspection is structural rather than page-visual.

Run `scripts/manuscript_integrity_scan.py` on the frozen source, optionally with a JSON contract generated from the registries. Store its source hash, extraction method, boundaries, findings, abbreviation inventory, cross-reference inventory, and numeric inventory. The scanner emits candidates only; `paper-audit` must adjudicate each candidate or batch before it enters the issue ledger. Zero matches never imply G1 PASS.

Check at minimum:

- abstract/body/table/figure/conclusion numerical consistency;
- independent train/validation/test grouping and leakage risk;
- one definition for every metric, denominator, cohort, state, action, and formula symbol;
- traceability of baseline, ablation, random seed, model/configuration, and experimental unit;
- citation existence and whether cited work can support the nearby claim;
- unsupported causal, universal, novelty, or performance claims;
- missing ethics, data, code, funding, conflict, contribution, or AI-use statements where applicable.
- formula-to-section purpose, symbol/assumption/unit definitions, downstream use, and implementation parity;
- abbreviation first definitions in abstract/body as required, terminology/case/hyphen consistency, and specialist spelling boundaries;
- figure/table/equation/citation bidirectional correspondence and first-reference order;
- abnormal/invisible spacing, punctuation, copied styles, and repeated AI-like language patterns, recorded as candidate classes rather than automatic errors.

Every finding needs an ID, severity, exact anchor, direct evidence, required action, and acceptance test. If `P0 > 0`, record G1 FAIL and enter L2. Do not start L8/L9.

### L2 — evidence and analytical repair

Use `nature-statistics` to define independent experimental units, grouping/splits, repetitions, uncertainty, effect sizes, tests, multiple-comparison handling, and reporting requirements. If sample-level data or split hierarchy are missing, this dispatch is `plan-only`: it may identify assumptions and `AUTHOR_INPUT_NEEDED`, but it may not calculate, repair, or validate manuscript results.

Create or validate a unique results ledger. A typical record contains:

```text
experiment_id, sample_id, source_group, split,
y_true, y_initial, y_final, event_type, action,
changed_correct, changed_wrong, manual_flag,
trace_complete, seed, model_digest
```

All manuscript numbers, tables, and figures must be generated from this ledger and one analysis pipeline.

For references:

```text
verify current entries
-> search only defined gaps
-> author selects and reads core papers
-> verify metadata
-> write local .bib
-> use local citation search during writing
-> verify the full bibliography again before submission
```

After repairs, freeze M01 and return to L1. Never jump directly from L2 to reviewer simulation.

### L3 — independent review

Freeze one M01 file and neutral evidence inventory. Dispatch independently:

1. `academic-paper-reviewer full`: journal fit, methodology, domain, cross-disciplinary readability, devil's advocate, editorial synthesis.
2. `nature-reviewer`: originality, importance, broad interest, technical reliability, evidence boundaries, non-specialist readability.
3. `paper-audit deep-review`: deterministic conflicts, overclaiming, evaluation fairness, reproducibility, exact text anchors.

Each route is read-only, uses its own output path, and cannot read another route's report before completing. Repeated findings are retained as confidence signals. If true separate contexts are unavailable, mark any sequential substitute as reduced-independence and do not claim full three-route independence.

### L4 — synthesis and author scope decision

Normalize all findings into the master ledger without losing provenance. Merge only issues with the same underlying failure and acceptance test. Keep distinct proposed remedies as alternatives. Add positioning, storyline, paragraph-job, reader-burden, Figure Contract, and figure-information-density findings with exact anchors and tests.

Adjudication precedence:

1. frozen data and reproducible analysis;
2. direct manuscript evidence;
3. verified external sources;
4. reviewer inference;
5. stylistic preference.

Any evidenced P0 blocks regardless of vote count. A single evidenced minority finding remains in the ledger. Build the section contracts, contribution dependency graph, and paragraph-job map before drafting. Before L5, the author confirms journal/positioning, one-sentence contribution, feasible new analyses or experiments, accepted/rejected issues, claim downgrades for infeasible requests, figure plan, and whether structural rewriting is allowed.

### L5 — patch-based Chinese scientific revision

Use `academic-paper revision` only on author-approved issue IDs. Process P0, then P1, P2, and P3. Anchor the manuscript before editing. Run separate passes in this order: content -> structure -> expression -> compression. Never combine an evidence repair with a broad style rewrite in one opaque patch. Each batch must include:

- exact issue IDs;
- localized before/after patch;
- deterministic apply report;
- changed file/version;
- response matrix entry with evidence and acceptance-test result.
- revision-pass label and preserved-fact/unchanged-scope statement.

Keep untouched areas unchanged. Never invent a result to satisfy a reviewer. If a whole-section move or rewrite is required, record and wait for `STRUCTURAL_REWRITE=CONFIRMED` first.

Use `references/writing-and-argument-contracts.md`. Every retained paragraph needs one job, a claim/evidence/boundary record, and a bridge to the surrounding argument. The compression pass runs only after content and structure are stable.

Also use `references/manuscript-integrity-and-language.md`:

- content pass repairs protected facts, formula definitions/parity, data-result-conclusion propagation, and claim boundaries;
- structure pass repairs section functions, paragraph jobs, formula placement, and object citation order;
- expression pass performs terminology/abbreviation normalization and evidence-preserving paragraph/de-AI revision;
- compression pass removes repetition only after the first three are stable;
- mechanical spacing/punctuation/style cleanup remains a separately logged batch and never closes a scientific issue.

### L6 — scientific regression and freeze

Recheck every changed number, denominator, equation, symbol, statistical claim, table, figure caption, citation, and cross-reference. Run `paper-audit gate` again. G3 requires:

- open P0 = 0 and open P1 = 0; a P1 may close only through verified resolution, validated limitation, or evidence-based rejection;
- every number maps to the unique ledger and denominator;
- statistics and uncertainty are correctly described;
- formulas/symbols are internally consistent;
- new/replaced citations are verified and context-appropriate;
- claims, evidence, and limitations agree across all sections.
- the positioning card still matches title, abstract, introduction, results, and conclusion;
- every claimed contribution reaches a method component, experiment, result/figure, bounded conclusion, and limitation;
- every substantive paragraph retains one necessary job and evidence anchor.
- every headline fact passes the propagation matrix across abstract, body, tables/figures, discussion, and conclusion;
- abbreviation, terminology, formula, figure/table, and citation registries reconcile with the candidate;
- formula purpose/definitions/units/downstream use and code or analysis parity are verified or explicitly blocked;
- a second deterministic scan is compared with the L1 baseline, and every remaining match is adjudicated as an issue, accepted usage, false positive, journal-rule item, or author input;
- no unresolved abnormal-space, punctuation, spelling, or cross-reference class can mask a P0-P2 issue.

If G3 fails, return to L5 for prose/logic issues or L2 for evidence/analysis issues.

### L7 — figure production and independent QA

For each figure group, write the extended Figure Contract in `references/figure-information-density.md` before drawing. For architecture, framework, workflow, research-route, or experiment-logic figures, also freeze and validate the semantic-graph contract before choosing page geometry:

- single scientific message;
- panel-specific evidence job;
- source data and transformation;
- encoding, units, uncertainty, missing-data behavior;
- target physical size, font, line width, color policy, and export formats.
- hero panel, evidence dimensions, cross-panel links, missing/failure behavior, and reviewer risks.
- typed node/edge registries, lanes, execution/visibility boundaries, branch closure, dominant path, port/routing plan, truth/reference policy, and icon provenance for logic-heavy figures.
- for mixed-visual logic figures, a visual-object plan plus target/actual picture count, picture-area fraction, major-region coverage, asset-type mix, visible-disclosure policy, independent-object boundary, and replacement test.

Classify each figure before dispatch:

- `architecture/workflow/editable PPTX`: use `research-figure-design` as producer;
- `quantitative/statistical plot`: use `nature-figure` as producer;
- `qualitative/map comparison`: use `research-figure-design` for evidence storyboard and comparison geometry; use `nature-figure` when values/plots must be generated reproducibly;
- `mixed`: freeze quantitative subpanels from `nature-figure`, then declare `research-figure-design` as the primary assembler without recalculating values.

Classify every source unit as `measured`, `source-derived`, `author-verified-conceptual`, `generated-concept`, `simulated`, or `layout-placeholder`. Formal empirical panels admit only measured/source-derived evidence. A generated concept may remain only in a bounded non-evidence method/graphical-abstract role with author verification and disclosure; it contributes no evidence-density points. Simulated or layout-placeholder results remain in a separately marked prototype, cannot register as formal `figure_export`, and cannot pass L7.

When a grant/defense or logic-heavy figure has material field, data, process, action, output, or mechanism contexts, load `logic-framework-mixed-visual-composition.md`. For a dense 16:9 canvas, test a visually substantial 6-12-picture composition, commonly 8-10 and about 25%-40% image-bearing area, distributed across the main path. These are planning ranges, not quotas: every image must remain readable, perform a distinct scientific job, and carry provenance and evidence status. Never meet the range with repeated, decorative, fragmented, or tiny assets.

Each producer must freeze:

1. a current-visit Figure Contract;
2. a strict UTF-8 JSON `figure_build_manifest` binding manuscript, producer Skill, sources, source modes, outputs, comparison geometry, and, when applicable, PPTX QA;
3. editable/reproducible source and final `figure_export` bundle.
4. for logic-heavy figures, a current semantic-graph validation report and logic-QA audit bound into the build manifest.
5. for mixed-visual logic PPTX, the visual-object/richness record, source and disclosure ledger, exact-deck picture-object inventory, independent-object editability record, and representative replacement test.

For PPTX, use PowerPoint's saved-file render as delivery authority. Bind the exact deck SHA-256 to a low-resolution whole-slide composition view, a materially higher-resolution whole slide, semantic overlapping crops, complete text/arrow/equation/raster inventories, PowerPoint export status, independent-render status, and zero unresolved visual issues. For mixed-visual logic figures, also bind stable picture-object names, displayed/native dimensions, crop ratios, source/job/disclosure/replacement states, actual picture count and area coverage, and the replacement-test result. `960 × 540` and `2400 × 1350` are useful 16:9 defaults, not universal requirements. Dense one-slide frameworks normally need 16–20 crops and never fewer than 12; simpler figures may use fewer only with complete documented semantic coverage. Any edit invalidates every earlier render, crop, inventory, and approval.

Inside the independent `scientific-visualization` dispatch, run:

```text
python <skill_root>/scripts/figure_package_validate.py <figure-build-manifest.json> \
  --output <new-figure-package-validation.json>
```

Register one PASS report per build manifest as `figure_package_validation`, then perform independent truthful-encoding, scales, missing values, `n`, CI/error definitions, comparison geometry, color vision, contrast, final size, DPI, fonts, export metadata, and white-box/black-box QA. The state manager requires the Figure Contract, build manifest, export, package validation, and figure QA from the current stage visit; it rejects an unvalidated manifest, duplicate figure ID, unregistered manifest contract/output, or dangling registered contract/export.

Finally score claim coverage, evidence dimensionality, independent panel contribution, cross-panel linkage, quantitative verifiability, effective area use, and decoding cost. L7 requires at least 18/21 and no veto. Count only eligible scientific information. An empty flowchart—concept nouns, decorative icons, thick arrows, and large whitespace without objects, variables, transformations, states, quantities, branches, or verifiable outputs—is an automatic FAIL. For mixed-visual logic figures, independently judge visual fullness, major-region image coverage, asset-type variety, scientific-job uniqueness, visible evidence boundaries, and picture-object editability. High density must remain clear: do not shrink type, repeat pictures, or repeat legends to raise apparent complexity.

### L8 — SCI English argument rebuilding

Run this stage only when `publication_track` is `sci-english` or `bilingual`. A `chinese` track transitions from L7 directly to L9 after L7 QA; changing track requires an explicit author decision and revalidation of affected downstream artifacts.

Use the frozen M02 rather than a moving Chinese draft. `nature-writing` first identifies task, paper type, section roles, target journal, terminology, and one-sentence contribution. Then build:

- section outline;
- paragraph job map;
- claim-evidence-boundary map;
- assumptions and missing-input list;
- stable English terminology ledger.
- the confirmed positioning card, contribution dependency graph, and paragraph jobs in English rhetorical order.

Show this structure to the author. Do not write the complete polished version until `ENGLISH_STRUCTURE=CONFIRMED`. Translate scientific meaning and rhetorical function, not Chinese word order. Preserve `[Evidence needed]` rather than filling gaps.

### L9 — language and format

Select behavior from the recorded publication track:

- `chinese`: keep the G3-passing Chinese argument, run approved expression/compression output through Chinese paragraph, terminology, abbreviation, mechanical, and format QA; do not invoke SCI-English rewriting.
- `sci-english`: polish only the author-confirmed English structure.
- `bilingual`: preserve separate Chinese and English candidates and run independent consistency checks; do not let one language silently override the other.

Use `nature-polishing` section by section in this order:

```text
paper type -> section job -> paragraph logic
-> claim/evidence/boundary -> sentence clarity -> lexical polish
```

Do not change numbers, units, causal strength, scope, terminology, citations, or limitations. Produce revision notes and a semantic regression check.

Also run a reader-burden regression: verify that each paragraph has one job, referents and transitions are explicit, repeated figure/caption content is removed, and de-AI edits preserve scientific meaning. Flag rather than auto-rewrite ambiguous Chinese or English constructions.

Run the bundled scanner before and after the final mechanical batch. Review AI-like templates contextually: repeated contrasts, symmetric enumeration, slogan-like abstractions, meta-phrases, and unsupported praise are search signals, not banned words. Require a protected-fact/terminology/formula/cross-reference diff and record every global replacement exclusion. A lower match count is not evidence that meaning was preserved.

Use `latex-paper-en` only when an English `.tex` project exists. Protect citations, references, labels, macros, math, numbers, units, dataset names, and model names. Recommended modules: compile -> bibliography -> format -> figures/tables/captions -> grammar/de-AI -> logic/abstract/title/venue adaptation.

Use `documents` for DOCX creation or revision and follow its render-and-verify requirement.

### L10 — independent re-review

Use the same independence controls as L3.

- `academic-paper-reviewer re-review` receives original and revised manuscripts, first-round reports, roadmap, response matrix, patch, and apply report. It labels each old issue `addressed`, `partial`, `unresolved`, or `made_worse` and also finds new issues.
- `nature-reviewer` performs a fresh high-standard review of the revised manuscript; it is not limited to old issues and must not receive Round-1 reports, the response matrix, or the other L10 outputs before it finishes.
- `paper-audit re-audit` compares resolved, persisting, regressed, and new issues, then runs `gate`.

G4 passes only with P0 = 0 and no open P1. A P1 may close as a validated limitation or evidence-based rejection, but it may not be averaged away by a favorable majority. The orchestrator synthesizes the routes; no single Route C gate signs G4 alone.

### L11 — final content and page gates

Start from the final candidate, not merely the previous issue list. Use a fresh isolated final-gate instance/context; never reuse the L10 Route C conclusion.

Content gate:

- final integrity from scratch;
- full bibliography and citation-context verification;
- statistics, originality, evidence, claim boundaries, and common AI research failure modes;
- `nature-data` for truthful data/code availability and FAIR/repository plan;
- all required declarations.
- frozen submission manifest covering artifact paths/hashes, limitations, and verified journal requirements.
- fresh reconciliation of the protected-fact propagation matrix and abbreviation, terminology, formula, figure/table, citation, and scanner-adjudication registries;
- source-level spelling, punctuation, spacing, cross-reference, tracked-change/comment, and style hygiene for the actual submission source.

Page gate:

- generate the submission DOCX/PDF;
- inspect every page at final size for cropping, overlap, blank/overflow pages, table splitting, figure clarity, fonts, equations, cross-references, headers, footers, and metadata;
- recheck every figure at its actual embedded physical size against the information-density scores and veto list; a standalone export PASS does not override an unreadable embedded figure;
- retain evidence of rendered-page inspection.

Record `G5_CONTENT` and `G5_PAGE` separately. Both must pass.

L11 is read-only. If LaTeX, language, content, or layout repair is needed, return to L9/L5/L2 according to cause, create and freeze a new version, and repeat every affected re-review/gate. If the target journal is pending, the content/page gates establish only general scientific and technical readiness.

### L12 — gated package handoff

At L11, assemble and freeze the submission manifest, keep clean/tracked/internal-review/frozen-source artifacts separate, pass both G5 gates, and obtain `SUBMISSION_AUTHORIZATION`. Transitioning to L12 records that the immutable package is ready for handoff. Any removal of internal notes or layout/content repair belongs at L9 and requires a new candidate; L12 performs no manuscript edits and does not itself authorize an external upload or email.

## Legal loops

```text
L1 FAIL -> L2 -> L1
L6 FAIL (analysis/evidence) -> L2 -> L1 -> L3/L4/L5 as required
L6 FAIL (localized prose) -> L5 -> L6
L7 PASS -> L9 for publication_track=chinese; L7 PASS -> L8 for sci-english/bilingual
L10 P0/evidence failure -> L2
L10 Major revision -> L5
L10 new P2/P3 -> L5, L8, or L9 by category; freeze a new candidate and run targeted re-review before G5
L11 content failure -> L2 or L5 according to cause
L11 English/LaTeX/page failure -> L9, freeze a new candidate, and repeat affected gate(s)
L11 terminology/abbreviation/cross-reference/mechanical failure -> L9, freeze a new candidate, and repeat affected gate(s)
```

Never skip a return gate after repairing its upstream evidence.

## Parallel and serial work

Allowed parallel work:

- the three L3/L10 reviewer routes on one frozen hash;
- statistics and bibliography verification when their inputs are independent;
- figure-caption checks and export-metadata checks after figure data are frozen.

Required serial order:

- evidence/results freeze before final figures;
- scientific freeze before SCI English rebuilding;
- for `chinese`, scientific/figure freeze before direct L9 cleanup; for `sci-english`/`bilingual`, L8 remains mandatory;
- English structure confirmation before sentence polishing;
- revision completion before re-review;
- re-review before final integrity;
- content and page gates before packaging.

Forbidden parallel work:

- recalculating results while another route freezes abstract numbers;
- reviewing a manuscript that is being edited;
- generating and approving a figure from changing temporary data;
- finalizing citation numbering while references are still changing.

## Version and artifact layout

Recommended versions:

| Version | Meaning |
|---|---|
| M00 | frozen source |
| M01 | evidence-corrected and G1-passing manuscript |
| M02 | scientifically revised and G3-passing Chinese manuscript |
| M03 | author-confirmed SCI English structure |
| M04 | re-review candidate |
| M05 | final submission artifact |

Recommended workflow directories:

```text
paper_workflow/
  00_source_frozen/
  01_integrity_gate/
  02_evidence_statistics/
  03_references/
  04_independent_reviews/
  05_revision_round_1/
  06_figures/
  07_sci_english/
  08_re_review/
  09_final_integrity/
  10_submission_package/
```

Create directories only when executing authorized work. Never bulk-delete this tree.

## Intensity profiles

### Quick

```text
L0 -> L1 -> targeted L2 if needed -> L1
-> L3 one targeted paper-audit review -> L4 author scope
-> L5 -> L6 -> conditional L7/L8/L9
-> L10 one targeted re-audit -> L11
```

Use only when evidence is already mature and the journal risk is modest. Do not waive P0 rules.

### Standard (default)

Run all L0-L12 stages with three independent review routes at L3 and L10.

### Strict

Add target-journal requirement verification, stronger external/held-out validation where scientifically warranted, full reference and data-availability work, reproducibility manifests, up to two full revision rounds, and a fresh final high-impact-journal review. Strict does not authorize fabricating unavailable experiments.
