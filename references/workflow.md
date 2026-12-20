# Canonical full-manuscript workflow · 2.0.0

This document applies only to full_pipeline. Scoped tasks use routing.md and module request/results without creating stage history. The executable transition/role/artifact definitions are in scripts/pipeline_rules.py. Capability fields belong to module-registry.json; chapter goals belong to sections/.

## Stage cards

| Stage | Work and module | Required exit |
|---|---|---|
| L0 | intake + argument: sources, scope, language, initial registries and evidence inventory | G0_MATERIALS |
| L1 | integrity: candidate scan plus contextual adjudication | G1_INTEGRITY; evidence repair at L2 if needed |
| L2 | evidence-statistics / references / revision: repair author-supported scientific definitions/results | Return L1 on a new frozen candidate |
| L3 | review: isolated routes on the same frozen manuscript | L3_REVIEWS_COMPLETE |
| L4 | argument + coordinator: synthesize issues and author-approved scope | G2_AUTHOR_SCOPE |
| L5 | revision: apply authorized content/structure changes in the source language | L5_PATCH_APPLIED with new manuscript, patch, apply report and response matrix |
| L6 | integrity + statistical/reference rechecks by change | G3_SCIENCE_FREEZE |
| L7 | figures: applicable figure production and independent QA, or verified no-figure inventory | L7_FIGURE_QA |
| L8 | language: English argument readiness; retain confirmed structure or rebuild when requested | ENGLISH_STRUCTURE, reusing a valid bounded authorization where applicable |
| L9 | language + format-render: appropriate polish, protected-fact regression and formatting | L9_CANDIDATE_FREEZE |
| L10 | review: old-issue closure and new failures; fresh synthesis | G4_REREVIEW |
| L11 | integrity / references / delivery / format-render, with declarations section contract; frozen delivery manifest | G5_CONTENT and G5_PAGE, author package authorization |
| L12 | delivery: immutable handoff | No manuscript edits or external submission implied |

Freeze complete LaTeX/Typst projects, including inputs, bibliography, figures and local dependencies. Keep state and generated build artifacts outside frozen source directories. A file hash records identity, not scientific validity.

## Language and evidence

L5/M02 means scientifically revised source-language manuscript, not necessarily Chinese. Record source_language and target_language. `chinese` proceeds L7→L9; sci-english/bilingual proceeds L7→L8→L9. If an English structure already meets the contract, L8 verifies and records it without a wholesale rewrite. Use the current user's explicit authorization rather than asking for the same unchanged scope again.

At L1, L6, L9 and L11 run manuscript_integrity_scan as a candidate generator inside the authorized audit. Use the integrity module and format adapter for interpretation. Missing data permits a plan, not fabricated calculations. Scientific decisions, statistical units, reference context and headline values require real evidence even if a script passes. The L9 expression route may use the [writing quality stack](writing-quality-stack.md); its adapters cannot replace the L6 science freeze or L10 re-review.

## Figures and applicability

With figures, L7 requires current figure_contract, figure_build_manifest, figure_export, figure_package_validation and figure_qa. Quantitative generation and assembly preserve source arrays and their provenance; formal independent QA remains scientific-visualization. Figure-type rules distinguish empirical, reproducible simulation, conceptual and prototype content.

For a manuscript with no figures, remain in L7 and record an independent reviewer-produced figure_qa JSON with `applicability: not_applicable`, `figure_inventory: []`, a nonempty `reason`, and exact `manuscript: {version,path,sha256}`. Register it as frozen from a current paper-audit or scientific-visualization reviewer dispatch. No figure contract/export/build/validation artifact may be present in that visit. Then the normal L7 gate can certify applicability using that report. No fake figure or fake G3 is created; tables and other evidence still undergo relevant checks.

## Recovery

- Evidence/statistics/unsupported-claim changes return L2 or L5, then scientific regression and affected downstream stages.
- Local wording/formatting changes return L9 (or L5 if scientific meaning changes), freeze a new candidate and re-review as required.
- Figure contract/argument changes can return L7→L4, retaining real author-scope and subsequent scientific gates.
- Presentation-only changes can return L9/L10/L11→L7 with `transition --recovery-record <registered-report.json>`. The current independent paper-audit report must attest unchanged data/statistics/claims, bind the current candidate and reference the actual previous G3 report. If these conditions are unavailable or P0/P1 remain open, use scientific recovery through L5/L6 instead.
- A presentation recovery creates a new L7 visit, fresh figure evidence and the normal downstream L8/L9/L10/L11 checks. No old figure QA is reused.

The recovery JSON has `kind: figure_presentation_recovery`, exact `manuscript`, `data_unchanged`, `statistics_unchanged`, `claims_unchanged` all true, and `science_freeze: {path,sha256}` referencing the actual saved G3. Register as a current frozen audit_report from a reviewer/gate, not a producer assertion.

## Profiles and progress

Quick uses one targeted paper-audit review at L3/L10 plus a fresh independent synthesis for G4. Standard/strict use three routes. When the writing quality stack is selected, anti-defensive-writing and optional no-ai-slop are language producers, nature-polishing is English-only, and paper-audit remains the independent reviewer/gate. Strict adds scientifically appropriate external validation and verified venue requirements; it does not authorize new experiments. Two complete scientific revision rounds remain the default budget; further work needs the actual author scope. Additional localized formatting does not count as a complete science round.

Statistics and bibliography checks may run independently after inputs freeze. Reviewers must not review a moving manuscript. Final data calculation, abstract-number freeze and figure generation must share stable source definitions. L11 is manuscript-read-only: rendering is permitted, any source repair returns to a producer stage.

## Versions and bounded work

M00 source; M01 evidence-corrected; M02 scientific candidate; M03 English argument candidate when relevant; M04 re-review candidate; M05 delivered candidate are useful labels, not proof that gates passed. New versions increase monotonically; never overwrite a frozen source. Late init accepts L10/L11 only with the state-schema adoption contract. A user-requested L9-like local edit without such provenance is a language/format module task, not a fictitious L9 initialization.
