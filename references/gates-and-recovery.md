# Gates, checkpoints, and recovery

Gates prevent polished output from hiding upstream scientific failures. Gate evidence must name the manuscript version and SHA-256 being evaluated.

## Contents

- [Gate definitions](#gate-definitions)
- [Severity normalization](#severity-normalization)
- [One-vote blocker rule](#one-vote-blocker-rule)
- [Mandatory author checkpoints](#mandatory-author-checkpoints)
- [Conflict adjudication](#conflict-adjudication)
- [Recovery routing](#recovery-routing)
- [Blocked versus limitation](#blocked-versus-limitation)
- [Revision budget and stopping rule](#revision-budget-and-stopping-rule)
- [Gate evidence record](#gate-evidence-record)

## Gate definitions

| Gate | Transition protected | PASS requirements | FAIL destination |
|---|---|---|---|
| `G0_MATERIALS` | L0 -> L1 | recoverable source, path/hash manifest, publication track, evidence inventory, positioning card, provisional contribution/storyline contracts, protected-fact/abbreviation/terminology/formula/object registry skeletons, missing inputs explicit | remain L0 and request inputs |
| `G1_INTEGRITY` | L1 -> L3 | no P0; coherent numerical/formula/metric definitions; independent evaluation defensible; source-format extraction boundaries stated; deterministic scan adjudicated; formula/object/abbreviation/terminology risks anchored | L2 |
| `L3_REVIEWS_COMPLETE` | L3 -> L4 | required isolated review reports exist for the selected intensity and share one frozen input | remain L3 |
| `G2_AUTHOR_SCOPE` | L4 -> L5 | author confirms positioning and one-sentence contribution, feasible work, accepted/rejected issues, limitations, figure plan, and rewrite scope | remain L4 |
| `L5_PATCH_APPLIED` | L5 -> L6 | new frozen manuscript, issue-ID patch, deterministic apply report, and response matrix exist | remain L5 |
| `G3_SCIENCE_FREEZE` | L6 -> L7 | open P0=0 and P1=0; numbers, statistics, formulas, citations, protected facts, abbreviations, terminology, figures/tables, claims, positioning, contribution dependencies, paragraph jobs, and limitations regress cleanly; scan delta adjudicated | L2 or L5 by cause |
| `L7_FIGURE_QA` | L7 -> L8 (`sci-english`/`bilingual`) or L9 (`chinese`) | current-visit Figure Contracts, strict build manifests, eligible formal exports, bundled package-validation PASS, and independent QA exist; source classes/hashes and comparison geometry pass; truth/readability pass; 7-dimension information-density score >=18/21; no veto; PPTX has current hash-bound PowerPoint render/crop/inventory evidence; mixed-visual logic figures also pass richness/coverage, visible-disclosure, independent-picture-object, and replacement-test checks | L2/L5/L7 by cause |
| `L9_CANDIDATE_FREEZE` | L9 -> L10 | track-appropriate M04 manuscript/complete LaTeX tree, semantic/reader-burden/integrity regression, and source-format cleanup evidence are frozen | L5, L8, or L9 by track/cause |
| `G4_REREVIEW` | L10 -> L11 | open P0=0 and P1=0; old issues verified; no majority vote can erase an evidenced issue | L2/L5/L8/L9 |
| `G5_CONTENT` | L11 -> L12 | open P0/P1/P2=0; fresh final integrity, reference/context validation, protected-fact propagation, formula/object/abbreviation/terminology/cross-reference reconciliation, spelling/spacing/punctuation source QA, statistics, declarations, data/code statements, and submission manifest PASS | L2/L5/L8/L9 |
| `G5_PAGE` | L11 -> L12 | frozen final PDF plus page-QA report; every page rendered and visually inspected; embedded figures remain readable and retain their density/veto PASS at actual size; no layout blocker | return to L9/L7, freeze a new candidate, repeat affected reviews/gates |

`G5_CONTENT` and `G5_PAGE` are deliberately separate. Passing one never implies passing the other. Stage-completion checks use the same version/hash-bound record mechanism but do not replace scientific gates.

## Severity normalization

| Canonical level | Meaning | Examples | Gate effect |
|---|---|---|---|
| `P0/Critical` | Invalidates core result, ethics, identity, or submission integrity | leakage; irreproducible headline number; impossible formula; fabricated/misattributed citation; source/figure manipulation | immediate block |
| `P1/Major` | Requires substantial analysis, experiment, argument, or structural repair | inadequate baseline; unsupported main claim; missing uncertainty; serious method ambiguity | blocks G4 unless honestly resolved or scope is downgraded |
| `P2/Moderate` | Important clarity/completeness issue without invalidating the central result | incomplete ablation explanation; weak limitation; confusing figure encoding; undefined abbreviation/term/formula symbol that impairs interpretation; broken object linkage | should resolve before final content gate |
| `P3/Minor` | Local language, formatting, or small presentation issue | typo; abnormal space; punctuation/spelling/case inconsistency; minor caption wording | batch late; does not override higher levels |

Severity is based on consequence and evidence, not reviewer tone. The orchestrator may raise or lower severity only with a written rationale and provenance.

## One-vote blocker rule

A P0 does not need reviewer consensus. Preserve it when one route provides:

1. an exact claim/data/formula/figure/citation anchor;
2. observable or reproducible contradicting evidence;
3. a plausible impact on the core result or integrity;
4. a test that could resolve it.

If another reviewer disagrees, record a conflict; do not delete the issue. Resolve by inspecting the evidence or requesting author data.

Issue counts are never typed manually. The state manager derives them from the authoritative JSON/CSV ledger and binds its hash to each issue-sensitive PASS.

## Mandatory author checkpoints

### G2 author scope

Ask the author to confirm:

- target journal or positioning;
- which new analyses/experiments are feasible;
- accepted issues and evidence-based rejections;
- how infeasible requests will change claims or limitations;
- the positioning card, one-sentence contribution, contribution dependency graph, and planned figure jobs;
- permission for structural rewrite if required.

### `STRUCTURAL_REWRITE`

Required before moving/replacing whole sections, changing the paper type, changing the method narrative, or rewriting large unaffected areas. A confirmed checkpoint authorizes only the described structure, not new scientific claims.

### `ENGLISH_STRUCTURE`

Required after the English one-sentence contribution, section roles, paragraph map, terminology, and claim-evidence map are shown. Sentence polishing cannot begin before confirmation.

### `TARGET_JOURNAL_CHANGE`

Required if venue changes alter length, article type, framing, declarations, or figure/document requirements. Re-run journal-dependent checks after confirmation.

### `SUBMISSION_AUTHORIZATION`

Required before the L11 -> L12 packaged handoff. It does not authorize an external submission, upload, email, or irreversible publication action unless the user separately asks for that external action.

## Conflict adjudication

Use this order:

```text
frozen data and deterministic analysis
> direct manuscript evidence
> verified external source
> reviewer inference
> stylistic preference
```

Adjudication rules:

- Two or more independent reproductions increase confidence but do not automatically increase severity.
- A single well-evidenced issue remains actionable.
- Conflicting stylistic preferences are resolved by verified journal rules and author choice.
- If a requested experiment is impossible, do not fabricate it. Downgrade the claim, narrow scope, add a limitation, or leave the issue open.
- If a review demand conflicts with data, data win; document the explanation.
- `rejected_with_reason` requires direct evidence, not author preference alone.

## Recovery routing

| Failure observed | Return to | Required repair |
|---|---|---|
| data leakage, cohort/split ambiguity, unsupported number | L2 | data/split/results ledger and analysis repair |
| wrong statistical unit, uncertainty, test, multiplicity | L2 | revised statistical plan and recomputation |
| formula/state/action inconsistency requiring scientific definition | L2 | authoritative definition, code/equation reconciliation |
| formula is relevant but misplaced/undefined or lacks a body reference | L5 | issue-ID structure/expression patch plus formula-registry recheck |
| localized reasoning, claim boundary, limitation, or section wording | L5 | issue-ID patch and response evidence |
| new/incorrect reference metadata | L2 or L6 | search/verify/library update and citation-context check |
| figure data or statistical encoding failure | L2/L7 | repair source/statistics, regenerate, re-audit |
| simulated/layout-placeholder or generated result-like content in formal figure | L2/L4/L7 | remove prototype content, obtain measured/source-derived evidence or reduce the claim, rebuild manifest/export, revalidate and re-audit |
| figure contract, low information density, empty flowchart, or cross-panel logic failure | L4/L5/L7 | repair argument/figure contract, add only real evidence, recompute score, regenerate, re-audit |
| grant/defense logic figure has token imagery, weak major-region coverage, repeated/tiny count inflation, or one-type visual monotony | L4/L7 | repair the visual-object plan; add several distinct, readable, scientifically purposeful picture anchors from lawful/truthful sources; rebalance area and hierarchy; rerender and re-audit |
| mixed-visual figure has ambiguous evidence status, unresolved provenance/rights, flattened picture-plus-logic units, or failed replacement test | L2/L7 | resolve source/evidence/disclosure fields; restore independent picture objects and native logic; rerun replacement, PowerPoint render, inventory, package validation, and independent QA |
| PPTX hash/render mismatch, stale crops, missing PowerPoint objects, unresolved visual issues | L7 | save a new version, rerun PowerPoint overview/full/crop/inventory chain, rebuild manifest, validate, and independently re-audit |
| figure label/color/export-only failure | L7 | regenerate from unchanged source, re-audit |
| positioning/storyline/paragraph-job regression | L4/L5/L8/L9 | restore approved contracts, targeted patch, semantic/reader-burden recheck |
| protected-fact propagation, abbreviation, terminology, figure/table, or cross-reference mismatch | L2/L5/L9 by scientific cause | repair authoritative fact/definition first, then targeted text/format patch and registry recheck |
| AI-like template, spelling, punctuation, or spacing candidate | L5/L9 | contextual adjudication, protected-meaning patch, mechanical exclusions, new scan and render check |
| English polish altered scientific meaning | L8/L9 | restore protected facts, re-polish, semantic regression |
| LaTeX compile/bibliography failure | L9 | compile or bibliography repair, rerun checks |
| DOCX/PDF crop/overlap/page failure | L9 | layout repair, new frozen candidate, affected re-review, and full page re-render |
| final content gate finds new P0 | L2 | full scientific recovery path and re-review |
| re-review finds P2/P3 only | L5/L8/L9 by category | targeted patch, new frozen candidate, and targeted independent recheck before G5 |

After an upstream scientific repair, repeat every downstream artifact that depends on it. Do not patch only the visible final sentence.

## Blocked versus limitation

Use `blocked` when progress requires missing author evidence, authorization, an unavailable dependency, or an external state change. Record the exact missing item and safest next action.

Use `limitation` when the study genuinely cannot provide additional evidence but can remain honest by narrowing its claim. A limitation is not a PASS if it still invalidates the core conclusion.

## Revision budget and stopping rule

Default maximum: two complete scientific revision rounds. Additional localized formatting fixes do not count as a full round.

Consider stopping further stylistic revision when all are true:

- P0 = 0;
- no conclusion-invalidating P1 remains;
- a complete re-review yields only minor or conflicting preferences;
- the latest scoring change is less than 3 points where a comparable score exists;
- remaining infeasible work is disclosed as limitations.

Stop immediately and return upstream if:

- a new P0 appears;
- headline numbers disagree across manuscript/figures/tables;
- a protected fact, formula definition, object reference, or conclusion propagation conflict remains unresolved;
- figure source data are still changing;
- any formal figure contains simulated/layout-placeholder evidence, an unresolved replacement, or a prototype-only manifest;
- a final figure scores below 18/21, triggers a veto, or becomes unreadable when embedded at final size;
- English edits increase causality, generality, novelty, or significance without evidence;
- final layout cannot be rendered when submission-grade page QA was requested.
- a global language/spacing replacement changed a number, equation, citation, identifier, term, or claim boundary.

## Gate evidence record

Every gate is a structured JSON report, not an arbitrary Markdown file or checker string. Before the checker runs, register a role=`gate` dispatch (role=`author` for G2) that binds its exact `SKILL.md` path/hash, fresh instance ID, current stage visit, candidate path/hash, and the still-nonexistent report output path.

The JSON report must contain:

```json
{
  "schema_version": "1.0",
  "pipeline": "manuscript-refinement-pipeline",
  "gate_id": "G3_SCIENCE_FREEZE",
  "decision": "PASS",
  "stage": "L6",
  "stage_visit_id": "L6-6",
  "manuscript": {"version": "M02", "path": "absolute path", "sha256": "64-hex"},
  "issue_ledger": {
    "path": "absolute path",
    "sha256": "64-hex",
    "manuscript_version": "M02",
    "manuscript_sha256": "64-hex"
  },
  "checker": {
    "skill": "paper-audit",
    "skill_path": "absolute SKILL.md path",
    "skill_sha256": "64-hex",
    "instance_id": "fresh-instance-id",
    "dispatch_id": "registered-dispatch-id"
  },
  "evidence": [{"path": "absolute registered artifact path", "sha256": "64-hex"}],
  "scope": {"checked": ["defined checks"], "boundaries": ["known boundary"]},
  "rationale": "Evidence-based decision rationale."
}
```

See `state-schema.md` for the complete CLI and provenance contract. Every evidence entry must be a frozen current-version artifact. The report must enumerate every required artifact for the gate. The state record stores and rechecks the report hash, dispatch, checker Skill identity, candidate path/hash, stage visit, and ledger hash.

Never overwrite an earlier gate report. Issue a new dated/versioned report when repeating a gate.

A PASS is valid only at its defined stage visit and only while the manuscript, report, ledger, evidence, dispatch input, and downstream Skill hashes remain unchanged. Changing manuscript version or leaving/re-entering a stage invalidates earlier gate reuse. Standard/strict L3 and L10 require the three exact reviewer Skills. G4 uses a fresh editorial synthesis instance rather than Route C alone. G5 content uses a fresh L11 `paper-audit`; G5 page uses a `documents`/`pdf` checker distinct from the PDF renderer. G2 uses the registered author instance.
