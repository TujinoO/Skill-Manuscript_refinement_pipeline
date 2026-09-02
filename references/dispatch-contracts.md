# Downstream Skill dispatch contracts

Every dispatch is a bounded contract. The orchestrator must read the downstream Skill's `SKILL.md` before use because its current instructions take precedence over this routing summary.

## Contents

- [Universal dispatch packet](#universal-dispatch-packet)
- [Stage authorization matrix](#stage-authorization-matrix)
- [`academic-pipeline`](#academic-pipeline)
- [`documents` and `pdf`](#documents-and-pdf)
- [`paper-audit`](#paper-audit)
- [Bundled manuscript integrity scanner](#bundled-manuscript-integrity-scanner)
- [`nature-statistics`](#nature-statistics)
- [Reference workflow Skills](#reference-workflow-skills)
- [`academic-paper-reviewer`](#academic-paper-reviewer)
- [`nature-reviewer`](#nature-reviewer)
- [`academic-paper`](#academic-paper)
- [`research-figure-design`](#research-figure-design)
- [`nature-figure`](#nature-figure)
- [`scientific-visualization`](#scientific-visualization)
- [`nature-writing`](#nature-writing)
- [`nature-polishing`](#nature-polishing)
- [`latex-paper-en`](#latex-paper-en)
- [`nature-data`](#nature-data)
- [Output acceptance matrix](#output-acceptance-matrix)

## Universal dispatch packet

Provide these fields whenever applicable:

```yaml
dispatch_id: unique stable ID
pipeline_stage: L0-L12
role: producer | renderer | reviewer | gate | author
skill: installed-skill-name
skill_path: deterministically selected absolute SKILL.md path
mode: downstream-skill mode
input_version: M00-M05
input_path: absolute path
input_sha256: frozen hash
neutral_context_paths: []
allowed_write_paths: []
forbidden_inputs: []
issue_ids: []
target_journal: journal or TARGET_JOURNAL_PENDING
publication_track: chinese | sci-english | bilingual
positioning_contract: path or AUTHOR_INPUT_NEEDED
argument_contracts: paths or NOT_APPLICABLE
figure_density_contract: path or NOT_APPLICABLE
required_outputs: []
acceptance_checks: []
stop_conditions: []
```

Rules:

- Use absolute paths and exact versions.
- Lock the validated `skill_path` selected by `check_skill_dependencies.py`; do not switch between duplicate names mid-run.
- Give reviewers only neutral context; put other reviewers' reports in `forbidden_inputs` until independence ends.
- Restrict producers to approved issue IDs and output paths.
- A dispatch without required outputs or stop conditions is incomplete.
- Record the downstream Skill version/path in the dispatch log when available.
- Before work starts, register the exact Skill path/hash, downstream mode, fresh instance, frozen input, stage visit, write scope, acceptance checks, stop conditions, and every still-nonexistent output path with `pipeline_state.py dispatch`.
- Repeat `--write-scope` so its canonical path set exactly equals the `--output` set. The CLI rejects arbitrary look-alike Skill paths and any Skill/role not authorized for the current stage.
- With an open blocker, dispatch only author actions or explicitly `plan-only`/read-only reviewer or gate work. Do not use a producer role to bypass missing evidence.
- After work finishes, register each output with the same `dispatch_id`; never type a free-form producer/checker identity at artifact or gate time.
- Use role `renderer` only for immutable L11 `submission_pdf`/`submission_manifest` outputs. Use role `author` only for an explicit author decision, with Skill/instance `author`.
- Label prose-producing dispatches with `content`, `structure`, `expression`, or `compression`; do not hide multiple revision passes in one untraceable task.
- Attach the protected-fact, abbreviation, terminology, formula, figure/table, and citation registries whenever the stage can alter or judge their content.
- Treat bundled scanner output as candidate evidence. Require contextual adjudication and never use match counts as a gate decision.
- When figures are in scope, require `references/figure-information-density.md`, a strict build manifest, bundled package-validation report, and scored density/veto report in addition to ordinary visual QA.

## Stage authorization matrix

The state manager enforces these Skill/role combinations. `author/author` remains available only for an explicit checkpoint or author gate; artifact and gate rules still prevent it from producing scientific work.

| Stage | Authorized downstream Skill/role combinations |
|---|---|
| L0 | `academic-pipeline`: producer/gate; `documents`, `pdf`: reviewer |
| L1 | `paper-audit`: reviewer/gate; `nature-statistics`, `nature-ref-verifier`, `documents`, `pdf`: reviewer |
| L2 | `academic-pipeline`, `academic-paper`, `academic-search`, `bib-search-citation`: producer; `nature-statistics`, `nature-ref-verifier`: producer/reviewer; `nature-data`: producer/reviewer; `paper-audit`: reviewer/gate |
| L3 | `academic-paper-reviewer`, `nature-reviewer`, `paper-audit`: reviewer; `academic-pipeline`: gate |
| L4 | `academic-pipeline`: producer/gate |
| L5 | `academic-paper`: producer; `academic-pipeline`: gate; `paper-audit`: reviewer/gate |
| L6 | `nature-statistics`, `nature-ref-verifier`: producer/reviewer/gate; `paper-audit`: reviewer/gate; `academic-pipeline`: producer |
| L7 | `research-figure-design`, `nature-figure`: producer; `scientific-visualization`: reviewer/gate |
| L8 | `nature-writing`: producer; `paper-audit`: reviewer/gate; `nature-reviewer`: reviewer; `academic-pipeline`: gate |
| L9 | `nature-polishing`, `nature-writing`, `latex-paper-en`, `documents`: producer; `nature-data`: producer/reviewer; `paper-audit`: reviewer/gate |
| L10 | `academic-paper-reviewer`, `nature-reviewer`: reviewer/gate; `paper-audit`: reviewer; `academic-pipeline`: producer |
| L11 | `paper-audit`, `nature-ref-verifier`, `nature-data`: reviewer/gate; `academic-pipeline`: gate; `documents`, `pdf`: renderer/reviewer/gate; `latex-paper-en`: renderer |
| L12 | no dispatches; immutable handoff only |

This matrix prevents premature English rebuilding at L2, premature figure production before G3, producer work during L11, and any work after L12. It supplements rather than replaces gate, issue-count, blocker, evidence, and author-checkpoint checks.

## `academic-pipeline`

Role: orchestration support only.

Use for project entry classification, phase sequencing, handoff contracts, integrity checkpoints, revision-round control, and final pipeline synthesis.

Inputs:

- material inventory and existing state;
- target journal/positioning;
- positioning card, contribution dependency graph, section contracts, and paragraph-job map when the stage requires them;
- artifact and issue-ledger paths;
- completed gate reports.

Outputs:

- stage decision and rationale;
- handoff packet and missing-input list;
- checkpoint decision to request from the author;
- no manuscript prose.

Forbidden:

- acting as the only reviewer or final approver;
- bypassing an integrity gate;
- silently writing missing evidence.

## `documents` and `pdf`

Role: input extraction and delivery QA.

Use `documents` for DOCX reading/editing, tracked changes/comments when requested, field/cross-reference/style checks, and its mandatory render-and-verify workflow. Use `pdf` for extraction plus page rendering and visual inspection.

Inputs:

- exact source/destination path;
- clean versus tracked/redline requirement;
- approved manuscript content;
- journal page/layout requirements if verified.

Outputs:

- structurally valid artifact;
- rendered page images/PDF;
- page-by-page QA report;
- explicit boundary if controlled rendering is unavailable.
- source-structure and rendered-page results kept separate, including hidden revisions/comments, fields, caption attachment, formula/table pagination, and embedded-figure size.

Forbidden:

- treating extracted text as proof of page correctness;
- overwriting the frozen source;
- changing scientific claims during layout repair.

## `paper-audit`

Role: deterministic reviewer-style gate.

Modes by stage:

- L1: `gate`, optionally `deep-review`.
- L3: `deep-review` as independent Route C.
- L6: `quick-audit` or `gate` for regression.
- L10: `re-audit`, then `gate`.
- L11: fresh final `gate`.

Required inputs:

- frozen manuscript path/hash;
- target journal if known;
- for re-audit, previous report plus old/new versions and apply evidence.

Required outputs:

- PASS/FAIL or editorial readiness decision;
- exact quote/section/table/figure/formula anchors;
- severity and evidence for every issue;
- minimum repair and acceptance test;
- distinction between deterministic evidence and model judgment.
- adjudication of the bundled scanner findings against `manuscript-integrity-and-language.md`, including false positives, accepted usage, journal-rule items, and confirmed issues.

Forbidden:

- editing the manuscript;
- issuing PASS while a reproducible P0 remains;
- calling format-only extraction a full page gate.
- reusing the L10 Route C context, report, or conclusion as the L11 final gate.

## Bundled manuscript integrity scanner

Role: deterministic read-only evidence aid inside an authorized `paper-audit` or final-integrity dispatch; it is not a separate reviewer or gate.

Run:

```text
python <skill_root>/scripts/manuscript_integrity_scan.py <frozen-source> \
  --contract <optional-contract.json> --format json --output <new-report.json>
```

Inputs:

- exact frozen source path/hash;
- optional protected-fact, abbreviation, and terminology contract;
- matching extraction/render artifacts for DOCX/PDF when available.

Outputs:

- source hash, extraction method, and explicit boundaries;
- heuristic language/spacing/punctuation candidates;
- abbreviation first-occurrence inventory;
- generic and LaTeX cross-reference inventory;
- numeric-token inventory and deterministic contract violations;
- `CANDIDATES_FOUND` or `NO_HEURISTIC_CANDIDATES`, never PASS.

Required use:

- L1 baseline inventory;
- L6 post-scientific-revision comparison;
- L9 pre/post language and mechanical comparison;
- L11 fresh final source-level scan.

Forbidden:

- editing or auto-replacing the source;
- treating a regex hit as a confirmed error;
- treating zero hits or fewer hits as scientific, language, or submission PASS;
- using PDF extraction as page QA or DOCX OOXML text as field/render QA.

## `nature-statistics`

Role: statistical and experimental-design producer/auditor.

Use when sample size, experimental unit, grouping, repeated measures, p-values, confidence intervals, effect sizes, random seeds, model comparisons, uncertainty, or figure statistical annotations are present or questioned.

Required inputs:

- raw/sample-level or sufficient summary data;
- split/group hierarchy;
- outcome and predictor definitions;
- repeated-measure and technical-replicate structure;
- planned comparisons, baselines, ablations, seeds, and figure source data.

If sample-level data or split hierarchy are absent, switch explicitly to `plan-only audit`. In that bounded mode the Skill may define a proposed analysis contract and `AUTHOR_INPUT_NEEDED`, but it may not calculate, repair, or validate `n`, p-values, CI, effect sizes, or headline results.

Required outputs:

- statistical analysis plan;
- independent unit and repetition definitions;
- assumption checks and selected tests/models;
- effect-size and uncertainty requirements;
- multiplicity handling;
- manuscript/table/figure-caption reporting contract;
- `AUTHOR_INPUT_NEEDED` list.

Forbidden:

- inventing `n`, p-values, CI, software versions, or independence assumptions;
- treating image patches or repeated predictions as independent biological/geological samples without justification.

## Reference workflow Skills

### `nature-ref-verifier`

Use for item-by-item metadata verification of an existing reference list or `.bib`. Require multi-source comparison of author order, title, year, venue, volume/issue/pages, and DOI/arXiv identifiers. It verifies bibliographic identity, not whether the source semantically supports a claim.

### `academic-search`

Use only for a defined evidence gap, direct competitor search, or literature update. Use a broad lightweight pass, deduplicate by DOI/arXiv, then deeply inspect a small core set. Preserve legal-access boundaries. Author/source reading is required before adding claim support.

### `bib-search-citation`

Use for local BibTeX/BibLaTeX/Zotero-export discovery and citation-key generation. It is not an online literature-discovery or claim-verification tool.

Reference sequence:

```text
defined gap -> academic-search -> author/core reading
-> nature-ref-verifier -> local .bib -> bib-search-citation
-> final nature-ref-verifier audit
```

Forbidden for all routes: fabricated metadata, DOI, venue, page numbers, quotation, or semantic support.

## `academic-paper-reviewer`

Role: independent multi-persona peer review.

Modes:

- L3: `full`.
- L10: `re-review`.

L3 inputs:

- one frozen manuscript and neutral evidence inventory;
- journal/field context;
- no other review reports.

L3 outputs:

- distinct journal-fit, methodology, domain, cross-disciplinary, and devil's-advocate reports;
- editorial synthesis and prioritized roadmap;
- stable per-route issue IDs and evidence anchors.

L10 additionally receives:

- original and revised manuscripts;
- Round-1 reports/roadmap;
- response matrix;
- patch and deterministic apply report.

L10 must label old issues `addressed`, `partial`, `unresolved`, or `made_worse` and identify regressions/new issues.

Forbidden: manuscript edits or advance access to Route B/C reports.

## `nature-reviewer`

Role: independent high-impact-journal pressure test.

Inputs:

- same frozen manuscript/hash used by other routes;
- field and target-journal context;
- neutral evidence inventory;
- no other independent reports before completion.

Outputs:

- distinct reviewer perspectives;
- originality, importance, broad-interest, technical-reliability, evidence-boundary, and readability assessment;
- for each substantive concern: claim pointer, evidence pointer, and resolution test;
- cross-review synthesis after its own reviewers finish.

At L10, perform a fresh review rather than only checking the old issue list. Do not provide Round-1 reports, the master ledger, response matrix, or other L10 route outputs before this fresh route finishes.

Forbidden: editing, invented journal criteria, or softening a supported Critical issue for consensus.

## `academic-paper`

Role: author-side scientific revision producer.

Preferred mode: `revision` for an existing manuscript.

Required inputs:

- frozen pre-revision manuscript;
- author-approved issue IDs and master ledger;
- acceptance tests;
- frozen results ledger and statistical plan;
- target-journal positioning and author decisions.
- approved positioning, contribution dependency, section, and paragraph-job contracts;
- explicit revision pass (`content`, `structure`, `expression`, or `compression`).
- relevant registries and scanner/adjudication report for content, expression, or compression work.

Required outputs:

- revised manuscript at a new path/version;
- localized patch;
- deterministic apply report;
- issue response matrix;
- unresolved limitations and questions.
- pass-labelled patch and protected-fact/unchanged-scope report.

Forbidden:

- whole-document rewrite without `STRUCTURAL_REWRITE=CONFIRMED`;
- editing unapproved regions opportunistically;
- fabricating a result, citation, mechanism, or experiment;
- signing off its own revision.
- applying global spacing/punctuation/term replacement without exclusions and an apply report.

## `research-figure-design`

Role: semantic-graph-first architecture/workflow/research-route/experiment-logic, comparison-geometry, mixed-visual/mixed-modality assembly, and editable-PPTX producer after G3.

Use for:

- architecture, framework, pipeline, workflow, research-roadmap, experiment-logic, and method-overview diagrams;
- qualitative/map comparison storyboards and locked comparison geometry;
- mixed-modality figure assembly after quantitative subpanels are frozen;
- editable PowerPoint with independently replaceable rasters and native logic;
- visually substantial grant/defense frameworks that distribute multiple real-scene, data-texture, action, output, and bounded schematic picture objects across the scientific path;
- raster-use ledgers, PowerPoint-native render QA, and PPTX failure isolation.

Required inputs:

- frozen manuscript, Figure Contract, evidence inventory, source paths/hashes, and claim IDs;
- source class for every visual unit: measured, source-derived, author-verified conceptual, generated concept, simulated, or layout-placeholder;
- frozen quantitative plots from `nature-figure` for mixed figures;
- final physical size and requested editable/export format;
- comparison fields that must remain locked;
- the formal/prototype policy and build-manifest schema in `figure-information-density.md`.
- for logic-heavy figures, a one-sentence claim plus implementation/evidence inventory sufficient to build typed node, edge, lane, boundary, truth-visibility, and branch registries.
- for mixed-visual logic figures, `logic-framework-mixed-visual-composition.md` plus a visual-object plan specifying scientific job, intended subject, source/evidence class, visible disclosure, target frame, object name, crop, and replacement state for every proposed picture.

Required outputs:

- current-visit Figure Contract and strict JSON `figure_build_manifest`;
- for logic-heavy figures, strict semantic-graph contract, validator report, path-reconstruction record, boundary/truth-visibility audit, branch-closure audit, and icon provenance ledger;
- editable source; PPTX only when appropriate or requested;
- formal `figure_export` bundle with independent raster states and retained quantitative plot sources;
- comparison-geometry record and raster/source ledger;
- for mixed-visual logic figures, target/actual picture count and picture-area fraction, major-region image coverage, asset-type mix, stable picture-object inventory, visible-disclosure audit, and representative replacement test;
- for PPTX, deck SHA-256 bound to current PowerPoint overview/high-resolution renders, semantic crop files/coverage, text/arrow/equation/raster inventories, export status, independent-render status, and zero unresolved visual issues;
- caption/legend text, assumptions, and source/replacement boundaries.

Forbidden:

- calculating or redrawing quantitative values when `nature-figure` owns the plot;
- converting simulated, layout-placeholder, or AI-generated result-like content into formal evidence;
- counting conceptual/generated assets toward empirical information density;
- relying on speaker notes to legitimize a prototype;
- forcing PPTX when another editable format was explicitly requested;
- self-approving the figure.
- starting polished layout before the semantic graph validates, or allowing a reference/truth edge to enter a declared blind-inference boundary.
- flattening the whole figure, a complete stage, or picture-plus-logic unit when editable delivery is requested;
- using one token photograph where several legitimate picture-bearing stages exist, or meeting a richness target with repeated, decorative, fragmented, untraceable, or unreadably small assets.

## `nature-figure`

Role: reproducible quantitative/statistical plot producer after G3; it may also be the sole producer for non-PPTX data figures.

Required inputs:

- frozen source data and transformations;
- statistical reporting contract;
- one Figure Contract per figure group;
- the extended contract and scoring/veto rules in `figure-information-density.md`;
- journal size/export requirements if verified.

Required outputs:

- reproducible Python/R source;
- source-data table;
- SVG/PDF plus required PNG/TIFF;
- captions/statistical annotations;
- provenance manifest containing data hash, code, environment, and export settings.
- declared hero panel, evidence dimensions, cross-panel links, missing/failure behavior, and a final-size preview for audit.
- current-visit Figure Contract and strict JSON `figure_build_manifest` classifying every source/output and binding their hashes.

Forbidden:

- hand-adjusting values or hiding missing/negative results;
- generating a final figure from changing data;
- increasing apparent complexity with tiny text, decoration, repeated legends, or untraceable thumbnails;
- producing an empty flowchart with concept nouns/arrows but no objects, variables, transformations, states, quantities, branches, or verifiable outputs;
- producing simulated/layout-placeholder results for a formal candidate or counting generated concepts as evidence;
- silently becoming the editable-PPTX assembler when `research-figure-design` owns that declared role;
- being the sole figure approver.

## `scientific-visualization`

Role: independent figure auditor.

Inputs:

- final-size figure exports;
- Figure Contract, source-data schema, caption, and statistics contract;
- strict `figure_build_manifest`, source/raster ledger, comparison-geometry record, and producer identity/hash;
- for PPTX, exact deck plus hash-bound PowerPoint renders, semantic crops, and text/arrow/equation/raster inventories;
- for logic-heavy figures, semantic-graph contract/report, node/edge/lane/boundary registry, path-reconstruction test, branch-closure and truth-visibility audit, icon provenance, and logic-density score;
- for mixed-visual logic figures, `logic-framework-mixed-visual-composition.md`, the visual-object/richness record, source/job/evidence/disclosure ledger, target/actual count and area coverage, exact-deck picture-object inventory, and replacement-test result;
- the extended information-density contract and declared final physical size;
- producer script only for traceability, not for aesthetic deference.

Outputs:

- truthful-encoding and missing-data assessment;
- scale, uncertainty, `n`, labels, units, color, contrast, accessibility, size, DPI, font, and export QA;
- actionable findings and PASS/FAIL with boundaries.
- seven component scores, total score, explicit veto list, and separate truthfulness/readability/density decisions.
- for mixed-visual logic figures, a separate fullness/editability decision covering distributed image anchors, asset-type variety, unique scientific jobs, visible evidence boundaries, final-size picture readability, independent replaceability, and absence of count inflation.
- a machine-readable `figure_package_validation` report produced by the bundled validator and bound to the registered build manifest.

Before review, run `scripts/figure_package_validate.py` on each build manifest. Register only a PASS report with `l7_eligible=true`; the script result does not replace scientific/visual judgment.

Forbidden: changing the figure during review, treating automated checks as proof of scientific truth, passing a prototype-only package, accepting simulated/layout-placeholder leakage, counting conceptual/generated assets as empirical density, accepting flattened mixed-visual PPTX as editable, rewarding repeated/tiny pictures as richness, or passing a polished but hollow figure. L7 requires at least 18/21 and no veto.

## `nature-writing`

Role: SCI English argument-structure producer after G3.

Required inputs:

- frozen M02 Chinese scientific manuscript;
- terminology ledger and claim-evidence map;
- positioning card, contribution dependency graph, section contracts, and paragraph jobs;
- figures/tables and verified citations;
- paper type and target journal if known.

Two-step output:

1. one-sentence contribution, section outline, paragraph jobs, claim-evidence-boundary map, assumptions, and English terminology ledger;
2. only after `ENGLISH_STRUCTURE=CONFIRMED`, complete English structure/draft.

Forbidden: sentence-order translation, adding data/mechanisms/citations, increasing causal or universal strength, or hiding `[Evidence needed]`.

## `nature-polishing`

Role: language producer after English structure confirmation.

Use only for `sci-english` or the English branch of `bilingual`. A `chinese` track performs its approved Chinese expression pass at L5 and uses L9 for protected-fact, terminology, mechanical, document, and page cleanup.

Inputs:

- confirmed English section;
- protected facts: numbers, units, terminology, models/datasets, citations, causal strength, limitations;
- paper type, section job, and target-journal tone.

Outputs:

- polished section;
- revision notes;
- semantic change/risk list;
- unresolved content gaps.
- paragraph-job/reader-burden regression and a list of any meaning-sensitive edits requiring author review.

Forbidden: using fluent language to cover evidence gaps or changing scientific meaning.

## `latex-paper-en`

Role: English LaTeX project maintenance, not initial translation.

Use only when a real `.tex` project exists. Protect `\cite{}`, `\ref{}`, `\label{}`, custom macros, math environments, numeric literals, units, model names, and dataset names. Require compilation and bibliography verification after changes.

Freeze the complete source tree and its per-file/tree hash, not only `main.tex`. At L11 this Skill may diagnose compile/format failures but must not edit inside the gate; return to L9 for repair and create a new frozen candidate.

Forbidden: use on a Word-only draft, silent venue-template substitution, or semantic changes hidden as grammar repair.

## `nature-data`

Role: final data/code availability producer/auditor.

Inputs:

- actual datasets/code/artifacts;
- repository status and real identifiers;
- access, privacy, licensing, embargo, and ethics constraints.

Outputs:

- dataset-to-location map;
- truthful Data/Code Availability statements;
- dataset citations and FAIR checklist;
- pending repository actions.

Forbidden: invented DOI/accession/repository/license/access condition.

## Output acceptance matrix

| Output | Minimum acceptance evidence |
|---|---|
| Review report | frozen input hash, exact anchors, severity, evidence, repair, acceptance test |
| Integrity scan/adjudication | source hash, extraction boundary, raw candidates, contextual verdict per class, registry links, no inferred PASS |
| Positioning/argument contracts | problem/gap/contribution/scope card, contribution dependency graph, section and paragraph jobs, author decisions |
| Revision | new file, pass-labelled issue-ID patch, apply report, response matrix, protected-fact and unchanged-scope statement |
| Statistical plan | unit/repeat definitions, tests/model, uncertainty/effect size, assumptions, missing inputs |
| Reference report | per-entry status and source evidence; semantic-support boundary stated |
| Figure | extended Figure Contract, strict build manifest, eligible data/code/hash, final exports, package-validation PASS, 7-dimension score >=18/21, no veto, independent truth/readability QA; PPTX also needs hash-bound PowerPoint render/crop/inventory evidence |
| English rewrite | terminology, positioning and claim map, paragraph jobs, protected-fact/reader-burden regression, author structure approval |
| DOCX/PDF/Markdown/LaTeX/text | format-appropriate source validation; rendered-page evidence whenever layout exists; explicit limitations for plain text/PDF-only extraction |
| Gate | explicit PASS/FAIL, blockers, scope/boundaries, input version/hash |

If a downstream result does not satisfy its contract, do not advance the state. Request correction from that route or record a blocker.
