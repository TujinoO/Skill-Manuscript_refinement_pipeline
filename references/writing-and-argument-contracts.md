# Writing and argument contracts

Use this reference at L0, L4-L6, L8-L9, and L11. It converts a manuscript from section-shaped prose into an evidence-bound argument. It does not authorize invention, whole-document rewriting, or claim strengthening.

## Contents

- [Positioning card](#positioning-card)
- [Storyline and contribution dependency graph](#storyline-and-contribution-dependency-graph)
- [Section contracts](#section-contracts)
- [Paragraph job contract](#paragraph-job-contract)
- [Revision passes](#revision-passes)
- [AI-assisted writing boundary](#ai-assisted-writing-boundary)
- [Regression checks](#regression-checks)

## Positioning card

For broad scientific/structural revision, create and freeze this card. For a bounded task, retain only the relevant positioning facts:

```yaml
paper_type: empirical | method | system | review | other
target_reader: primary field and adjacent reader
target_journal: verified value or TARGET_JOURNAL_PENDING
one_sentence_problem: falsifiable problem, not a broad topic
one_sentence_gap: what existing work cannot yet do
one_sentence_contribution: action + object + evidence-bound value
scope_boundary: population/data/region/task/time/model limits
primary_comparators: named and justified
submission_constraints: verified limits or UNKNOWN
```

Reject vague positioning such as “AI for geology” or “improves accuracy and efficiency”. If the paper type or contribution changes, return to G2 author scope.

## Storyline and contribution dependency graph

Build two linked maps before prose repair.

### Storyline map

```text
importance -> current capability -> exact unresolved gap
-> why available approaches remain insufficient
-> proposed response -> tested predictions/questions
-> results -> interpretation -> boundary
```

Each arrow must name the relationship: evidence, contrast, cause, limitation, or design response. Connector words alone do not create logic.

### Contribution dependency graph

For every claimed contribution, bind:

```text
gap -> method component -> experiment/analysis
-> figure/table/result -> bounded conclusion -> limitation
```

An untested method component is not an established contribution. A result with no prior question is an orphan result. A claimed contribution with no limitation is incomplete.

## Section contracts

| Section | Primary job | Required content | Keep out |
|---|---|---|---|
| Title | Identify object, action, and distinctive contribution | searchable terms; honest scope | unsupported “novel”, “general”, “universal” |
| Abstract | Let a reader reconstruct the study in minimum words | problem, method, data/setting, 2-3 traceable results, bounded meaning | literature survey, formula details, unbounded praise |
| Introduction | Explain why this paper must exist | importance, progress, exact gap, available conditions, unresolved problem, response/contributions | broad textbook material, method results, technology lists |
| Methods | Make the work reproducible | inputs, units, transformations, parameters, decisions, outputs, exceptions | self-praise, result interpretation, hidden author assumptions |
| Results | State what happened | comparisons, magnitude, uncertainty, patterns, failures, figure/table anchors | long mechanism stories, deployment advice, generalization beyond data |
| Discussion | Answer “So what and under what boundary?” | main finding, mechanism, literature comparison, alternatives, boundary, limitation | re-reporting all values, new unreported experiments, generic praise |
| Conclusion | Close the argument | problem, main contribution, bounded insight, 1-2 next steps | new data, new citations, second discussion |

Recommended authoring order for an empirical paper:

```text
Methods -> Results -> Discussion -> Introduction -> Conclusion -> Abstract
```

This is a default authoring order, not a compulsory final section order.

## Paragraph job contract

For a broad structural revision, each substantive paragraph in scope receives one record. For a small wording task, a compact protected-meaning note is sufficient; do not inventory unrelated paragraphs:

```yaml
paragraph_id: stable anchor
section_job: why this paragraph belongs in this section
question: one question only
claim: the paragraph's testable or bounded takeaway
evidence: data/figure/table/citation anchor
reasoning: how the evidence supports the claim
boundary: limits, assumptions, or alternatives
bridge_in: dependency on the prior paragraph
bridge_out: unresolved question created for the next paragraph
action: keep | merge | split | move | rewrite | delete | author_input
```

Fail a paragraph when any applies:

- it has no unique job;
- it contains multiple unrelated claims;
- the first evaluative statement has no evidence;
- deleting it causes no loss to the argument;
- it repeats the caption, previous paragraph, or conclusion;
- its last sentence only praises the work;
- it belongs to a different section contract.

## Revision passes

When multiple scientific and editorial goals interact, separate the needed passes in this order. Omit irrelevant passes for bounded work:

1. **Content pass** — repair evidence, definitions, missing analyses, boundaries, and author inputs.
2. **Structure pass** — repair contribution dependencies, section jobs, paragraph order, and transitions.
3. **Expression pass** — make sentences precise, concise, field-appropriate, and terminology-stable.
4. **Compression pass** — delete repetitions, low-value detail, throat clearing, and caption duplication only after the argument is stable.

Every full-pipeline pass preserves the manuscript version and issue-ID patch contract; bounded work uses its module request, changes and protected facts. A language pass cannot close an evidence issue.

Within the expression pass, separate paragraph-level semantic polishing from mechanical cleanup. Use `manuscript-integrity-and-language.md` for abbreviation, terminology, formula/object linkage, AI-pattern adjudication, spelling, punctuation, and spacing. A global replacement must list exclusions for math, citations, identifiers, URLs/DOIs, code, references, and protected terms.

## AI-assisted writing boundary

Use AI for search planning, alternatives, code, templates, argument diagnostics, and bounded drafting. The author remains accountable for the scientific question, data, method, innovation, source reading, and every final sentence.

Forbidden shortcuts:

- changing only the study area while copying another paper's contribution claim;
- treating a generated workflow that ran once as validated science;
- citing a paper from title/snippet relevance without reading support context;
- accepting generated equations, time ranges, parameters, methods, or references without checking;
- copying another paper's sentences, figures, or distinctive composition;
- hiding uncertain provenance or unreviewed generated text.

When learning from an exemplar, extract only functional structure:

```text
paragraph/figure job -> evidence logic -> why it works
-> whether this study independently needs the same job
-> original implementation and citation where required
```

Do not define “de-AI” as deleting a fixed blacklist. Repeated contrast frames, symmetric enumerations, meta-phrases, slogans, unsupported praise, and identical paragraph rhythms are review candidates only. Rewrite them by making the object, condition, action, evidence, result, and boundary explicit; preserve a pattern when it expresses a real, evidenced relationship.

## Regression checks

At L6, L9, and L11, audit at minimum:

- the positioning card still matches the title, abstract, introduction, results, and conclusion;
- every contribution dependency reaches appropriate traceable support: actual experiments/results for empirical claims, or identified literature, derivation and argument for review/conceptual claims;
- every paragraph still has one job and an evidence anchor;
- section boundaries remain intact;
- all comparison words name their comparison set;
- all causal/general claims retain their original evidence strength;
- no new unsupported fact, citation, number, software version, or journal rule appeared;
- AI-like transitions and self-evaluations were removed only when meaning was preserved.
- protected facts, formula/object references, abbreviation definitions, canonical terms, capitalization/hyphenation, spelling, punctuation, and spacing remain consistent with their registries;
- the deterministic scan delta has been contextually adjudicated rather than optimized as a match-count target.

Use issue categories `positioning`, `storyline`, `section_function`, `paragraph_job`, `reader_burden`, `ai_like_style`, `abbreviation`, `terminology`, `spelling`, `punctuation`, and `whitespace` for failures identified through this contract.
