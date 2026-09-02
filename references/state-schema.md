# Pipeline state, dispatch, and gate schemas

`scripts/pipeline_state.py` is a fail-closed coordination ledger. It never edits manuscript prose. It records which frozen manuscript, exact downstream Skill file, isolated instance, output path, artifact, issue ledger, and gate report belong to each stage visit.

## Contents

- [State object v1.3](#state-object-v13)
- [Initialize and verify](#initialize-and-verify)
- [Register a dispatch before work begins](#register-a-dispatch-before-work-begins)
- [Register outputs and activate a new version](#register-outputs-and-activate-a-new-version)
- [Compute issue counts](#compute-issue-counts)
- [Structured gate report](#structured-gate-report)
- [Gate-specific freshness](#gate-specific-freshness)
- [Author checkpoints and blockers](#author-checkpoints-and-blockers)
- [Legal transitions](#legal-transitions)
- [Guarded L10/L11 adoption](#guarded-l10l11-adoption)
- [Self-test](#self-test)

## State object v1.3

```json
{
  "schema_version": "1.3",
  "pipeline": "manuscript-refinement-pipeline",
  "state_revision": 0,
  "stage_epoch": 0,
  "stage_visit_id": "L0-0",
  "project_id": "core-agent-paper",
  "mode": "execute",
  "intensity": "standard",
  "publication_track": "sci-english",
  "run_status": "active",
  "target_journal": "TARGET_JOURNAL_PENDING",
  "current_stage": "L0",
  "manuscript_version": "M00",
  "revision_round": 0,
  "late_entry": false,
  "provenance_manifest": null,
  "gates": {},
  "checkpoints": {},
  "open_issues": {
    "assessed": false,
    "P0": null,
    "P1": null,
    "P2": null,
    "P3": null,
    "ledger": null,
    "ledger_sha256": null,
    "manuscript_version": null,
    "manuscript_sha256": null,
    "row_count": null,
    "updated_at": "2026-08-09T01:00:00+00:00"
  },
  "blockers": [],
  "dispatches": {},
  "artifacts": [],
  "history": []
}
```

Invariants:

- Initial issue counts are `UNASSESSED`, never assumed zero.
- New states record `publication_track` as `chinese`, `sci-english`, or `bilingual`; legacy v1.3 states without this optional field resume as `sci-english` for backward compatibility and should be explicitly reviewed before further production.
- Every committed mutation increments `state_revision`.
- Every transition increments `stage_epoch` and creates a new `stage_visit_id`; a gate or artifact from an earlier visit cannot be replayed after returning to the same stage.
- A frozen file uses SHA-256. A frozen directory uses a deterministic tree hash over every relative path and file hash; freeze the complete LaTeX tree.
- The state, lock, transaction temp files, downstream outputs, and build directories must remain outside a frozen source directory.
- Only the orchestrator writes state. The OS lock covers each read-modify-write transaction. Inspect a stale `<state>.lock` before removing that one explicit file.

## Initialize and verify

```text
python <skill_root>/scripts/pipeline_state.py init \
  --state <workflow_dir>/pipeline_state.json \
  --project-id <stable-id> \
  --source <absolute-manuscript-file-or-complete-latex-directory> \
  --mode execute \
  --intensity standard \
  --publication-track <chinese|sci-english|bilingual> \
  --target-journal <journal-if-known>

python <skill_root>/scripts/pipeline_state.py validate --state <state>
python <skill_root>/scripts/pipeline_state.py status --state <state>
python <skill_root>/scripts/pipeline_state.py verify-artifacts --state <state>
```

Initialization refuses overwrite and freezes M00. `verify-artifacts` re-hashes frozen artifacts, the current authoritative ledger, imported provenance, every dispatch input, and every selected `SKILL.md`.

## Register a dispatch before work begins

First run the dependency checker and retain its selected path/name/version/hash manifest. Then pre-register one bounded dispatch:

```text
python <skill_root>/scripts/pipeline_state.py dispatch \
  --state <state> \
  --id L3-route-a-01 \
  --role reviewer \
  --skill academic-paper-reviewer \
  --skill-path <absolute-selected-SKILL.md> \
  --instance-id academic-paper-reviewer:L3:R1:01 \
  --task-mode full \
  --output <absolute-new-review-report-path> \
  --write-scope <same-absolute-new-review-report-path> \
  --acceptance-check "Report contains anchored findings and acceptance tests" \
  --stop-condition "Stop on missing evidence, hash drift, or scope violation"
```

Repeat `--output` and matching `--write-scope` for multiple outputs; the two path sets must be identical. At least one acceptance check and stop condition are mandatory. Allowed roles are `producer`, `renderer`, `reviewer`, `gate`, and `author`. `renderer` is limited to immutable L11 submission rendering. An author dispatch uses `--skill author`, instance ID `author`, and omits `--skill-path`.

The state manager applies the same deterministic selection policy as `check_skill_dependencies.py`: an arbitrary file that merely declares a trusted Skill name is rejected. It also enforces a stage-Skill-role allowlist. While an unresolved blocker exists, only author actions or reviewer/gate dispatches with `plan-only`, `read-only`, `audit-only`, `status`, `fact-check`, or `citation-check` mode are allowed.

The output path must not already exist. The registry stores:

```json
{
  "dispatch_id": "L3-route-a-01",
  "role": "reviewer",
  "skill": "academic-paper-reviewer",
  "skill_path": "C:\\...\\academic-paper-reviewer\\SKILL.md",
  "skill_sha256": "64-hex",
  "skill_version": null,
  "instance_id": "academic-paper-reviewer:L3:R1:01",
  "stage": "L3",
  "stage_visit_id": "L3-3",
  "manuscript_version": "M01",
  "input_path": "E:\\...\\M01.docx",
  "input_sha256": "64-hex",
  "output_paths": ["E:\\...\\route-a.md"],
  "task_mode": "full",
  "write_scope": ["E:\\...\\route-a.md"],
  "acceptance_checks": ["Report contains anchored findings and acceptance tests"],
  "stop_conditions": ["Stop on missing evidence, hash drift, or scope violation"],
  "created_at": "ISO-8601"
}
```

Any change to the downstream `SKILL.md`, manuscript input, stage visit, version, instance, or output path invalidates the dispatch.

## Register outputs and activate a new version

After the downstream Skill creates an output at the pre-registered path:

```text
python <skill_root>/scripts/pipeline_state.py artifact \
  --state <state> \
  --dispatch-id L3-route-a-01 \
  --kind review_report \
  --path <absolute-report-path> \
  --version M01 \
  --stage L3 \
  --frozen
```

For a producer stage, pre-register the candidate and its patch/apply/response artifacts under one or more producer dispatches, then activate the candidate:

```text
python <skill_root>/scripts/pipeline_state.py artifact \
  --state <state> --dispatch-id L5-revision-01 \
  --kind manuscript --path <new-file> --version M02 --stage L5 --frozen

python <skill_root>/scripts/pipeline_state.py set-version \
  --state <state> --version M02 --artifact <new-file> \
  --reason <issue-batch-and-apply-report>
```

`set-version` requires a new path, a strictly increasing M-number, a current-visit producer artifact, and a frozen hash. It resets issue counts to `UNASSESSED`. L11/L12 reject `set-version`; return to L9/L5/L2 for any content or layout repair.

Useful artifact kinds include:

```text
source_manuscript, manuscript, latex_project,
project_manifest, terminology_ledger, evidence_inventory,
statistical_plan, results_ledger, audit_report, regression_report,
reference_report, review_report, re_review_report, master_issue_ledger,
revision_patch, apply_report, response_matrix,
figure_contract, figure_build_manifest, figure_export,
figure_package_validation, figure_qa,
english_structure, semantic_regression,
final_integrity_report, data_availability_report,
gate_report, submission_pdf, page_qa, submission_manifest
```

At L7, register the producer's `figure_contract`, then `figure_build_manifest`, then `figure_export`. Inside the independent `scientific-visualization` dispatch, validate each manifest before registering the report:

```text
python <skill_root>/scripts/figure_package_validate.py <manifest.json> \
  --output <new-validation-report.json>
```

Register the report as `figure_package_validation` with the same independent dispatch, followed by `figure_qa`. The state manager rejects a validation artifact unless it is strict JSON with `decision=PASS`, `l7_eligible=true`, an empty error list, and a path/hash binding to a registered frozen current-visit build manifest. At gate time, every registered build manifest must have its own PASS validation; every manifest contract and output must match a registered frozen current-visit `figure_contract` or `figure_export`; duplicate `figure_id` values and dangling contracts/exports are rejected. All five artifact kinds are required evidence for `L7_FIGURE_QA`; every current-visit artifact of those kinds must appear in the structured gate report.

## Compute issue counts

Register the ledger as a frozen `master_issue_ledger`, then run:

```text
python <skill_root>/scripts/pipeline_state.py issues \
  --state <state> --ledger <absolute-ledger.json-or.csv>
```

JSON must bind itself to the candidate:

```json
{
  "manuscript_version": "M02",
  "manuscript_sha256": "64-hex",
  "issues": []
}
```

CSV must repeat `manuscript_version` and `manuscript_sha256` in every row. Empty ledgers must use JSON. Severity must be exactly `P0`, `P1`, `P2`, or `P3`. Closed rows require acceptance test, current `resolved_in_version`, and registered frozen resolution evidence; closed P0/P1 rows also require registered independent recheck evidence. State counts are recomputed from the exact byte snapshot and cannot be supplied on the command line.

## Structured gate report

Create a fresh role=`gate` dispatch (role=`author` for G2), pre-register the new `.json` report path, and make the checker write this exact contract:

```json
{
  "schema_version": "1.0",
  "pipeline": "manuscript-refinement-pipeline",
  "gate_id": "G1_INTEGRITY",
  "decision": "PASS",
  "stage": "L1",
  "stage_visit_id": "L1-1",
  "manuscript": {
    "version": "M00",
    "path": "E:\\...\\frozen-source.docx",
    "sha256": "64-hex"
  },
  "issue_ledger": {
    "path": "E:\\...\\issues-M00.json",
    "sha256": "64-hex",
    "manuscript_version": "M00",
    "manuscript_sha256": "64-hex"
  },
  "checker": {
    "skill": "paper-audit",
    "skill_path": "C:\\...\\paper-audit\\SKILL.md",
    "skill_sha256": "64-hex",
    "instance_id": "paper-audit:L1:gate:01",
    "dispatch_id": "L1-G1-gate-01"
  },
  "evidence": [
    {"path": "E:\\...\\audit-M00.md", "sha256": "64-hex"}
  ],
  "scope": {
    "checked": ["numbers", "formulas", "citations", "evaluation integrity"],
    "boundaries": ["raw training data unavailable"]
  },
  "rationale": "All defined G1 acceptance checks passed on the bound candidate."
}
```

Use `issue_ledger: null` only while state is still unassessed and only for a gate that does not require a ledger, such as G0. Every evidence path must be a canonical absolute path to a registered frozen current-version artifact, and the report must include all artifacts required by that gate.

Record the report:

```text
python <skill_root>/scripts/pipeline_state.py gate \
  --state <state> --id G1_INTEGRITY --decision PASS \
  --report <absolute-structured-report.json> \
  --dispatch-id L1-G1-gate-01
```

The script rejects arbitrary text reports, fake checker strings, unregistered output paths, Skill hash drift, self-approval, stale stage visits, stale manuscript/ledger hashes, omitted evidence, missing artifacts, and nonzero protected issue levels.

## Gate-specific freshness

- G0: current-visit project manifest and evidence inventory.
- G1: current-visit audit plus authoritative ledger; checker Skill `paper-audit`.
- L3/G4: `quick` needs a fresh `paper-audit` route; `standard/strict` need current-visit reports from all three exact Skills: `academic-paper-reviewer`, `nature-reviewer`, and `paper-audit`.
- G2: current-visit master ledger and author dispatch.
- L5: current-visit new manuscript, patch, apply report, and response matrix.
- G3: current-visit regression report; checker Skill `paper-audit`.
- L7: current-visit Figure Contracts, strict build manifests, formal exports, bundled package-validation PASS reports, and figure QA; `research-figure-design`/`nature-figure` are producer-only, while the `scientific-visualization` checker is distinct from every figure producer.
- L9: current-visit M04+ complete candidate and semantic regression.
- G4: a new editorial synthesis instance of `academic-paper-reviewer` or `nature-reviewer`, distinct from every L10 review route.
- G5 content: fresh L11 `paper-audit`, final integrity/reference/data-availability reports, submission manifest, and no reuse of an L10 instance.
- G5 page: frozen submission PDF and page QA; a fresh `documents`/`pdf` checker distinct from the renderer.

## Author checkpoints and blockers

```text
python <skill_root>/scripts/pipeline_state.py checkpoint \
  --state <state> --id ENGLISH_STRUCTURE --decision CONFIRMED \
  --record <absolute-author-decision-record> --actor author

python <skill_root>/scripts/pipeline_state.py blocker \
  --state <state> --action add --id B001 --kind missing_evidence \
  --description <missing-item> --required-action <author-action> \
  --owner author --run-status waiting_author

python <skill_root>/scripts/pipeline_state.py blocker \
  --state <state> --action resolve --id B001 --evidence <verified-file>
```

Checkpoints bind the current stage visit, candidate path/hash, version, actor, and decision-record hash. L11 -> L12 also requires `SUBMISSION_AUTHORIZATION=CONFIRMED`; this authorizes the packaged handoff, not an external upload or email unless the user explicitly asks for that external action.

## Legal transitions

```text
L0  -> L1
L1  -> L2 | L3
L2  -> L1
L3  -> L4
L4  -> L2 | L5
L5  -> L6
L6  -> L2 | L5 | L7
L7  -> L2 | L5 | L8 | L9
L8  -> L5 | L9
L9  -> L5 | L8 | L10
L10 -> L2 | L5 | L8 | L9 | L11
L11 -> L2 | L5 | L8 | L9 | L12
L12 -> none
```

Test before applying:

```text
python <skill_root>/scripts/pipeline_state.py transition \
  --state <state> --to <stage> --reason <reason> --dry-run
```

`plan` and `status` are read-only. `audit-only` stops at L4 and forbids producer/renderer dispatches. The third complete scientific revision round requires author-confirmed `EXTRA_REVISION_ROUND`.

The state manager enforces the language branch: `chinese` may transition L7 -> L9 and may not take L7 -> L8; `sci-english` and `bilingual` must take L7 -> L8 and may not bypass it through L7 -> L9. A later venue/language-track change is an author scope change and invalidates affected downstream artifacts.

## Guarded L10/L11 adoption

Do not fabricate prior state. Late adoption is allowed only at L10 or L11, with M04+, a JSON provenance manifest, and later author confirmation:

```text
python <skill_root>/scripts/pipeline_state.py init \
  --state <state> --project-id <id> --source <M04-file-or-latex-tree> \
  --mode execute --intensity standard --entry-stage L10 \
  --manuscript-version M04 --provenance-manifest <manifest.json>

python <skill_root>/scripts/pipeline_state.py checkpoint \
  --state <state> --id LATE_ENTRY_PROVENANCE --decision CONFIRMED \
  --record <same-manifest.json> --actor author
```

The manifest root requires:

```json
{
  "schema_version": "1.0",
  "pipeline": "manuscript-refinement-pipeline",
  "entry_stage": "L10",
  "manuscript_version": "M04",
  "manuscript_path": "absolute path",
  "manuscript_path_type": "file or directory",
  "manuscript_file_count": 1,
  "manuscript_sha256": "64-hex",
  "manuscript_stage": "L9",
  "dispatches": ["full dispatch records using the schema above"],
  "artifacts": [
    {
      "kind": "semantic_regression",
      "path": "absolute path",
      "version": "M04",
      "stage": "L9",
      "stage_visit_id": "L9-9",
      "producer": "instance-id",
      "dispatch_id": "dispatch-id",
      "sha256": "64-hex",
      "frozen": true
    }
  ],
  "gates": {"L9_CANDIDATE_FREEZE": "full state gate record"},
  "issue_ledger": {
    "path": "absolute path",
    "sha256": "64-hex",
    "manuscript_version": "M04",
    "manuscript_sha256": "64-hex"
  }
}
```

L10 adoption additionally requires Round-1 reports from the selected review profile, revision patch, apply report, response matrix, regression report, semantic regression, and valid L9 candidate gate. Exactly one frozen L9 candidate artifact may match the adopted source; its producer dispatch is recorded as `provenance_manifest.candidate_dispatch_id`. The adopted candidate, semantic-regression artifact, and L9 gate must share one L9 stage visit, and the semantic-regression dispatch must itself be bound to the adopted candidate path/version/hash. The verified historical L9 producer may name the adopted source as its output, but no later or unrelated dispatch may write to that frozen path. L11 adoption inherits and revalidates that L9 gate, and additionally requires fresh current-candidate L10 re-reviews plus a valid independent G4 gate. Every L10 re-review report and the G4 gate must share one L10 stage visit; each reviewer dispatch must also be bound to the adopted candidate path/version/hash. Every imported artifact must map to an imported dispatch output, every Skill/input/report/ledger/artifact hash is rechecked on resume and before a new dispatch, and L12 adoption is prohibited. No late-entry dispatch is allowed until the author confirms the original provenance manifest.

## Self-test

```text
python <skill_root>/scripts/self_test.py
```

The self-test covers overwrite refusal, frozen-source containment, structured reports, unassessed/P0 blocking, invalid or non-independent P0 closure, stage-visit replay, publication-track branch enforcement, stage/role dispatch authorization, arbitrary look-alike Skill rejection, blocker-safe plan-only work, downstream Skill hash drift, the manuscript scanner/contract smoke test, and the complete L10 late-entry sequence: pre-confirm dispatch refusal, verified author confirmation, post-confirm review dispatch, and continued frozen-source write refusal. It leaves its uniquely named test workspace in the OS temp directory for inspection and never performs recursive cleanup.
