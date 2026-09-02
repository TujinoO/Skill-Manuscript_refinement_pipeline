# Manuscript integrity, consistency, and language-cleanliness contract

Contract version: `1.2.0`

Use this reference at L0-L1, L5-L6, L9, and L11. It converts submission-level proofreading from an informal final read into evidence-bound inventories, deterministic candidate scans, contextual adjudication, and source-plus-render verification. It applies to Chinese and English manuscripts in DOCX, PDF, Markdown, LaTeX, and plain text. Target-journal rules always override generic conventions after they are verified.

## Contents

- [Evidence boundary](#evidence-boundary)
- [Format coverage and two-surface verification](#format-coverage-and-two-surface-verification)
- [Audit order](#audit-order)
- [Required global ledgers](#required-global-ledgers)
- [Section-function audit](#section-function-audit)
- [Formula and section association](#formula-and-section-association)
- [Abbreviations and terminology](#abbreviations-and-terminology)
- [Figures, tables, captions, and cross-references](#figures-tables-captions-and-cross-references)
- [Data, results, and conclusion propagation](#data-results-and-conclusion-propagation)
- [Citations and academic norms](#citations-and-academic-norms)
- [Paragraph polishing and de-AI review](#paragraph-polishing-and-de-ai-review)
- [Mechanical language and format hygiene](#mechanical-language-and-format-hygiene)
- [Deterministic scanner](#deterministic-scanner)
- [Stage routing and acceptance](#stage-routing-and-acceptance)

## Evidence boundary

Keep three evidence classes separate:

| Class | Examples | What it can establish |
|---|---|---|
| Deterministic | duplicate spaces, a missing LaTeX label target, an exact protected-fact mismatch, a declared figure with no textual citation | a reproducible candidate or contradiction on the frozen bytes |
| Contextual | whether an equation is scientifically necessary, whether a term variant changes meaning, whether a paragraph sounds templated | a reviewer judgment with an anchor, rationale, and acceptance test |
| External-rule | journal abbreviation policy, reference style, word limit, figure size, AI disclosure | only a requirement verified from the current official journal source |

Never promote a heuristic match to an error without contextual review. Never infer PASS from zero scanner matches. A scanner cannot prove scientific truth, citation support, spelling correctness for specialist names, or page-layout correctness.

Use `[AUTHOR_INPUT_NEEDED]`, `[EVIDENCE_NEEDED]`, or `[TARGET_JOURNAL_CHECK]` when the required fact is unavailable. Do not invent a full name, formula definition, result, citation, software version, or journal rule to make a checklist appear complete.

## Format coverage and two-surface verification

Every editable submission has two verification surfaces:

1. **Source/structure surface**: semantic text, fields, labels, formulas, tables, references, styles, and file structure.
2. **Rendered/page surface**: pagination, cropping, fonts, line breaks, equation and table placement, figure readability, caption attachment, and hidden overflow.

A final PASS requires both surfaces when the format has layout. Use this matrix:

| Input | Source/structure check | Render check | Mandatory boundary |
|---|---|---|---|
| DOCX | OOXML text, headings, tables, comments/tracked changes, fields/cross-references, styles, captions, OMML equations | use `documents`; render the controlled DOCX/PDF and inspect every page | extracted paragraphs do not prove page or field correctness |
| PDF | text extraction/OCR inventory plus object/page anchors | use `pdf`; render every page at final size | OCR may alter formulas, symbols, hyphens, and reading order; PDF is usually not the repair source |
| Markdown | headings, links, image paths, math delimiters, citations, terminology, text hygiene | render with the intended engine when submission layout matters | plain source does not prove link targets or final pagination |
| LaTeX | freeze the complete tree; compile, labels/refs/cites, bibliography, macros, math, figures, tables | inspect the compiled PDF and log | protect macros/math; a clean compile does not prove scientific consistency |
| Plain text | line/paragraph, terminology, abbreviation, numerical, and language checks | not applicable unless converted to a layout format | no reliable figure/table/equation or page-layout PASS is possible from text alone |

If the source is PDF-only, preserve it and produce an annotated report or a separately authorized editable reconstruction. Do not silently rewrite a PDF extraction and call it the source manuscript.

## Audit order

Run checks in this order and do not spend the revision budget on late-stage cosmetics while an upstream class is unresolved:

1. authenticity, ethics, provenance, and source recoverability;
2. research question, contribution, evidence chain, method, data, and statistics;
3. data-result-conclusion propagation and claim boundaries;
4. formula, figure, table, citation, abbreviation, terminology, and cross-reference consistency;
5. section and paragraph functions;
6. language precision, de-AI review, compression, spelling, punctuation, spacing, and layout.

Mechanical cleanup may run early as a read-only inventory, but apply it only after protected facts and the structural patch are stable. Otherwise paragraph anchors and change tracking become noisy.

## Required global ledgers

Create these ledgers at L0/L1 and update them after every content-changing pass.

### Protected-fact ledger

```yaml
fact_id: F-001
meaning: test-set final accuracy
canonical_value: 91.8
unit: percent
denominator: independent test cores, n=...
source: frozen results ledger path/hash/query
allowed_rounding: one decimal place
required_locations: [abstract, results, table_2, conclusion]
forbidden_interpretations: [percentage-point/relative-percent confusion]
```

### Abbreviation ledger

```yaml
short: RAG
full_zh: 检索增强生成
full_en: retrieval-augmented generation
first_abstract: anchor or NOT_PRESENT
first_body: anchor
first_english_abstract: anchor or NOT_APPLICABLE
exemption_basis: verified journal rule or null
variants_found: []
```

### Terminology ledger

```yaml
concept_id: T-001
canonical: 双智能体
language: zh
definition_anchor: Methods 2.1 paragraph 1
allowed_short_form: 双智能体系统
forbidden_or_ambiguous_variants: [双代理, 多智能体]
case_hyphen_policy: exact official form where applicable
```

### Formula registry

```yaml
equation_id: Eq-3
section_goal: quantify correction utility under the stated event definition
lead_in_anchor: Methods 2.4 paragraph 2
formula_anchor: Equation (3)
symbols_and_units: path or inline map
assumptions_and_domain: explicit
downstream_use: algorithm step, implementation, experiment, or result anchor
code_or_analysis_parity: file/function/test or AUTHOR_INPUT_NEEDED
reference_locations: []
status: necessary | revise | move | delete | author_input
```

### Figure/table registry

```yaml
object_id: Fig-4
kind: figure | table
first_text_reference: Results 3.2 paragraph 1
caption_anchor: exact path/location
source_data_and_code: frozen paths/hashes
claim_job: one sentence
numbers_and_units: protected-fact IDs
cross_references: []
embedded_page_and_size: page/width or PENDING
```

The ledgers are not decorative appendices. They are the comparison basis for L6, L9, L10, and L11 regression checks.

## Section-function audit

### Title

- Name the object, task/action, and distinctive contribution without unsupported scope words.
- Avoid cold abbreviations, formulas, promotional adjectives, and empty words such as “research” when they add no discriminating information.
- Ensure every title concept is defined and tested in the manuscript.

### Abstract

- Include the concrete problem, method, data/setting, two or three traceable results, and a bounded conclusion.
- Match every number, sample definition, metric, and conclusion to the body and protected-fact ledger.
- Do not add a result, experiment, mechanism, citation, complex formula, or unexplained abbreviation that is absent from the body.
- Expand abbreviations independently according to the target journal; the main body does not automatically satisfy the abstract.

### Keywords

- Cover object, method, and task; avoid merely copying every title word.
- Keep Chinese-English mapping, count, order, and controlled vocabulary consistent with verified journal rules.

### Introduction and related work

- Organize literature by the research question and comparison dimensions, not an author-by-author list.
- Support the exact gap; never turn “not resolved under these conditions” into “no one has studied it.”
- Map each stated contribution to a method component, experiment, result/figure, conclusion, and limitation.

### Methods

- Specify inputs, outputs, experimental units, preprocessing, parameters, thresholds, randomness, versions, exceptions, prompts/rules/manual steps, and provenance needed for reproduction.
- Keep formulas adjacent to their purpose, definitions, and downstream use.
- Do not hide a decisive rule, prompt, post-processing step, or human intervention as an implementation detail.

### Results

- Organize by research question or hypothesis. State the finding and evidence before interpretation.
- Report positive, negative, failed, and boundary cases. Define `n`, denominator, center, interval/error, test, and comparison set.
- Do not reproduce every table cell in prose or use “significant/robust/general” without the required evidence.

### Discussion

- Separate observed result, interpretation, alternative explanation, comparison to literature, limitation, and implication.
- Do not change correlation into causality or local validation into universal performance.
- Explain anomalous results, failure modes, bias, internal/external validity, and deployment constraints.

### Conclusion

- Answer the stated research question and close only contributions directly supported by reported results.
- Add no new number, experiment, mechanism, literature, or enlarged scope.
- Do not copy the abstract/result paragraphs or use “important significance” as a substitute for a result.

## Formula and section association

For every displayed formula, answer all of the following:

1. What question in this subsection requires the formula?
2. Does the text introduce that need before the formula?
3. Is the formula placed before its first downstream use and near its definitions?
4. Is every nonstandard symbol defined once at first occurrence? Are vector/matrix/scalar styles stable?
5. Are type, range, dimension, and physical unit compatible? Are equality, approximation, inclusion, and logical operators used correctly?
6. Are assumptions, valid domain, threshold/weight source, and exceptional cases stated?
7. Does the algorithm, code, figure, and experiment implement the same definition?
8. Is the result used later? If removing it changes nothing, classify it as an orphan candidate.
9. Are numbering and references complete, ordered, and unambiguous? Avoid page-sensitive “above/below equation” references.
10. Does formula punctuation and typography follow the verified template?

Classify failures precisely:

- `orphan_formula`: displayed but never used;
- `dangling_formula_reference`: cited but absent;
- `misplaced_formula`: scientifically relevant but outside the section that motivates it;
- `undefined_symbol` or `symbol_reuse`;
- `dimension_or_unit_conflict`;
- `formula_implementation_mismatch`;
- `decorative_formula`: included mainly to appear theoretical.

Formula-semantic association always requires contextual review; label scanner output as a candidate only.

## Abbreviations and terminology

- In Chinese prose, prefer `中文全称（English full name，ABBR）` at first required occurrence; follow the target journal when it specifies another form.
- Expand the English abstract independently as `English full name (ABBR)`.
- Do not force expansion of measurement units, chemical symbols, or explicitly exempt common forms; record the exemption basis.
- After definition, use one short form. Do not oscillate among the full name, Chinese short name, multiple English variants, case variants, or hyphen variants.
- Keep model, dataset, software, instrument, metric, geological unit, action/state, variable, and label names exactly mapped.
- Validate a specialist spelling against its authoritative source; a general spellchecker is not sufficient.

An uppercase-token regex can locate candidates but cannot know whether `AI`, `CI`, a mineral symbol, a gene, or a unit needs expansion. Every candidate needs the target-journal and field context.

## Figures, tables, captions, and cross-references

Require bidirectional correspondence:

```text
body citation -> existing object -> caption/number -> source data/code
object -> at least one substantive body citation -> interpreted claim
```

Check:

- first body citation precedes the object where the format permits;
- numbering follows first-citation order and has no duplicate or missing target;
- title/caption, axes, units, legend, sample size, error definition, abbreviations, and decimal precision agree with the text and ledgers;
- the body interprets the scientific pattern instead of reading every cell aloud;
- the caption is independently decodable but does not become a second discussion section;
- figure/table and source data agree; the same data are not repeated as both figure and table without a distinct job;
- cross-references survive DOCX field update or LaTeX compilation;
- embedded size, color, line/marker, grayscale, accessibility, and resolution meet the verified requirements.

For figures, also apply `figure-information-density.md`; a cross-reference PASS does not waive truthfulness, 18/21 density, veto, or final-size checks.

## Data, results, and conclusion propagation

Build a propagation matrix for every headline fact and contribution:

| Fact/claim ID | Source ledger | Methods definition | Results | Figure/table | Abstract | Discussion | Conclusion | Status |
|---|---|---|---|---|---|---|---|---|

Validate exact value, unit, denominator, cohort/split, rounding, sign/direction, comparison set, uncertainty, and claim strength. Recompute differences, rankings, percentages, and percentage points from the frozen ledger when feasible.

Block when:

- the same metric uses different denominators without explicit qualification;
- abstract/conclusion selects a more favorable value than the results;
- a caption and body disagree on sample count, group, sign, or baseline;
- a conclusion introduces a new result or expands beyond tested data;
- “best”, “significant”, “robust”, “generalizable”, or causal language lacks its required comparison/test/design;
- table and text use different rounding that changes ranking or interpretation.

An exact-text number inventory helps locate propagation sites; it does not establish that two equal strings have the same meaning. Bind important values to fact IDs.

## Citations and academic norms

- Require every in-text citation to have a bibliography entry and every listed entry to be cited, subject to journal rules.
- Verify bibliographic identity separately from local semantic support.
- Prefer primary evidence for key claims; do not let a review stand in for the decisive original source without reason.
- Verify author order, title, venue, year, volume/issue/pages, DOI, and document type; never guess missing metadata.
- Audit duplicate publication, plagiarism/text recycling, inappropriate authorship, image manipulation, selective reporting, privacy, sensitive location/business data, funding, conflicts, author contributions, data/code availability, and current AI disclosure requirements.
- AI cannot be an author. Do not promise a repository, DOI, license, or public dataset that does not exist.

## Paragraph polishing and de-AI review

Run paragraph-level polishing only after content and structure are stable. Preserve the paragraph job, facts, evidence strength, terminology, numbers, citations, equations, scope, and limitations.

Treat these as search patterns, not automatic violations:

- repeated `不是……而是……`, `并非……而是……`, `与……不同`, `区别于……`;
- repeated `不仅……而且`, `一方面……另一方面`, `首先/其次/最后`;
- slogan-like `从……走向……`, `赋能`, `范式`, `协同`, `闭环`, `全方位`;
- empty meta-language such as `值得注意的是`, `需要指出的是`, `显而易见`;
- repeated summaries such as `综上所述`, `总体而言`, `由此可见`;
- unsupported `充分证明`, `显著提升`, `全面解决`, `优越`, `鲁棒`, `泛化`;
- identical paragraph openings/endings, symmetric lists, and connector-driven logic.

Rewrite by stating object, condition, action/mechanism, evidence, result, and boundary directly. Preserve a contrast construction when a real misconception/comparator exists and evidence follows. Do not “de-AI” by random synonym substitution, artificial colloquialism, deleting necessary transitions, or changing scientific meaning.

For every modified paragraph, record:

```text
paragraph_id | job | protected facts | before | after
reason | semantic risk | acceptance result | author review needed
```

## Mechanical language and format hygiene

Scan and then visually/contextually verify:

- nonbreaking, full-width, zero-width, and other invisible spaces;
- tabs, repeated spaces, trailing spaces, Chinese-character internal spaces, and inconsistent Chinese-English-number spacing;
- full-/half-width punctuation, duplicate punctuation, ASCII punctuation inside Chinese prose, unpaired brackets/quotes, and incorrect range/minus symbols;
- Chinese typos; English spelling, case, singular/plural, hyphenation, possessives, and sentence fragments;
- official model/dataset/software/instrument versions and capitalization;
- numbers, units, percent/percentage-point wording, decimal precision, scientific notation, and variable typography;
- heading levels, list/automatic numbering, table of contents, footnotes, captions, fields, cross-references, reference indentation, fonts, line spacing, and paragraph spacing;
- copied text that carries foreign fonts, hidden revisions/comments, or inconsistent styles;
- page breaks, orphan/widow lines, blank pages, clipped equations, split tables, floating figures, detached captions, blurry images, and font substitution.

Batch repeated mechanical findings into one issue with total count and representative anchors so P0/P1 evidence problems remain visible. Apply no global replacement until exclusions are reviewed; punctuation and spacing inside math, code, URLs, DOI, references, and identifiers require different rules.

## Deterministic scanner

Run the bundled read-only scanner as an evidence aid:

```text
python <skill_root>/scripts/manuscript_integrity_scan.py <source> \
  --format json --output <new-report.json>
```

Optional contracts make deterministic checks stronger:

```json
{
  "abbreviations": [
    {"short": "RAG", "full_en": "retrieval-augmented generation", "full_zh": "检索增强生成", "exempt": false}
  ],
  "terms": [
    {"canonical": "双智能体", "variants": ["双代理", "多智能体"]}
  ],
  "protected_facts": [
    {"id": "F-001", "canonical": ["91.8%"], "forbidden_variants": ["94.2%"], "required_sections": ["abstract", "results", "conclusion"]}
  ]
}
```

Invoke with `--contract <json>`. The scanner:

- never edits the source;
- refuses to overwrite an existing report;
- hashes the source and records the extraction method/boundaries;
- extracts DOCX OOXML, text/Markdown/LaTeX, or PDF text when a supported extractor exists;
- inventories abbreviation first occurrences, text/AI-pattern candidates, generic and LaTeX cross-references, numeric tokens, and contract violations;
- emits `CANDIDATES_FOUND` or `NO_HEURISTIC_CANDIDATES`, never a submission PASS.

For PDF page/layout conclusions, still use the `pdf` rendering workflow. For DOCX, still use `documents`. If PDF text extraction is unavailable, record a dependency boundary rather than pretending that the PDF was scanned.

## Stage routing and acceptance

### L0-L1

- freeze source and renderable counterpart;
- build the five ledgers;
- run the scanner and contextual audit;
- place confirmed findings in the master issue ledger, not raw regex matches;
- route data/statistics/formula-definition failures to L2 and local clarity/convention failures to L5/L9.

### L5

- content pass: facts, methods, formula definitions, result boundaries;
- structure pass: section/paragraph jobs and formula/object placement;
- expression pass: terminology, abbreviation definitions, sentence precision, and evidence-preserving de-AI edits;
- compression pass: remove repetition after the first three are stable;
- do not mix global whitespace replacement into a scientific patch.

### L6

Re-run the scanner on the new candidate and compare reports. Then manually close every P0/P1/P2 item for protected facts, formulas, abbreviations, terminology, figures/tables, citations, and section functions. G3 cannot pass merely because the new scan has fewer matches.

### L9

Run the format-specific producer, protected-fact semantic regression, paragraph-job/reader-burden regression, and a final mechanical pass. For a Chinese-only track, L9 is Chinese submission cleanup and DOCX/LaTeX formatting; do not invoke SCI-English rewriting. For SCI-English/bilingual tracks, independently expand abbreviations in the English abstract/body and protect the confirmed English structure.

### L11

On the frozen candidate, run a fresh source-level content audit and a separate full-page audit. Require:

- all confirmed P0/P1/P2 issues closed with evidence;
- protected-fact propagation matrix PASS;
- formula, figure, table, citation, abbreviation, and terminology registries reconciled;
- scanner candidates adjudicated and remaining false positives/boundaries documented;
- spelling/punctuation/spacing/style cleanup complete;
- no hidden changes/comments/private metadata intended for removal;
- every rendered page and embedded figure inspected at actual size.

If any edit is required, fail the L11 gate, return to the owning production stage, create a new version, and repeat affected regression/re-review/page checks.
