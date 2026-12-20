# Scientific gates, scope and recovery · 2.0

Applies to full_pipeline only. The transition/artifact/role definitions in scripts/pipeline_rules.py are executable authority; workflow.md explains the paths. Scoped module outputs have their own acceptance and never manufacture G3/L7/L12 history.

## Gate meanings

| Gate | Decision |
|---|---|
| G0_MATERIALS | Sources recoverable, inventory and unknowns explicit |
| G1_INTEGRITY | P0=0, source scan adjudicated and scientific definitions defensible |
| L3_REVIEWS_COMPLETE | Required isolated review reports exist on the same candidate |
| G2_AUTHOR_SCOPE | Actual author decisions cover current issue ledger and planned work |
| L5_PATCH_APPLIED | Current revised manuscript, patch, apply report and response matrix |
| G3_SCIENCE_FREEZE | P0/P1=0; values, claims, definitions and evidence regress consistently |
| L7_FIGURE_QA | Applicable truthful figure package + independent QA, or verified no-figure applicability |
| L9_CANDIDATE_FREEZE | Current candidate and protected-meaning regression |
| G4_REREVIEW | P0/P1=0, closure and new issues checked, fresh synthesis |
| G5_CONTENT | P0/P1/P2=0, fresh integrity, references, availability and manifest |
| G5_PAGE | Actual frozen PDF and independent page QA |

G5_CONTENT and G5_PAGE are different decisions. Full L12 requires both plus the actual author package authorization. No gate authorizes uploading, emailing or submitting to an outside system.

## Severity and closure

P0 invalidates core result, ethics, identity or submission integrity. P1 requires substantial scientific/argument repair. P2 materially affects interpretation/completeness. P3 is local presentation/wording. Derive severity from consequence and evidence, not a regex label or reviewer tone.

A P0 with a specific anchor, reproducible contradiction, core impact and resolving test remains a blocker even if other routes disagree. Adjudicate from frozen data/analysis, direct manuscript evidence, verified external sources, then inference and style. Never average away an evidenced issue.

Use issue-ledger-schema.md for canonical rows and evidence-backed closure. A limitation is honest scope reduction, not a way to hide an invalid core result. Closed P0/P1 requires independent recheck evidence bound to the current candidate. Counts are derived from the frozen ledger, never manually set.

## Authorization versus gates

Read policies/authorization.md. Reuse actual authorization when work stays within it; new scientific facts/experiments/scope still require author decisions. Permission does not establish scientific validity, and changing a render invalidates its QA even when the action was already authorized.

## Recovery ownership

Evidence or statistical failure → L2. Scientific definition/argument → L5 (L4 if author scope changes). Expression/layout → L9. Figure argument → L7→L4 if necessary. Figure presentation → current independent recovery record and L9/L10/L11→L7 as specified in workflow.md; no bypass when scientific P0/P1 remains.

After a scientific repair regenerate affected downstream results, figures and prose. After a layout-only repair preserve science but refresh current render/figure/embedded-page evidence. A final review failure never gets fixed in place under its old signature.

## Gate report contract

Structured JSON must bind schema_version 1.0, pipeline, gate_id, decision, current stage/stage_visit_id, exact manuscript {version,path,sha256}, current issue_ledger when required, checker {skill,skill_path,skill_sha256,instance_id,dispatch_id}, actual registered evidence [{path,sha256}], scope {checked,boundaries}, and nonempty rationale. Use state-schema.md commands.

PASS applies to the candidate and current stage visit actually checked. New versions/re-entry invalidate gate reuse. Module structural validation, package validation and scientific judgment remain distinct. If target journal is pending, report general readiness only, not compliance with unverified journal rules.
