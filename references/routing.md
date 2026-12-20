# Scope-first routing

Resolve the smallest task that fully satisfies the user before reading specialist procedures. This skill is the only top-level coordinator. Specialists may choose methods within the assigned task; they must not start a second manuscript state machine or broaden authorization.

| Scope | Trigger | State and completion |
|---|---|---|
| plan | User requests a plan/estimate/options | Read available inputs; no manuscript changes; state not required |
| status | User asks progress/blockers | Read existing state or artifacts; no initialization required |
| section_task | Named chapter, paragraph, language or format change | Module request/result, protected facts and relevant context; no synthetic G3 |
| figure_task | One/more figures and associated captions | Figure contract, applicable specialist QA and versioned outputs; no manuscript gate advancement |
| reference_task | Literature gap, bibliography or citation support | Reference module; verification boundaries explicit |
| audit_task | Independent critique without edits | Scoped read-only reports; full L0–L4 only if full manuscript audit requested |
| full_pipeline | Comprehensive manuscript improvement / submission preparation | Real L0–L12 state, eligible stages, author scope and separate content/page gates |

`mode` (plan/execute/resume/status/audit-only), `scope`, `intensity` and `publication_track` are distinct axes. Standard is the default intensity only for an explicitly full manuscript workflow. Do not convert a vague paragraph request to execute+standard. Select ordinary specialist work directly for an isolated sentence.

## Module and section discovery

```text
python <skill_root>/scripts/module_contracts.py list
python <skill_root>/scripts/module_contracts.py show language
python <skill_root>/scripts/module_contracts.py plan --scope section_task --module language --section title-abstract
```

Read the selected module card, its relevant supporting references and applicable section contracts. Producer/checker options are alternatives by subtask, not a list to load in full. Format and figure-type references are conditional. Plan/status load only what the decision needs, not all downstream dependencies.

## Entry and resume

1. Existing valid pipeline state: validate state and hashes, then continue its actual recorded stage. A partial request can be done separately without declaring remaining stages passed.
2. No state, full run: initialize L0. Guarded adoption only supports L10 or L11, with the documented real upstream provenance manifest. Do not claim unsupported L3/L5/L7/L9 initialization.
3. No state, mature text/figures and only bounded work requested: use the relevant module, no historical gates invented. Later full-pipeline admission needs actual upstream evidence.
4. No manuscript, user wants planning: plan using available facts and explicit unknowns. Do not invent a source just to initialize state. Original research generation is outside this existing-manuscript skill.

## Language routing

Record source_language and target_language separately from publication_track. `chinese` skips English rebuilding. Existing English text normally needs an argument check and targeted language work; it does not need translation through Chinese. L8 in a full sci-english/bilingual run is an English-argument readiness stage: reuse a confirmed unchanged structure, or rebuild if the requested scope requires it. Full English scientific rewriting still follows G3; local wording work can finish without claiming G3.

When the request targets defensive phrasing or generic AI style, use [writing quality stack](writing-quality-stack.md). The bounded order is anti-defensive-writing → paper-audit → (English only) nature-polishing → optional no-ai-slop, followed by fact/term/citation regression. A full pipeline may add a baseline paper-audit before the stack and a fresh re-audit after it; a local task must not manufacture L8/L9/L10 history.

## Authorization and recovery

Reuse explicit user authorization while scope stays unchanged; see [policies/authorization.md](policies/authorization.md). Continue independent authorized work while awaiting missing scientific decisions. Preserve source facts and render/hash evidence. A bounded task's completion is its own result, not L12.
