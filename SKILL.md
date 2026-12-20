---
name: manuscript-refinement-pipeline
description: "Improve existing academic manuscripts through scoped planning, section revision, evidence and citation audits, figures, language work, or a complete gated submission workflow. Use for manuscript audit/revision, chapter-specific improvement, figure/caption work, and plan/resume/status across DOCX, PDF, Markdown, LaTeX or Typst. Choose the smallest complete task; do not invoke a full pipeline for an isolated sentence edit or invent research evidence."
---

# Manuscript Refinement Pipeline

Pipeline version: `2.11.0`. Module interface: `1.0`. Existing manuscript state schema: `1.3`.

## Scope and ownership

Act as the single coordinator. Separate **workflow stage**, **capability module**, and **manuscript section**. Start with [references/routing.md](references/routing.md), select the smallest scope that completely satisfies the request, and state the chosen scope briefly. Do not start academic-pipeline's separate state machine; its identity remains only for historical-state compatibility.

- `plan` / `status`: read what is needed; do not require production dependencies or initialize manuscript state.
- `section_task`, `figure_task`, `reference_task`, `audit_task`: use the relevant module and its own completion contract. No synthetic manuscript gates.
- `full_pipeline`: use real L0–L12 state and the [workflow](references/workflow.md). Standard is the default only for a full manuscript workflow; quick and strict adjust review breadth, not truthfulness.

## Essential invariants

1. Preserve originals, frozen sources, existing user changes and audit records. No bulk deletion. Produce new versions within authorized scope.
2. Facts and evidence outrank fluency and formatting. Never invent results, citations, experiments, formulas, identifiers or journal requirements. Identify the specific missing input and continue independent authorized work.
3. Freeze the exact materials under review. Independent reviewers inspect the same version, remain read-only, and do not see other routes' conclusions before finishing. Do not claim independence from filenames or instance IDs alone.
4. A reproducible core-integrity P0 blocks affected scientific advancement; a majority vote cannot erase it. Use one authoritative results source for numbers propagated into text, figures and tables.
5. Keep scientific acceptance, structural checks and actual render/page checks separate. Regex findings are candidates, not automatic errors; zero matches, a compile or a hash check is not scientific/visual PASS.
6. In a full pipeline, G3 precedes final empirical figures and broad SCI argument rewriting. Bounded wording/figure tasks complete within their actual evidence scope without pretending G3 exists.
7. Protect facts, terminology, citations, equations, scope, claim strength and limitations during language changes. Choose the needed content/structure/expression/compression passes; do not manufacture separate passes for trivial edits.
8. Reuse the user's explicit authorization while scope is unchanged. Read [authorization policy](references/policies/authorization.md) for new scientific decisions, persistent scope records and external submission. A version increment is not itself a reason to ask the same permission again.

## Module interfaces and progressive loading

The [module registry](references/module-registry.json) owns capability IDs, inputs, outputs, versions, adapter options and affected-module relationships. The [request/result interface](references/module-interface.md) defines shared envelopes and validation. Read only selected module cards and relevant section contracts.

```text
python <skill_root>/scripts/module_contracts.py list
python <skill_root>/scripts/module_contracts.py plan --scope section_task --module language --section title-abstract
python <skill_root>/scripts/module_contracts.py validate-request <request.json>
python <skill_root>/scripts/module_contracts.py validate-result <result.json> --request <request.json>
```

For writing, use the selected chapter contract and [natural academic prose](references/writing-natural-prose.md): concrete observations, stable terms and bounded interpretation. When the request concerns defensive phrasing or AI-like filler, load the [writing quality stack](references/writing-quality-stack.md) and select only the needed adapters. Full paper/figure briefs can use [production guidance](references/paper-figure-production-brief.md) for analysis, main/supplement figures and bilingual alignment; figure counts, tool packages and model changes are task-specific choices.

For substantive Discussion work, use the [Discussion section contract](references/sections/discussion.md) and its [topic-and-argument guide](references/discussion-writing.md). Organize themes around the central scientific question and evidence; honor an author-requested theme approval point without adding one to already authorized rewriting.

When the user requests sentence-by-sentence review, bilingual explanations or Word comments, load the [sentence review and annotation contract](references/sentence-review-and-comments.md). Cover unchanged sentences as requested, preserve source-to-revision mappings, and check paragraph continuity after local edits. This annotation mode does not require a full scientific pipeline.

Record source language, target language and intended operation separately. Existing English text normally needs targeted argument/language work, not a Chinese intermediate. Chapter contracts apply by paper type; empirical templates are not universal requirements for reviews or conceptual papers.

Before a specialist call read its relevant current instructions and use the [dispatch adapter](references/dispatch-contracts.md) and [prompt envelope](references/prompt-templates.md). Select adapter options by the actual task; do not load every skill listed in the registry. Preserve user scope when a specialist contains a broader workflow. If a needed capability is unavailable, report that concrete boundary and continue supported work; never simulate an independent reviewer.

## Full-pipeline operation

For full runs read [workflow](references/workflow.md), then the relevant commands in [state-schema](references/state-schema.md) and applicable [gate rules](references/gates-and-recovery.md). The executable stage/role rules live in `scripts/pipeline_rules.py`; `pipeline_state.py` remains the compatible CLI.

1. Resume an existing validated state and verify frozen artifacts. Without state, start L0; guarded late entry supports only L10/L11 with real upstream provenance. Other mature artifacts use bounded modules until actually admitted to a full run.
2. Check selected dependencies with `check_skill_dependencies.py --skill <selected-name> --json` (repeat `--skill`). Full profile checks remain available. Freeze actual used instruction/script files with the module request or dispatch `--instruction-file`.
3. Register specialist dispatch input/hash, fresh instance, stage visit, outputs, write scope and acceptance before work. Register artifacts afterward. One coordinator writes state.
4. Derive issue counts from the frozen JSON/CSV ledger; create structured gate reports bound to the current version, visit, evidence and checker. Old gate reports never become new approvals by relabeling.
5. Run required scientific and final content/page checks; return failures to their owning module. Use only supported recovery transitions with applicable provenance. Stop at an unresolved decision, not at every routine stage completion.

## Figures and review

For multi-panel quantitative figures, temporal/scenario maps, map-plus-trend compositions or attribution arrays, load [figures4papers integration](references/figures4papers-integration.md). It transfers the inspected source's reusable style/layout/legend/export methods into local runnable helpers, with separate local GIS/SHAP guidance. Reserve shared annotation space, lock comparable scales, distinguish absolute values from changes, and verify actual physical-size exports. Use `scripts/figure_composition_demo.py` only for explicitly synthetic layout studies; real outputs require real inputs. Preserve the chosen backend and existing bounded scope.

Default to compact, visually full, information-rich figures following the author's preference. For new/substantially redesigned multi-condition figures, read [scientific small multiples](references/scientific-small-multiples.md): actively trial same-grammar/different-data arrays, matched image matrices or nested repeated blocks. Use meaningful row/column factors or a clearly labeled wrapped sequence; 4×4, 4×5 and 6×6 are candidates, not quotas. A uniform matrix may be the main figure without a hero panel. Carry cell/source mappings, comparable scales, coverage and physical-size checks to production and both independent reviews. For workflow/framework figures, prioritize meaningful small-image groups within stages and combine related panels into larger coherent modules. Use the [composition preference](references/figure-design-style.md#紧凑饱满与小图组合的默认偏好) and [mixed-visual framework patterns](references/logic-framework-mixed-visual-composition.md). Both independent white-box and black-box checks must explicitly assess fullness, grouping and final-size readability under the [composition review requirements](references/figure-information-density.md#composition-review-required-questions). Preserve a bounded small-edit scope and evidence/venue constraints.

For every figure production or revision, use the [plot-library and code-example workflow](references/plot-library-workflow.md): assess Python/R/MATLAB suitability, inspect relevant implementation examples, adapt them to real study data, and compare actual final-size renders. Reuse verified references for small repairs. Record the selected backend, examples and observable improvements in existing figure records; do not require all three languages to run.

For a new figure, substantive redesign or a complaint about shallow reference use, apply [deep reference transfer](references/figure-reference-transfer.md). Prioritize the author's manual selections and search across disciplines by data structure and reading task. Inspect actual panels, compare meaningful visualization alternatives, learn color roles and composition, then map them to the study's real fields and actual renders. A retrieved list or a cosmetic color change does not complete reference use. Retain validated references for small repairs; manual aesthetic selection does not establish scientific or citation validity.

For chart selection, composition, palette or imagery refinement, use the [figure design and style rules](references/figure-design-style.md). Prefer a neutral canvas, clear structure and role-specific color; transfer the agreed semantic palette to the specialist instead of inheriting a generic bright theme. Preserve quantitative colormaps, image truthfulness and final-size contrast.

For graphical abstracts, use the [graphical abstract design guide](references/graphical-abstract-design.md): inspect supplied tutorial examples, isolate one evidence-backed message, choose a clear visual hierarchy and verify current venue policy before selecting illustration tools. Check readability at the actual publication width and validate the requested export, including TIFF pixels and metadata.

For figures use [figures module](references/modules/figures.md) and [figure-type policy](references/policies/figure-types.md). Logic/editable PPTX/mixed assembly goes to research-figure-design, Python/R quantitative generation to nature-figure, MATLAB generation to the matlab adapter in the plot-library workflow, formal figure QA to scientific-visualization. Keep sources, semantic logic, final-size readability and requested editability traceable. Preserve the current mixed-visual and source-bound refinement references when applicable, including the user's existing font and bounded-scope corrections.

For full review breadth and real context isolation read [review policy](references/policies/review.md). The coordinator may dispatch bounded independent reviewers when needed and supported; route count does not equal internal agent count. Quick G4 uses a fresh paper-audit synthesis instance; standard/strict retain their independent routes.

For the combined prose workflow, follow [writing quality stack](references/writing-quality-stack.md): anti-defensive-writing for defensive structure, paper-audit for evidence and submission risk, nature-polishing for English expression, and optional no-ai-slop for final generic-AI cleanup. The stack is bounded by the current module and never creates a second manuscript state machine.

## Completion and maintenance

Report actual outputs, checked scope, limitations and outstanding decisions. Bounded task completion is not full manuscript readiness. A full L12 package requires current content/page gates and author package authorization; external upload/email/submission needs its own actual user request.

For targeted improvement, read [module-maintenance.md](references/module-maintenance.md). Update one owning contract, its registry version and behavioral cases; run interface and affected regression checks. Prompt/example refinement is not model-weight training, and no performance improvement is claimed without a controlled evaluation.
