# Routing examples

These examples test decisions, not manuscript quality. In v2, routing.md owns scope and entry selection; a named stage below requires actual valid state. Otherwise use the corresponding bounded module. Always inspect real artifacts and state before selecting an entry stage.

## Contents

- [Scenario 1: Chinese DOCX with conflicting headline metrics](#scenario-1--chinese-docx-with-conflicting-headline-metrics)
- [Scenario 1A: Chinese-core-journal pre-submission check](#scenario-1a--chinese-core-journal-pre-submission-check)
- [Scenario 2: revised English LaTeX project with prior reviews](#scenario-2--revised-english-latex-project-with-prior-reviews)
- [Scenario 3: audit only](#scenario-3--audit-only-no-edits-authorized)
- [Scenario 4: English language improvement only](#scenario-4--user-asks-only-for-english-language-improvement)
- [Scenario 5: figure optimization](#scenario-5--figure-optimization)
- [Scenario 6: suspected false references](#scenario-6--references-are-present-but-suspected-to-be-false)
- [Scenario 7: missing experiment](#scenario-7--missing-experiment-cannot-be-performed)
- [Scenario 8: status/resume](#scenario-8--statusresume-after-interruption)
- [Scenario 9: core-agent manuscript](#scenario-9--current-core-agent-manuscript-example)
- [Minimal invocation patterns](#minimal-invocation-patterns)

## Scenario 1 — Chinese DOCX with conflicting headline metrics

Request:

```text
使用 $manuscript-refinement-pipeline 全面完善这篇中文初稿，并改写成 SCI 英文。
```

Observed inputs:

- a Chinese DOCX;
- abstract accuracy is 94.2%, Table 2 reports 91.8%;
- no sample-level split manifest;
- no unique prediction/results ledger.

Correct routing:

```text
mode=execute, intensity=standard
L0 freeze M00
-> L1 paper-audit G1 FAIL, P0 > 0
-> L2 request split manifest/results ledger and run statistical repair
-> return L1 after evidence repair
```

Required user-facing result: explain that SCI rewriting and final figure generation are blocked by evidence integrity. List the exact evidence needed. Do not call `nature-writing` or `nature-polishing` yet, even though the user mentioned SCI English.

Incorrect behavior:

- choosing the more favorable number;
- translating the abstract while results are unresolved;
- smoothing the discrepancy into vague prose;
- asking three reviewers to vote on which number is correct.

## Scenario 1A — Chinese-core-journal pre-submission check

Request:

```text
使用 $manuscript-refinement-pipeline 全面检查并完善这篇中文核心期刊论文，
重点核对公式与章节关联、缩写首现、术语、图表引用、数据与结论一致性，
并做逐段润色、降 AI 味、空格标点拼写和 Word 页面检查。
```

Correct routing:

```text
mode=execute, intensity=standard, publication_track=chinese
L0 freeze + protected-fact/abbreviation/term/formula/object registries
-> L1 scanner candidate inventory + paper-audit adjudication + G1
-> L2 only for evidence/statistics/formula-definition failures
-> L3/L4/L5/L6/L7 as applicable
-> L9 Chinese paragraph/integrity/mechanical/document cleanup (skip L8)
-> L10 re-review -> L11 fresh source gate + full page gate
```

Correct behavior:

- use scanner matches only as candidates and batch repeated mechanical findings;
- keep content, structure, expression, compression, mechanical cleanup, and layout evidence separate;
- preserve facts, equations, citations, terminology, claim strength, scope, and limitations during de-AI work;
- render the DOCX/PDF and inspect every page; do not infer layout PASS from OOXML text;
- verify the selected journal's current rules instead of presenting a generic Chinese-core convention as official.

Incorrect behavior:

- forcing the manuscript through SCI-English L8 because its source language is Chinese;
- automatically deleting every “不是……而是……” match;
- treating a spellchecker or zero regex matches as submission readiness;
- fixing formula placement or a conflicting result as a punctuation edit.

## Scenario 2 — revised English LaTeX project with prior reviews

Request:

```text
使用 $manuscript-refinement-pipeline 复审这份修订稿并检查能否投稿。
```

Observed inputs:

- compilable English `main.tex`;
- M03/M04 hash manifest;
- Round-1 reports, master ledger, response matrix, patch, and apply report;
- figures and bibliography exist.

Correct routing:

```text
mode=resume if a valid state exists; otherwise guarded execute/adoption, intensity=standard
verify state and complete frozen LaTeX-source tree hash
-> L10 three independent re-review routes
-> synthesize addressed/partial/unresolved/regressed/new
-> if G4 PASS, L11 fresh content gate
-> latex compile/bibliography check + DOCX/PDF page gate as applicable
```

If no state exists, initialize directly at L10/M04 only with an upstream provenance manifest, then obtain author confirmation of `LATE_ENTRY_PROVENANCE`; do not replay L0-L9 or silently assume their gates. Freeze `main.tex`, included `.tex`, `.bib`, figures, classes/styles, and local assets as one directory artifact. Do not restart Chinese revision or translate again. Use `latex-paper-en` only for actual LaTeX issues; it is not the independent peer reviewer.

## Scenario 3 — audit only, no edits authorized

Request:

```text
只从审稿人角度找问题，不要改我的论文。
```

Correct routing:

```text
mode=audit-only
L0 read-only freeze/manifest
-> L1 deterministic gate
-> if G1 permits, L3 independent routes
-> L4 synthesize ledger and roadmap
-> stop
```

All reviewer routes are read-only. Do not create a revised manuscript or silently fix typos. The final response gives blockers, confidence, and the next author decision.

## Scenario 4 — user asks only for English language improvement

Request:

```text
把这篇英文稿润色得更像高水平 SCI。
```

Observed inputs may fall into two cases:

Case A: frozen, evidence-checked English structure exists. With an actual state already at L9, resume there; otherwise use the bounded language module with nature-polishing, protected-fact semantic regression and targeted re-audit. Do not initialize fictitious L9 history.

Case B: no scientific freeze exists and the request is wording-only. Use the bounded language module, inspect relevant evidence for ambiguous wording, protect facts and claim strength, and report that submission readiness was not assessed. A full scientific rewrite uses the full pipeline and its real upstream gates.

## Scenario 5 — figure optimization

Request:

```text
用 $manuscript-refinement-pipeline 重绘并优化所有论文图件。
```

Observed inputs:

- final source-data tables and statistics plan are frozen;
- manuscript claims pass G3.

Correct routing:

```text
L7
Figure Contract per figure
-> classify architecture/PPTX vs quantitative vs mixed
-> research-figure-design for architecture/PPTX/comparison geometry/assembly
-> nature-figure for reproducible quantitative plots
-> strict figure_build_manifest + formal figure_export
-> bundled figure_package_validate.py in the independent QA dispatch
-> scientific-visualization independent QA
-> score seven information-density dimensions and check all vetoes
-> regenerate only from unchanged source data
-> page-size inspection in final document
```

PASS requires package-validation eligibility, scientific truth/readability, at least 18/21 on the information-density gate, and no veto. If source data are absent or still changing, stop before final drawing. A screenshot or embedded Word image is not sufficient provenance for a quantitative figure. Simulated/layout-placeholder results remain prototype-only and fail formal admission even when disclosed.

If the current output is a sparse `input -> model -> output` diagram with large whitespace, thick arrows, decorative icons, and only concept nouns, classify it as an empty flowchart. Return to the Figure Contract and add only real objects, variables, transformations, states, branch conditions, quantities, outputs, and validation evidence. Never fabricate data merely to make the figure look dense.

## Scenario 5A — beautiful but low-information figure

Request:

```text
这张 Codex 生成的图很空，信息量不足；请把它改成能支撑结果小节的组合图。
```

Correct behavior:

1. Freeze the result claim, source data, statistics, and existing figure.
2. Write the one-sentence visual conclusion and map missing evidence dimensions.
3. Decide whether the figure needs spatial/representative context, magnitude/distribution, uncertainty/residual, mechanism, robustness, or failure evidence.
4. Give the hero evidence the largest area; link panels by sample/time/space/method/color/scale.
5. Score the rendered candidate at final size. If real evidence supports only one dimension, keep the limitation honest rather than manufacturing complexity.
6. For editable PPTX, bind the latest deck hash to current PowerPoint overview/full renders, semantic crop coverage, and complete text/arrow/equation/raster inventories before independent QA.

Incorrect behavior:

- adding more icons, shadows, gradients, or arrows;
- shrinking text or repeating legends;
- creating fake sample counts, uncertainty, maps, or model outputs;
- merging unrelated scientific questions only to reduce figure count.

## Scenario 6 — references are present but suspected to be false

Correct routing:

```text
existing list -> nature-ref-verifier metadata audit
claim-context audit -> defined gaps only -> academic-search
-> author/core reading -> verified local .bib
-> bib-search-citation for later key insertion
```

Do not use search snippets as proof that a citation supports a sentence. Do not treat valid DOI metadata as semantic support.

## Scenario 7 — missing experiment cannot be performed

A reviewer requests external validation, but the author has no external dataset and cannot collect one.

Correct behavior:

1. Keep the issue and its evidence.
2. Determine whether the central conclusion remains valid without the experiment.
3. If yes, narrow generality, remove unsupported universality, and add an explicit limitation; validate the new claim boundary.
4. If no, keep P0/P1 open and do not claim submission readiness.
5. Never generate synthetic results merely to close the issue.

## Scenario 8 — status/resume after interruption

Request:

```text
继续使用 $manuscript-refinement-pipeline，上次做到哪里了？
```

Correct behavior:

```text
locate pipeline_state.json
-> validate
-> verify frozen artifact hashes
-> summarize current stage, gates, issue counts, last completed artifacts
-> identify the next legal transition
-> resume only if requested and inputs are intact
```

A changed frozen hash is a blocker; do not pretend it is the same review version. Register the changed manuscript as a new version after reconciling provenance.

If no state exists but the project is genuinely at a late stage, use guarded late-stage adoption with a hashed provenance manifest and author confirmation. Never create an M04 state by simply typing a stage/version label.

## Scenario 9 — current core-agent manuscript example

If a project has already completed source freezing, deterministic audit, multi-route baseline review, figure audit, and reference verification, but `G1_INTEGRITY=FAIL`, route to L2 rather than repeating all reviews or starting SCI English. Typical requested evidence may include:

- sample/group split manifest;
- unique prediction/correction-event results ledger;
- frozen vision model, LLM, RAG, rules, prompt, and data configuration;
- annotation/recheck/inter-rater evidence;
- iteration-level traces for failure cases.

Prior review reports remain useful for the master ledger, but they do not override the failed evidence gate.

## Minimal invocation patterns

Plan only:

```text
使用 $manuscript-refinement-pipeline 的 plan + standard 模式，读取现有材料并给出阶段、依赖、门禁和作者检查点，不修改论文。
```

Full execution:

```text
使用 $manuscript-refinement-pipeline 的 execute + standard 模式完善这篇初稿。冻结原稿，从证据门禁开始，仅在缺少必要授权或出现新的作者决策时暂停；已明确授权且范围未变的工作继续，不得编造缺失数据或引用。
```

Independent audit:

```text
使用 $manuscript-refinement-pipeline 的 audit-only + strict 模式，让三条审稿路线独立读取同一冻结版本，最后合并为一个带验收测试的问题账本，但不要修改稿件。
```

Resume:

```text
使用 $manuscript-refinement-pipeline 的 resume 模式，先验证 pipeline_state.json 和冻结文件哈希，再从下一个合法阶段继续。
```
