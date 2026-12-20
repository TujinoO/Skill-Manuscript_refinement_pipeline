# Specialist adapters and dispatch ownership · 2.0

The top-level coordinator owns user scope, stage, authorization, dependency lock and handoff. A specialist owns the assigned method and report/production output. Read its current SKILL.md, but do not silently activate a second whole-paper workflow or inherit permissions beyond the user request. If an adapter genuinely cannot perform the bounded task, report that capability limitation and continue other authorized work.

## Adapter map

The module registry is authoritative for candidate skills. Select by semantic job:

| Adapter | Operation and boundary |
|---|---|
| local manuscript-refinement-pipeline | intake, argument routing, issue synthesis, state and manifest; no scientific self-signoff |
| academic-paper | approved source-language scientific/structure revision; preserve patch/apply/response evidence |
| nature-writing | English argument readiness/rebuilding; reuse existing valid structure and authorization |
| nature-polishing | English expression; preserve science and terminology |
| anti-defensive-writing | Remove unnecessary disclaimers, self-undermining framing and stacked hedges; expression/claim posture only, never evidence creation |
| no-ai-slop | Optional final generic-AI phrase cleanup while preserving author voice and warranted uncertainty; no detector-score claims |
| nature-statistics | units, splits, inference, uncertainty; missing-data work is plan-only |
| academic-search / bib-search-citation / nature-ref-verifier | gap discovery / local library / metadata and claim-context verification |
| academic-paper-reviewer / nature-reviewer / paper-audit | independent scientific routes; actual context isolation and bounded write scope |
| research-figure-design / nature-figure | semantic layout/editable assembly / quantitative generation |
| matlab | MATLAB-native figure production under plot-library-workflow.md; same source/manifest and independent-QA requirements, no reviewer/gate role |
| scientific-visualization | independent formal figure QA, never its own figure producer |
| documents / pdf / latex-paper-en | matching source formats and real render/compile checks; use formats.md |
| nature-data | author-fact-bound availability/declarations, not invented repository access |

`academic-pipeline` is retained as a legacy identity in existing state files and conservative profile resolution. New coordinator dispatches use `--skill manuscript-refinement-pipeline --skill-path <skill_root>/SKILL.md`; do not run the legacy skill's separate stage/confirmation engine.

## Bounded task packet

Use module-interface.md. One module request carries real input and instruction hashes, actual authorization scope, protected facts, allowed output files, acceptance and stop conditions. Specialist reports map into the result envelope; do not fabricate independent review or a manuscript gate to fit the interface.

## Full pipeline

Register role, selected skill path/hash, fresh instance, current stage visit, frozen candidate, new output paths, matching write scope and acceptance/stop conditions through pipeline_state.py dispatch. Bind actual used supporting scripts/references with repeated `--instruction-file`. The module request can be retained as one of those bound files.

The stage authorization rules in pipeline_rules.py remain authoritative; not every option in a module applies at every stage. The coordinator is the sole state writer. Register frozen outputs using the dispatch ID. Gate reports must bind that same current checker, candidate, ledger and evidence. A free-form producer name or a specialist's informal PASS does not replace the pipeline gate.

Role reviewer/gate never edits the manuscript. Renderer is only for immutable L11 rendering outputs. A producer cannot use plan-only wording to bypass scientific blockers. While blocked, only actual read-only/planning/reviewer work allowed by the state may proceed.

For G4 quick use a fresh paper-audit synthesis context distinct from the quick re-review; for standard/strict use the configured fresh editorial synthesis. For G5_CONTENT use a fresh L11 paper-audit context; for G5_PAGE the checker differs from the PDF renderer. G2 author records reflect actual user decisions.

For a writing-quality stack, bind the frozen candidate and protected facts to every adapter. Run anti-defensive-writing before expression polishing, use paper-audit as a read-only evidence check, run nature-polishing only for English, and make no-ai-slop optional. A missing optional adapter is recorded as unavailable; it is never represented as completed.

For figure production, transfer the inspected reference panels and [data/visual mapping](figure-reference-transfer.md), not just library IDs or a style adjective. Bind actual field/channel mappings, alternative-form decisions, semantic colors and target panels to research-figure-design / nature-figure / matlab. The white-box route checks sources and implementation; the black-box first pass stays blind to producer decisions, then may receive neutral reference originals only after its initial reader record is frozen. It never receives other route conclusions. Missing reference-transfer evidence is reported within the existing figure QA, not converted into a new manuscript gate.

## Dependency resolution

For a selected module adapter use `check_skill_dependencies.py --skill <name> --json`; repeat only actual selections. Conservative full profiles remain supported and include legacy compatibility dependencies. Custom preflight `--root` must be repeated as `init --dependency-root` and is saved for later state operations. CODEX_HOME is respected. Existing states without custom roots retain default behavior.

Instruction bindings detect changed supporting files; they do not automatically preserve old copies. Freeze old skill/module bundles before updates and use the maintenance guide for version migration. Do not relabel old hashes, silently switch duplicate skills, or claim complete dependency compatibility from name resolution alone.

When the figure uses repeated panels, dispatch the [small-multiples contract and checks](scientific-small-multiples.md) with the existing Figure Contract. The producer receives cell identities, factors/order, shared encoding/geometry, expected coverage and final-size budget. White-box QA verifies these against sources and the saved implementation; black-box QA initially receives only the final-size figure, caption and neutral task, then records what each row/column or wrapped sequence means, whether changes can be compared fairly, and whether the dense grouping remains readable. Do not send producer expectations or white-box answers to the blind reader.
