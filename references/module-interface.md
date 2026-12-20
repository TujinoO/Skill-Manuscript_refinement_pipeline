# Module request and result interface · 1.0

The registry owns module IDs, versions, scopes, stages, output kinds, adapter options and affected-module relationships. A module card owns its semantic procedure. Section contracts own chapter-specific goals. `scripts/pipeline_rules.py` owns full-pipeline transitions and allowed stage roles. Do not copy these lists into prompts.

## Request

For a bounded task, record one JSON request before production/review. Plan/status may be answered directly when no artifact is needed; do not create a state file merely to answer a question. For substantive artifact work use:

```json
{
  "schema_version": "1.0",
  "request_id": "language-abstract-r1",
  "module": "language",
  "scope": "section_task",
  "operation": "revise",
  "stage": null,
  "objective": "Polish only the supplied abstract and preserve its scientific meaning.",
  "sections": ["title-abstract"],
  "source_language": "en",
  "target_language": "en",
  "inputs": [{"path": "ABSOLUTE_FROZEN_FILE", "sha256": "ACTUAL_SHA256"}],
  "instruction_bindings": [
    {"path": "ABSOLUTE_MODULE_REGISTRY", "sha256": "ACTUAL_SHA256"},
    {"path": "ABSOLUTE_LANGUAGE_CONTRACT", "sha256": "ACTUAL_SHA256"}
  ],
  "authorization": {
    "scope_id": "abstract-wording-only",
    "user_instruction": "Actual user request or an exact reference to its retained record",
    "allowed_operations": ["revise"]
  },
  "protected_facts": ["All numbers, citations, terminology and claim boundaries"],
  "forbidden_inputs": [],
  "outputs": [{"kind": "manuscript", "path": "ABSOLUTE_NEW_OUTPUT"}],
  "acceptance_checks": ["Protected facts and claim strength preserved"],
  "stop_conditions": ["Meaning cannot be resolved from supplied evidence"]
}
```

The uppercase strings illustrate fields, not usable evidence. Replace with real paths and hashes. `inputs` are frozen files; freeze a directory as a file inventory with individual hashes when needed. Include the actual supporting references, scripts and selected specialist instructions in `instruction_bindings`, in addition to registry and module card. Record missing semantic inputs from the registry in the objective/limitations; never fill them with invented content. Plan/status can have empty inputs. Producer/auditor work requires actual files.

Allowed operations: plan, status, audit, produce, revise. A scope is not a permission: operation must match the user's actual authorization. `full_pipeline` requires a real stage owned by the selected module and **also** a valid pipeline dispatch/gate. All other scopes use `stage: null` and never close manuscript gates. User intent is authoritative; a JSON field does not manufacture consent.

```text
python <skill_root>/scripts/module_contracts.py validate-request <request.json>
```

The validator checks real source/instruction files and hashes, output ownership, new output paths, scope, operation and required fields. It does not run producers or enforce an operating-system sandbox.

For full-pipeline artifacts, use the exact kind required by `pipeline_rules.py` (for example `project_manifest`, `re_review_report`, `submission_pdf`), as exposed by the registry. Generic bounded-task kinds such as `inventory` or `rendered_pdf` are not automatically equivalent to gated artifacts. Register real outputs through the pipeline CLI under its allowed stage/producer/checker role; module completion cannot substitute for a gate report. Review synthesis at L4 belongs to the local coordinator; independent reviewers retain their own reports and cannot self-sign the synthesis.

## Result

Return a JSON envelope with `schema_version`, `request_id`, `request_sha256`, `module`, `status`, `artifacts`, `checks`, `changes`, `affected_modules`, `unresolved_items`, `limitations`, and `manuscript_gates` (empty for standalone tasks).

Compute `request_sha256` using `python <skill_root>/scripts/module_contracts.py digest-request <request.json>`. This is the SHA-256 of canonical JSON (sorted keys, UTF-8, no whitespace separators), not the on-disk file hash. It binds the entire request, including scope, authorization, inputs and acceptance; JSON indentation and key ordering do not change it. Preserve the pre-execution request/digest in the audit record. A changed request requires a new matching result; matching hashes alone do not prove when an artifact was produced.

- `status`: complete / partial / blocked / not_applicable.
- `artifacts`: existing file records with `kind`, `path`, `sha256`; kinds and paths must be declared by the request.
- `checks`: one entry per requested acceptance check, with matching `name`, `status` (pass/fail/not_applicable), and a concrete `evidence` explanation/anchor. N/A needs a reason; it is not a fake positive result.
- `changes`, `affected_modules`, `unresolved_items`, `limitations`: string lists. Empty lists explicitly mean none.
- Complete requires all declared outputs and checks, no failed check and no unresolved item. Partial/blocked must describe what remains. N/A requires a reason and leaves unrelated manuscript gates unchanged.

```text
python <skill_root>/scripts/module_contracts.py validate-result <result.json> --request <request.json>
```

Store the request/result together, freeze their hashes in delivery metadata, and report structural validation separately from scientific and visual acceptance. A completed request does not prove independent context isolation, quality improvement, GPT-6 performance, author approval or submission readiness.

## Change propagation

Use registry `invalidates` as candidate affected modules, not an instruction to rerun every listed module. For each real change identify affected source facts, numerical arrays, claims, figure objects, citations or page geometry. Revalidate those dependencies and retain untouched valid evidence. Full-pipeline gate records remain candidate-bound; never reuse an old report by renaming its version.

## Interface evolution

Each module has its own semantic version. Adding optional fields with preserved behavior is backward-compatible; changing required inputs, output meaning, ownership or gate behavior requires a documented interface migration and matching tests. Freeze old requests/results before changing them. Existing pipeline state schema 1.3 is retained; new optional fields do not retrospectively add authority to old records.
