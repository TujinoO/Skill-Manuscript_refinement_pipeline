# Full-pipeline state and CLI · 2.0

State schema remains `1.3`; gate reports remain `1.0`. New optional fields preserve loading of older valid records. `pipeline_rules.py` owns stage/role/artifact constants, imported by `pipeline_state.py` for CLI compatibility. Bounded modules use module-interface.md instead of this state machine.

## Initialization and source identity

```text
python <skill_root>/scripts/pipeline_state.py init --state <workflow/pipeline_state.json> --project-id <id> --source <frozen-file-or-complete-source-directory> --mode execute --intensity standard --publication-track chinese --source-language zh --target-language zh
```

The state is outside frozen sources. Initialization never overwrites existing state or source. Record actual source/target language independently of publication track. Optional repeated `--dependency-root` matches preflight `--root` and persists custom search roots. Existing states without these fields retain legacy defaults; no unsupported language or prior author decision is inferred.

Modes: plan, execute, resume, status, audit-only. Plan/status do not need initialization for ordinary questions. Existing plan/status states are read-only; never silently mutate them into execute. Audit-only can register audit evidence but cannot edit manuscript versions or progress beyond L4; a failed L1 audit stops before repair.

Important state fields: current_stage, stage_visit_id, manuscript_version, artifacts, dispatches, gates, checkpoints, open_issues, blockers, history. Version labels increase monotonically; stage visits distinguish repeat work. Hashes bind real file/directory contents. One coordinator owns the transactional state writer.

## Dispatch and frozen evidence

```text
python <skill_root>/scripts/pipeline_state.py dispatch --state <state> --id <unique> --role producer --skill <selected-name> --skill-path <selected-SKILL.md> --instance-id <fresh-instance> --task-mode <specialist-mode> --output <new-output> --write-scope <same-output> --acceptance-check <observable-check> --stop-condition <actual-stop> --instruction-file <used-reference-or-script>
python <skill_root>/scripts/pipeline_state.py artifact --help
```

Repeat output/scope/check/stop/instruction-file arguments as needed. Output/write scope sets match, paths are new, and inputs remain frozen. Register artifacts afterward with the same dispatch ID and current stage/version. Author dispatches use `--skill author`, instance author, and omit skill-path. Other roles need a selected real skill; new local coordinator dispatches use manuscript-refinement-pipeline. Legacy academic-pipeline identities remain readable, but do not launch that skill's separate orchestration workflow.

instruction_bindings store hashes of actual used supporting files. Old dispatches without this extension remain old evidence with narrower provenance; do not claim the extension was retrospectively applied. Changed files fail verification. Freeze old bundles before upgrading and use explicit compatibility review rather than rewriting hashes.

## Gate, ledger and checkpoint

```text
python <skill_root>/scripts/pipeline_state.py issues --state <state> --ledger <frozen-current-ledger.json>
python <skill_root>/scripts/pipeline_state.py gate --state <state> --id <gate-id> --decision PASS --report <new-structured-report.json> --dispatch-id <gate-dispatch>
python <skill_root>/scripts/pipeline_state.py checkpoint --state <state> --id STRUCTURAL_REWRITE --decision CONFIRMED --record <actual-author-record> --authorization-scope <optional-frozen-scope.json>
```

Ledger rows/closure evidence follow issue-ledger-schema.md. No manual issue counts; unassessed never means zero. Gates follow gates-and-recovery.md and must enumerate actual required current artifacts. N/A figures use workflow.md's independent no-figure report, without fabricated exports.

Persistent authorization is optional for structure/language/journal scope only; see policies/authorization.md. Other checkpoint types retain candidate/visit binding. User records are evidence of actual decisions, not a mechanism to invent approval.

## Transition and recovery

```text
python <skill_root>/scripts/pipeline_state.py transition --state <state> --to <legal-stage> --reason <reason> --actor orchestrator --dry-run
```

Remove --dry-run only when actual progression is appropriate. Presentation-only return to L7 requires `--recovery-record` and the independent current-candidate audit described in workflow.md. Otherwise use ordinary scientific recovery. All later figure/page gates use fresh outputs and visits. `set-version` requires a registered new frozen manuscript, and resets issue assessment. L11/L12 cannot create a new manuscript; return to a producer stage first.

## Validation and status

```text
python <skill_root>/scripts/pipeline_state.py validate --state <state>
python <skill_root>/scripts/pipeline_state.py verify-artifacts --state <state>
python <skill_root>/scripts/pipeline_state.py status --state <state> --json
```

Use `blocker --help` for add/resolve with explicit evidence. Blocker-safe work is genuinely read-only/plan-only and cannot bypass a scientific gate. No implicit reset, cleanup or overwrite.

## Guarded adoption

Only L10/L11 support direct late initialization:

```text
python <skill_root>/scripts/pipeline_state.py init --state <new-state> --project-id <id> --source <actual-current-candidate> --entry-stage L10 --manuscript-version M04 --mode execute --intensity standard --publication-track sci-english --provenance-manifest <real-manifest.json>
```

The manifest must contain the actual candidate identity, all upstream artifact and dispatch identities, issue ledger, closure/recheck evidence, L9 candidate freeze, and additionally G4 for L11. Adoption validates real paths/hashes and independent role provenance. Use the existing self_test.py adoption fixture only to understand the schema; its synthetic evidence is never admissible for a real manuscript. Confirm LATE_ENTRY_PROVENANCE using the actual original provenance manifest and actual user authorization before progressing. The source tree and manifest remain immutable.

L3/L5/L7/L9 are not direct initialization modes. For no-state bounded work use the corresponding module; for a full run with insufficient history start L0 and record what can actually be established. Do not fabricate previous gates to avoid the distinction.
