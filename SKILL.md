---
name: manuscript-refinement-pipeline
description: "Orchestrate reproducible, gated improvement of an existing academic manuscript: freeze versions; define positioning, argument, paragraph, formula, terminology, and figure contracts; audit evidence, statistics, references, consistency, and language; dispatch independent reviewers; apply traceable revisions; build high-information-density quantitative figures and semantic-graph-first architecture, framework, workflow, research-route, and experiment-logic figures; conditionally rebuild SCI English; and run source and rendered-page gates. Use for comprehensive manuscript audit, revision, rebuttal, Chinese-core or SCI pre-submission checks, paragraph polishing or de-AI review, formula/section and terminology/abbreviation consistency, figure optimization or combination, reviewer critique, submission readiness, and plan/resume/status on DOCX, PDF, Markdown, LaTeX, or text. Do not use for an isolated sentence edit or to invent evidence."
---

# Manuscript Refinement Pipeline

Pipeline version: `1.4.0`

## Purpose

Act as the orchestration layer for an evidence-first manuscript production line. Dispatch installed specialist Skills, preserve reviewer independence, enforce gates, and maintain a reproducible state and issue ledger.

Do not replace downstream Skills with generic writing or reviewing. Do not become the sole author, reviewer, and final approver of the same artifact.

## Non-negotiable rules

1. Rank priorities as: factual correctness > evidence sufficiency > method/statistical validity > argument clarity > truthful figures > English fluency > formatting.
2. Freeze and identify the exact manuscript version before any audit. All reviewers in one round inspect the same frozen version.
3. Keep reviewers read-only. A reviewer produces findings and acceptance tests, never edits the manuscript it reviews.
4. Treat any reproducible `P0/Critical` finding as a one-vote blocker. Never average it away in a majority vote.
5. Use one frozen results ledger as the source for numbers in text, tables, figures, abstract, and conclusion.
6. Do not start full SCI English rebuilding until scientific claims, evidence, terminology, and numerical results pass `G3`.
7. Do not generate final figures until data definitions and statistics pass `G3`.
8. Apply local, issue-ID-based patches by default. Pause for author approval before a structural rewrite or scope expansion.
9. Keep the content gate and rendered-page gate separate. Text extraction is not page-level visual QA.
10. Preserve originals and existing user files. Never bulk-delete files or directories, and never overwrite the frozen source.
11. Mark missing evidence as `AUTHOR_INPUT_NEEDED` or `[Evidence needed]`; never invent data, citations, experiments, identifiers, software versions, or journal requirements.
12. Freeze a positioning card, contribution dependency graph, section contracts, and paragraph jobs before broad prose rewriting. Revise in separate content -> structure -> expression -> compression passes.
13. Treat every figure as a visual argument. High effective information density comes from independent evidence, variables, states, quantities, uncertainty, and cross-panel linkage—not tiny text, decorative icons, or empty flowcharts.
14. Treat formula, abbreviation, terminology, figure/table, citation, and protected-fact registries as gate evidence. A formula must serve its subsection and have definitions, assumptions, downstream use, and implementation parity.
15. Run deterministic text scanning only as a candidate generator. Never turn a regex match into an error, auto-replace the source, or infer PASS from zero matches.
16. Verify both the source/structure surface and rendered/page surface for DOCX, PDF, Markdown, and LaTeX deliverables. A clean compile or extracted text is not page QA.
17. Keep scientific revision, paragraph polishing/de-AI review, mechanical cleanup, and page formatting as separately traceable passes. Every language edit protects facts, terminology, citations, equations, claim strength, scope, and limitations.
18. Route L7 by figure semantics: use `research-figure-design` for architecture/workflow logic, editable PPTX, comparison geometry, mixed-modality assembly, and raster ledgers; use `nature-figure` for reproducible quantitative plotting; keep `scientific-visualization` as the independent auditor/gate.
19. Treat `simulated`, `layout-placeholder`, and AI-generated result-like content as prototype-only. Such content cannot support a claim, count toward 18/21, register as a formal figure export, or pass L7 even when labeled in notes. Generated concepts may serve only a bounded non-evidence schematic role under author verification and disclosure.
20. For PPTX, bind the exact deck hash to current PowerPoint-rendered overview/full-slide images, semantic crop coverage, text/arrow/equation/raster inventories, export status, and unresolved-issue count. PowerPoint rendering is the delivery authority; OOXML/COM object presence is not visibility evidence.
21. For architecture, framework, workflow, research-route, and experiment-logic figures, require a validated semantic graph before layout. Register typed nodes, edges, lanes, boundaries, branch conditions, ports, the dominant path, truth/reference visibility, icon provenance, and logic QA; a polished page cannot pass when causality or boundary integrity fails.
22. For logic-heavy figures with real-world, data, process, or validation contexts, plan a visually substantial mixed-visual layer rather than one token image: keep each real-scene/data-texture/schematic asset as an independent replaceable picture object while native text, arrows, frames, ports, captions, and disclosure labels carry logic. Use the bounded count/coverage heuristics in `logic-framework-mixed-visual-composition.md`, require one scientific job and provenance per picture, and never flatten the whole figure or meet a count with repeated, decorative, or unreadably small images.

## Determine operating mode

Infer the smallest mode that satisfies the request. State the selected mode and intensity before substantive work.

| Mode | Use when | Behavior |
|---|---|---|
| `plan` | The user wants a workflow, estimate, or dispatch design | Inspect inputs and produce a stage plan; do not modify the manuscript |
| `execute` | The user asks to improve, review, translate, or prepare the manuscript | Run eligible stages until a gate, checkpoint, blocker, or requested stopping point |
| `resume` | A prior state file and artifacts exist | Validate state and frozen hashes, then continue from the recorded stage |
| `status` | The user asks what is complete or blocked | Read-only status, blockers, missing dependencies, and next action |
| `audit-only` | The user wants reviewer reports without manuscript edits | Run L0/L1 and eligible L3/L4 review synthesis, then stop |

Select an intensity:

- `quick`: deterministic gate, targeted evidence repair, one author-side revision route, and final re-audit.
- `standard`: default; three independent review routes, regression checks, figure QA, SCI rebuilding, re-review, and final gates.
- `strict`: standard plus stronger validation, literature/data-availability work, at most two complete revision rounds, and target-journal-specific submission checks.

If the request is ambiguous but clearly authorizes manuscript improvement, use `execute + standard` and stop at mandatory author checkpoints. If it only asks for design, use `plan + standard`.

Select and record a publication track at L0:

- `chinese`: Chinese-journal manuscript; skip SCI-English rebuilding and route L7 directly to Chinese cleanup/formatting at L9.
- `sci-english`: rebuild the confirmed scientific argument in English at L8, then polish at L9.
- `bilingual`: preserve a gated Chinese scientific version and build the English version through L8-L9.

Default to `sci-english` only when the request explicitly targets an English/SCI submission. Otherwise infer the track from the requested deliverable and record uncertainty as `AUTHOR_INPUT_NEEDED`; do not run English rewriting merely because the source is Chinese.

## Initialize or resume safely

Resolve the directory containing this `SKILL.md` as `<skill_root>`.

1. Read `references/workflow.md`, `references/dispatch-contracts.md`, and `references/gates-and-recovery.md`.
2. Check installed dependencies before dispatch:

   ```text
   python <skill_root>/scripts/check_skill_dependencies.py --profile standard --json
   ```

   Use `audit-only`, `quick`, `standard`, or `strict` to match the chosen mode/intensity. Save the selected-path output in the project manifest so duplicate Skill names always resolve to the same validated `SKILL.md`. Do not silently simulate a missing specialist Skill; report the missing dependency and use only an explicitly approved fallback.

3. Look for `pipeline_state.json` in the workflow directory.
   - If it exists, run `validate`, then `verify-artifacts`, and use `resume` semantics.
   - If it does not exist and work is authorized, initialize it without overwriting anything:

   ```text
   python <skill_root>/scripts/pipeline_state.py init --state <workflow_dir>/pipeline_state.json --project-id <id> --source <manuscript-or-complete-latex-directory> --mode <mode> --intensity <intensity> --publication-track <chinese|sci-english|bilingual>
   ```

   For a verified late-stage project with no existing state, use guarded adoption rather than replaying completed work:

   ```text
   python <skill_root>/scripts/pipeline_state.py init --state <state> --project-id <id> --source <M04-file-or-complete-latex-directory> --mode execute --intensity standard --entry-stage L10 --manuscript-version M04 --provenance-manifest <upstream-artifact-and-gate-manifest>
   ```

   Inspect the manifest and hashes, then obtain the author's `LATE_ENTRY_PROVENANCE` confirmation before dispatch or transition. For LaTeX, freeze the complete source directory (`main.tex`, all `\input` files, `.bib`, figures, class/style files), not only `main.tex`; keep `pipeline_state.json` outside that frozen directory.

4. Keep a single orchestrator as the only writer of `pipeline_state.json`. The script uses a transaction lock and unique temporary files; review agents may read state but must not update it.
5. Before each downstream call, register a dispatch that locks the selected Skill path/hash, fresh instance ID, current stage visit, frozen manuscript path/hash, and all output paths:

   ```text
   python <skill_root>/scripts/pipeline_state.py dispatch --state <state> \
     --id <dispatch-id> --role <producer|renderer|reviewer|gate|author> \
     --skill <exact-frontmatter-name> --skill-path <selected-SKILL.md> \
     --instance-id <fresh-id> --task-mode <exact-downstream-mode> \
     --output <new-output-path> --write-scope <same-new-output-path> \
     --acceptance-check <observable-check> --stop-condition <fail-closed-condition>
   ```

   Repeat output/scope/check/stop arguments as needed. Omit `--skill-path` only for the author dispatch. The state manager rejects arbitrary look-alike `SKILL.md` files, stage/role-incompatible Skills, mutating work while blockers are open, and all late-entry dispatches before author provenance confirmation. After the downstream Skill finishes, register its frozen artifact with the same `--dispatch-id`. Never accept a free-form producer/checker string at artifact or gate time.
6. Compute P0-P3 counts only from a candidate-bound authoritative JSON/CSV issue ledger. Register that ledger and all closure evidence as frozen current-version artifacts first. A closed P0/P1 also requires frozen independent-recheck evidence.
7. Require structured JSON gate reports. Gate records must bind the current stage visit, version, manuscript hash, ledger hash, checker Skill path/hash/instance/dispatch, evidence hashes, scope, and report hash.
8. Verify frozen hashes before every review round and after resuming. A changed hash creates a blocker and a new version; it never inherits old gates.
9. At L1, L6, L9, and L11, run the bundled scanner inside the relevant read-only audit dispatch and preserve its report or digest as audit evidence:

   ```text
   python <skill_root>/scripts/manuscript_integrity_scan.py <frozen-source> --contract <optional-ledger-contract.json> --format json --output <new-report.json>
   ```

   For DOCX and PDF, this scan supplements rather than replaces `documents`/`pdf` extraction and full rendering. Read `references/manuscript-integrity-and-language.md` before interpreting or applying any scanner finding.

Read `references/state-schema.md` for commands and field definitions.

## Route the entry stage

Do not restart completed stages merely because this Skill was invoked again.

| Available material | Entry behavior |
|---|---|
| No manuscript or research evidence | Stop; request evidence or route to a research/planning workflow |
| Existing Chinese/English draft, no audit | Start at L0, then L1 |
| Draft plus unresolved deterministic blockers | Enter L2, then return to L1 |
| Frozen evidence-corrected draft | Enter L3 |
| Review reports but no approved master ledger | Enter L4 |
| Approved issue ledger and frozen evidence | Enter L5 |
| Revised manuscript plus response matrix | Enter L6 or L10 according to recorded gates |
| Scientifically frozen Chinese manuscript | Enter L7, then L8 for `sci-english`/`bilingual`, or L9 for `chinese` |
| Confirmed English structure or an existing English `.tex` project | Enter L9 |
| Submission candidate with completed re-review | Enter L11 |

## Execute the state machine

Use this fixed order and the transitions in `references/workflow.md`:

```text
L0 initialize/freeze + positioning/argument/integrity contracts
-> L1 deterministic integrity + consistency/cleanliness candidate gate
-> L2 evidence/statistics/formula/reference repair (loop to L1 as needed)
-> L3 independent multi-route review
-> L4 synthesis + argument map + author scope checkpoint
-> L5 pass-separated, patch-based Chinese scientific revision
-> L6 evidence/numerical/argument/formula/terminology regression
-> L7 semantic figure routing + evidence-bound production/assembly + information-density gate + independent figure QA
-> L8 SCI English argument rebuilding from confirmed contracts [sci-english/bilingual only]
-> L9 track-appropriate language polish + integrity/reader-burden/semantic regression + Word/LaTeX formatting
-> L10 independent re-review
-> L11 final integrity + separate content/page gates
-> L12 immutable package handoff
```

At each stage:

1. Verify the current frozen input and its hash.
2. Load only the stage-relevant reference files named below.
3. Read the selected downstream Skill's own `SKILL.md` completely before invoking it, then obey its requirements.
4. Build a dispatch packet using `references/dispatch-contracts.md` and the matching template in `references/prompt-templates.md`.
5. Run the specialist Skill within its allowed write scope.
6. Validate required outputs; reject reports without evidence anchors or revision outputs without an apply report.
7. Merge findings into the master issue ledger according to `references/issue-ledger-schema.md`.
8. Record artifacts, gate decisions, issue counts, and transitions with `scripts/pipeline_state.py`.
9. Stop at a blocker or mandatory author checkpoint. Otherwise continue until the requested target stage.

At L7, classify every figure as architecture/workflow/research-route/experiment-logic, quantitative, qualitative/map, or mixed before dispatch. Require a frozen `figure_contract`, strict JSON `figure_build_manifest`, formal `figure_export`, bundled-validator `figure_package_validation`, and independent `figure_qa`. For every logic-heavy figure, additionally require a semantic-graph contract, a current validator report, and `logic_qa` evidence in the build manifest. Run:

```text
python <skill_root>/scripts/figure_package_validate.py <figure-build-manifest.json> --output <new-validation-report.json>
```

The independent `scientific-visualization` dispatch owns the validation report and QA artifact. A prototype-only or failed manifest cannot be promoted to formal evidence by the gate report.

For grant/defense logic figures or any framework whose real scenes, data textures, instruments, actions, outputs, or conceptual mechanisms materially improve comprehension, load `references/logic-framework-mixed-visual-composition.md`. Require a `visual_object_plan` and `mixed_visual_richness` record, visible evidence-boundary labels where ambiguity is possible, exact-deck picture-object inventory, representative replacement test, and render QA. The recommended 6-12 picture-object and 25%-40% image-area ranges are planning heuristics for dense 16:9 grant/defense canvases, not universal publication requirements or empirical-density credit.

## Preserve independent review

At L3 and L10, use separate bounded reviewer agents when collaboration is available:

- Route A: `academic-paper-reviewer` (`full` at L3, `re-review` at L10).
- Route B: `nature-reviewer` (fresh high-impact-journal pressure test).
- Route C: `paper-audit` (`deep-review` at L3, `re-audit` plus `gate` at L10).

Give every route the same frozen manuscript and the same neutral evidence inventory. Do not give one route another route's report before it finishes. Each route writes to its own report path and never edits the manuscript. After all routes finish, the orchestrator alone deduplicates and adjudicates findings at L4.

If separate agents are unavailable, run the routes sequentially with fresh contexts where the environment supports them and separate files; do not load earlier reports while producing a later report. If true context isolation is unavailable, label the result `reduced-independence fallback`, lower confidence, and do not claim a complete three-party independent review.

## Dispatch ownership

Use downstream Skills only for their defined role:

| Work product | Producer | Independent checker/gate |
|---|---|---|
| Positioning/storyline/paragraph contracts | orchestrator + author decisions | independent review + `paper-audit` |
| Evidence/statistical plan | `nature-statistics` + author data | methodology review + final integrity |
| Reference candidates/library | `academic-search` + author selection | `nature-ref-verifier` |
| Chinese scientific revision | `academic-paper` revision | reviewer re-review + `paper-audit` |
| SCI English argument structure | `nature-writing` | `nature-reviewer` + `paper-audit` |
| English language polish | `nature-polishing` | semantic regression + `paper-audit` |
| Chinese paragraph polish/de-AI revision | `academic-paper` expression pass | protected-fact/terminology regression + `paper-audit` |
| Deterministic manuscript candidate scan | `paper-audit` dispatch using bundled `manuscript_integrity_scan.py` | contextual adjudication; source/render QA |
| Architecture/framework/workflow/research-route/experiment-logic/editable PPTX and mixed assembly | `research-figure-design` | `scientific-visualization` + page QA |
| Quantitative/statistical plots | `nature-figure` | `scientific-visualization` + page QA |
| Mixed figure quantitative subpanels | `nature-figure`, then `research-figure-design` as declared primary assembler | `scientific-visualization` + page QA |
| English LaTeX project | `latex-paper-en` | compile/bibliography checks + final gate |
| Data Availability | `nature-data` + author facts | final integrity + journal requirements |
| DOCX/PDF | `documents` / `pdf` | full rendered-page inspection |

`academic-pipeline` may coordinate state and handoffs but must not sign off its own scientific claims. See `references/dispatch-contracts.md` for exact inputs, outputs, and prohibitions.

## Required reference loading

- Always: `workflow.md`, `dispatch-contracts.md`, `gates-and-recovery.md`.
- L0, resume, or state errors: `state-schema.md`.
- L1-L6, L10-L11: `issue-ledger-schema.md`.
- L0, L4-L6, L8-L9, L11: `writing-and-argument-contracts.md`.
- L0-L1, L5-L6, L9, L11: `manuscript-integrity-and-language.md`.
- L0, L4-L7, L11 whenever figures are in scope: `figure-information-density.md`.
- L4-L7 and L11 for grant/defense or logic-heavy figures using real-scene, data-texture, process, output, or schematic picture assets: `logic-framework-mixed-visual-composition.md`.
- Before dispatching a downstream Skill: the relevant section of `prompt-templates.md`.
- When selecting a mode or explaining behavior: `example-scenarios.md`.

Do not load every reference merely because it exists.

## Mandatory stop points

Pause before any action that would infer missing facts, mutate scientific content, or cross a gate when:

- required evidence, data, split manifests, formulas, or provenance are missing;
- a new `P0/Critical` issue appears;
- a structural rewrite, new experiment, scope expansion, or change of target journal is proposed;
- the author must adjudicate conflicting review recommendations;
- the English argument map is ready for confirmation;
- final submission authorization is required.

L0 inventory and a bounded read-only L1 audit may continue in order to identify missing evidence precisely. `nature-statistics` may produce a plan-only audit and `AUTHOR_INPUT_NEEDED` list without data, but it may not calculate, repair, or validate results until adequate data exist.

Do not call a normal scientific limitation a technical pipeline failure. Record it as `limitation` with an honest claim downgrade when additional evidence cannot be obtained.

## Completion contract

Claim completion only after all requested stages are complete and their gates pass. A full L12 handoff includes, as applicable:

- frozen source and version/hash manifest;
- master issue ledger and response matrix;
- protected-fact propagation matrix; abbreviation, terminology, formula, figure/table, and citation registries; adjudicated deterministic-scan reports;
- revised Chinese scientific manuscript;
- SCI English manuscript and terminology ledger when the publication track requires them;
- statistical plan and reference verification report;
- positioning card, contribution dependency graph, section/paragraph contracts, and reader-burden regression;
- extended figure contracts, source data, scripts, strict build manifests, package-validation reports, comparison-geometry records, vector/raster exports, information-density scores, veto audit, and independent figure QA; for mixed-visual logic PPTX, also the visual-object plan, richness/coverage record, raster ledger, visible-disclosure policy, replacement test, and exact-deck picture inventory; for PPTX, editable source plus hash-bound PowerPoint renders/crops/inventories;
- clean DOCX or LaTeX source, rendered PDF, and page-QA report;
- final content gate, final page gate, remaining limitations, and submission manifest.

At L11, use a fresh isolated `paper-audit` instance/context and do not reuse the L10 Route C conclusion. L11 is manuscript-read-only: it may render/register the frozen PDF, page QA, final audit reports, ledger, and submission manifest, but any content, LaTeX, or layout edit returns to L9/L5/L2, creates a new version, and repeats affected reviews/gates. Enter L12 only after both G5 gates and author `SUBMISSION_AUTHORIZATION` are current.

Report what passed, what remains blocked, the exact current stage/gate, and the single safest next action. If `TARGET_JOURNAL_PENDING`, report only general scientific/technical readiness—not journal-specific submission readiness. Never describe a partial local edit as a submission-ready paper.
