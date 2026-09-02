# Master issue ledger

## Contents

- [Required fields](#required-fields)
- [Canonical row example](#canonical-row-example)
- [Atomicity rule](#atomicity-rule)
- [Deduplication](#deduplication)
- [Status semantics](#status-semantics)
- [Severity changes](#severity-changes)
- [Resolution requirements](#resolution-requirements)
- [Response matrix projection](#response-matrix-projection)
- [Gate counts](#gate-counts)
- [Preferred storage](#preferred-storage)

The master ledger is the authoritative problem set across audit, review, revision, regression, and re-review. Natural-language reports remain immutable source evidence; the ledger links to them. The state manager computes counts only from a structured UTF-8 JSON or CSV authority—never from user-supplied totals.

The authoritative file must bind itself to the exact candidate. Prefer JSON:

```json
{
  "manuscript_version": "M02",
  "manuscript_sha256": "64-hex",
  "issues": []
}
```

CSV repeats `manuscript_version` and `manuscript_sha256` in every row. Use JSON for a zero-row ledger; a header-only CSV cannot prove which candidate its zero count describes.

## Required fields

| Field | Requirement |
|---|---|
| `issue_id` | globally unique and stable, for example `MRP-P0-001` |
| `source_review` | route/report and original issue ID |
| `round_found` | audit, round-1, regression, round-2, or final |
| `severity` | P0, P1, P2, or P3 |
| `category` | data, statistics, method, formula, formula_section_link, reference, citation_cross_reference, claim, protected_fact, data_conclusion_consistency, positioning, storyline, section_function, paragraph_job, reader_burden, language, ai_like_style, abbreviation, terminology, spelling, punctuation, whitespace, figure, table, object_cross_reference, figure_contract, figure_information_density, reproducibility, ethics, format, other |
| `evidence_class` | deterministic, deterministic_candidate, contextual, external_rule, or mixed; a heuristic scanner match must not be mislabeled deterministic error |
| `detection_method` | scanner rule/contract, reviewer route, recomputation, registry comparison, rendering, or verified journal source |
| `adjudication` | confirmed_issue, accepted_usage, false_positive, journal_rule_pending, author_input_needed, or not_yet_reviewed |
| `location` | file plus section/paragraph/page/table/figure/equation anchor |
| `claim_pointer` | exact claim or concise quotation |
| `evidence_pointer` | direct contradictory/supporting evidence and path |
| `problem` | one atomic failure, not several bundled complaints |
| `impact` | why it matters scientifically or for submission |
| `required_action` | minimum acceptable action; alternatives may be listed |
| `acceptance_test` | observable test proving resolution |
| `owner` | author, statistician, writer, figure producer, reference verifier, etc. |
| `status` | open, in_progress, resolved, limitation, rejected_with_reason, or deferred |
| `resolved_in_version` | M-version or null |
| `resolution_evidence` | patch/report/data path and exact location |
| `independent_recheck_evidence` | mandatory frozen recheck path/hash when a P0/P1 row is closed |
| `reviewer_verdict` | addressed, partial, unresolved, made_worse, new, or not_rechecked |
| `dependencies` | IDs that must be solved first |
| `notes` | concise adjudication record |

## Canonical row example

```yaml
issue_id: MRP-P0-001
source_review:
  - paper-audit:R1-DATA-03
  - academic-paper-reviewer:METHOD-07
round_found: round-1
severity: P0
category: data
location: Results, Table 2, row Overall; Abstract sentence 4
claim_pointer: "The method improves accuracy to 94.2%."
evidence_pointer: "results_ledger.csv has 91.8% under the stated denominator"
problem: Headline accuracy uses inconsistent denominators across abstract and results.
impact: The main performance claim is not reproducible.
required_action: Recompute all affected outputs from one frozen denominator and ledger.
acceptance_test: Abstract, text, table, figure, and script output match exactly and carry the same cohort definition.
owner: statistics-and-author
status: open
resolved_in_version: null
resolution_evidence: null
independent_recheck_evidence: null
reviewer_verdict: not_rechecked
dependencies: []
notes: One-vote blocker; do not begin SCI English rebuilding.
evidence_class: deterministic
detection_method: protected-fact ledger recomputation
adjudication: confirmed_issue
```

## Atomicity rule

One row should represent one underlying failure with one acceptance test. Split a reviewer paragraph when it contains separable data, logic, and style issues. This prevents a partly fixed paragraph from being marked fully resolved.

Do not create one ledger row per repeated space or repeated template phrase. Batch a mechanical class when it shares one cause and repair, but retain total count and representative anchors. Conversely, do not merge a formula-definition failure, a terminology inconsistency, and a punctuation issue merely because they occur in one paragraph.

## Deduplication

Merge reports only when all are true:

- same underlying failure;
- compatible location/claim;
- same scientific consequence;
- one acceptance test can resolve every source finding.

When merging:

- retain every `source_review` and original ID;
- retain the highest justified severity, not automatically the harshest label;
- retain distinct repair alternatives in `required_action`;
- record the deduplication rationale.

Do not merge merely because two reviewers mention the same section. Do not delete repeated findings; source multiplicity is confidence evidence.

## Status semantics

- `open`: no approved repair yet.
- `in_progress`: assigned and being repaired; still counts as open for gates.
- `resolved`: acceptance test passed with evidence and independent recheck where required.
- `limitation`: infeasible evidence request was handled by a truthful scope/claim limitation; only acceptable if the core conclusion remains valid.
- `rejected_with_reason`: evidence shows the finding is inapplicable or incorrect; include the evidence.
- `deferred`: intentionally postponed; still counts as open unless the gate contract explicitly allows it.

An author assertion such as “已修改” is not resolution evidence.

Normalize re-review vocabulary as follows:

- `made_worse`, `regressed`, `persisting`, `partial`, `unresolved`, and `new` always remain open regardless of an older row status.
- `addressed` is not itself sufficient to close a row; `status=resolved` and resolution evidence are still required.
- `not_rechecked` follows the row status and cannot independently close an issue.

## Severity changes

Never change severity silently. Record:

```yaml
previous_severity: P1
new_severity: P0
changed_by: orchestrator
reason: Recalculation shows the main conclusion reverses.
evidence: absolute path and anchor
```

## Resolution requirements

Before setting `resolved`:

1. the approved action is visible in the intended artifact;
2. the apply report confirms the patch landed;
3. the acceptance test passes;
4. dependent numbers/figures/citations were regenerated where necessary;
5. an independent re-review confirms P0/P1 fixes and its frozen path/hash is stored in `independent_recheck_evidence`;
6. the ledger names the resolving manuscript version.

For a revised text issue, store both the new anchor and patch/apply paths. For evidence issues, store data/code/report hashes. Resolution and independent-recheck evidence must be separate existing files, separately registered for the current version. A manuscript/source directory, ledger, project manifest, figure export, or submission PDF cannot masquerade as closure evidence. P0/P1 recheck evidence must be a report-class artifact produced by a fresh reviewer/gate dispatch whose input path/version/hash is the current candidate; it cannot reuse the resolution dispatch or instance.

## Response matrix projection

Generate the author/reviewer response matrix from the master ledger rather than maintaining a second inconsistent problem list. Each response includes:

```text
issue_id
reviewer concern
author decision
action taken or evidence-based response
exact revised location
supporting data/analysis/reference
acceptance-test result
remaining limitation
```

## Gate counts

The state file records unresolved counts by severity. Count statuses as follows:

| Status | Included in open count? |
|---|---|
| open | yes |
| in_progress | yes |
| deferred | yes unless explicitly allowed by gate |
| limitation | no only if acceptance test validates the narrowed claim |
| rejected_with_reason | no only with evidence |
| resolved | no |

Any unresolved P0 count greater than zero blocks G1, G3, G4, and G5 content. Open P1 also blocks G3, G4, and G5 content; open P2 blocks G5 content.

## Preferred storage

Keep a human-readable Markdown or spreadsheet view and a structured JSON/CSV source. Preserve stable IDs and avoid manual duplicate copies. Register the exact JSON/CSV as a frozen current-version `master_issue_ledger` artifact, then run `pipeline_state.py issues --ledger <path>` after every update and generate other views from it. Closure evidence must itself be a registered frozen current-version artifact. Before the first parsed ledger, state must remain `UNASSESSED`; it must not default to P0=0.
