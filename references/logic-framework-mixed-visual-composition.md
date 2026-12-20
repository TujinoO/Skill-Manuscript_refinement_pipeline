# Mixed-visual composition for logic and framework figures

Use this reference at L4-L7 and L11 for grant, defense, architecture, framework, workflow, research-route, experiment-logic, governed-AI, multi-agent, and human-in-the-loop figures when real scenes, spatial/data textures, instruments, process states, or conceptual mechanisms can make the scientific story more concrete.

Read it together with `figure-information-density.md`. This reference adds a mixed-visual composition and editable-object contract; it does not relax the semantic-graph, evidence-admission, information-density, or final-size gates.

## Core outcome

A strong logic figure is neither an empty flowchart nor a photo collage. It combines two coordinated layers:

1. **native logic layer** — editable text, nodes, arrows, ports, lanes, boundaries, conditions, captions, frames, and legends carry causality;
2. **image-bearing state layer** — independent real-scene, data/output, instrument/action, or bounded schematic picture objects make selected inputs, states, transformations, contexts, and verification steps visually concrete.

The image-bearing layer must be visually substantial, not a single token photograph. The native logic layer must still explain what each picture means and how it participates in the causal path.

The author's default is a compact, visibly full composition with related small images combined within workflow stages. Apply the [composition preference](figure-design-style.md#紧凑饱满与小图组合的默认偏好) to manuscript frameworks as well as project/defense figures; the numerical planning ranges below remain specific to their stated canvas and use case.

## Visual-job registry before asset search

Register every intended picture before sourcing or generation:

```yaml
visual_object_plan:
  - object_id: P01
    stage_or_panel: data_source
    scientific_job: context | source | object | state | transformation | mechanism | action | validation | boundary
    intended_subject: what must be visible
    asset_type: field_photo | instrument_photo | map_or_remote_sensing | data_texture | process_schematic | mechanism_schematic | interface_or_output
    source_class: measured | source-derived | author-verified-conceptual | generated-concept | simulated | layout-placeholder
    evidence_role: empirical | contextual_non_evidence | conceptual_non_evidence
    claim_ids: []
    why_image_needed: why native text/icon alone is insufficient
    visible_label: exact short caption or disclosure
    source_path_or_url: UNKNOWN
    author_or_license: UNKNOWN
    crop_ratio: 16:9 | 4:3 | 1:1 | free
    target_frame: slide/panel coordinates or named slot
    object_name: stable PowerPoint object name
    replacement_state: final | replacement_required
```

Reject an asset whose `scientific_job` or `why_image_needed` is empty. A picture may perform one primary job and one secondary job; it must not be admitted merely to fill whitespace.

Useful scientific jobs include:

- field/environment context;
- concrete observation or input modality;
- spatial texture, material state, or morphology;
- instrument, sampling, monitoring, or human-review action;
- before/after transformation state;
- representative output or validation state;
- bounded mechanism, cross-section, or process schematic;
- failure, uncertainty, manual handoff, or deployment boundary.

## Richness target for grant and defense framework figures

Use numbers as planning heuristics, not a license to crowd the page:

- for a dense 16:9 grant or defense framework with 3-5 top-level regions, start with **6-12 independent image-bearing objects**;
- **8-10** is often a useful working range when the scientific story contains several real-world contexts, modalities, states, or actions;
- for narrative context regions, allocate about **1 hero image plus 1-2 supporting image objects per major region**, or an equivalent asymmetric hierarchy; comparison regions instead follow their meaningful row/column matrix without this count preference;
- target roughly **25%-40% of the effective canvas** as image-bearing area when real-world context is central;
- distribute meaningful image anchors across at least three major regions rather than clustering every picture in one corner;
- use at least two, and preferably three, complementary asset types when scientifically available: real scene/action, data or output texture, and process/mechanism schematic.

For a smaller manuscript figure embedded near 180 mm width, reduce count or simplify the composition until every retained image, caption, and connector remains legible. The 6-12 and 25%-40% ranges are not universal publication requirements.

The producer must record:

```yaml
mixed_visual_richness:
  target_picture_count: 6-12
  actual_picture_count: integer
  target_picture_area_fraction: 0.25-0.40
  actual_picture_area_fraction: measured value
  major_regions_with_picture_anchor: [ids]
  asset_type_mix: [types]
  repeated_asset_count: integer
  exception_reason: NONE or bounded explanation
```

A candidate below the planning range may still pass when the science, final size, or available lawful assets justify it. A candidate above the range may pass only when each image remains readable and indispensable. Never duplicate one photograph, split one image into decorative fragments, or use unrecognizably small thumbnails to meet a count.

## Asset-source priority and generation boundary

Use this order:

1. author-owned field, instrument, sampling, monitoring, experiment, interface, or deployment images with known context;
2. traceable study-derived maps, remote-sensing crops, material images, outputs, and plots;
3. author-verified images already embedded in supplied project materials;
4. lawfully reusable public or official assets with recorded URL, author, license, access date, and modification;
5. a purpose-built native or sourced conceptual schematic;
6. AI-generated conceptual imagery only when the required non-evidence subject cannot be sourced otherwise.

Generated imagery may depict a bounded conceptual mechanism, generic environment, or non-result process state. It must not imitate study results, performance maps, masks, metrics, error distributions, dashboards, official systems, or completed deployments.

If no truthful asset exists, keep an explicit asset gap or use a native schematic. Never generate a realistic-looking result to make the page feel full.

## Evidence and disclosure boundary

Realistic appearance does not establish empirical status. Classify and visibly disclose imagery when a reader could mistake it for study evidence:

- `实测/项目数据` only when provenance and linkage are verified;
- `典型场景` or `代表性场景` for contextual author-verified imagery;
- `场景示意，非实测结果` for illustrative real-scene or composite material;
- `机制示意` or `流程示意` for conceptual diagrams;
- `AI生成示意，非实测结果` for generated concepts.

Speaker notes and a raster ledger are required provenance surfaces, but they are not sufficient when the image itself could be misread. Put the boundary in the visible caption, badge, legend, or panel label. Conceptual and generated assets set `counts_toward_density=false` for empirical-density scoring even when they improve comprehension or visual fullness.

## Composition rules

Build the semantic graph first. Then assign picture objects to concrete nodes or state transitions.

- Preserve one dominant reading path and 3-5 top-level regions where the science permits.
- For a narrative context block, use a hero image when one object deserves emphasis; use smaller images as evidence or state anchors. Comparative image blocks may instead use equal-sized tiles under [small-multiples rules](scientific-small-multiples.md).
- Place pictures at input, state, action, output, validation, or boundary positions—not as an unrelated strip around the page.
- Keep short labels in separate native text bands outside the bitmap when possible.
- Use two or three stable crop ratios, frame treatments, corner radii, and caption heights; do not force every asset into a single distorted shape.
- Maintain connector gutters. A picture frame must not hide ports, arrowheads, branch labels, or boundary lines.
- Prefer concise nouns or noun phrases below images; explanatory sentences belong in the logic nodes, caption, or notes.
- Do not reuse the same picture except for a justified background or explicit before/after comparison.
- Preserve visual texture and natural variation. Avoid generic glowing networks, pseudo-3D AI machinery, repeated pill cards, stock-photo mosaics, and large ornamental gradients.

Richness comes from multiple concrete scientific states distributed along the causal path. Fullness does not require edge-to-edge packing or elimination of necessary whitespace. Equal-sized tiles are useful for matched scientific comparisons; the hero/support preference applies to narrative context blocks, not to comparison matrices.

### Stage-local small-image groups

Prefer a nested composition: the overall figure shows the main workflow, each stage contains a compact group of related images/diagrams, and short labels explain their local relationship. Select a pattern according to actual inputs and states:

| Local question | Useful compact group | Relation to preserve |
|---|---|---|
| What enters the method? | modality/sample strips or a small matched matrix | shared object, location or modality IDs; true count semantics |
| What does this stage change? | input + intermediate state + output thumbnails | same object, declared transformation and matched display |
| How does the mechanism work? | native mechanism schematic + small source/state example | actual operation and its observable consequence |
| Where is the relevant detail? | overview + locator + adjacent/inset zooms | same ROI, correct scale and explicit correspondence |
| How is the output checked? | output example + error/diagnostic panel + validation action | the actual verification source and its scope |

Use compact grids, strips, nested insets and small offset stacks when they clarify an actual relationship. Keep quantitative comparisons aligned and fully visible. Overlap only noncritical frames/backgrounds; never cover evidence or suggest more independent samples/layers than exist. Combine related panels under a stage title/shared legend while keeping every child object identifiable and editable where requested.

Record the chosen local groups in the existing panel/object plan. Several meaningful groups should make the whole canvas feel full; a collection of large stage boxes with one tiny picture each does not satisfy this preference when richer source-bound groups are available. When a stage has no suitable image-bearing material, use a truthful native schematic or keep it concise and document the reason. Do not invent states to populate the pattern.

## Editable PowerPoint object contract

When editable PPTX is requested:

- every photo, map crop, data texture, or schematic raster remains a separate PowerPoint picture object;
- text, captions, disclosure labels, borders, masks, highlights, arrows, ports, nodes, legends, and logic containers remain native editable objects;
- never flatten the complete figure, a complete stage, or a picture-plus-label unit into one screenshot;
- use stable object names such as `F4-P03-field-context`, `F4-P03-caption`, and `F4-P03-frame`;
- grouping is allowed for user convenience only when the underlying picture and native objects remain individually selectable after ungrouping;
- preserve the original-resolution source asset outside the deck and record its hash;
- disable destructive image compression when the editable deck is the delivery authority;
- preserve or add `[Sources]` notes for every external or generated asset.

Run a replacement test on representative picture roles:

1. replace one real-scene picture;
2. replace one data/output texture;
3. replace one conceptual schematic;
4. confirm that crop, frame, caption, disclosure, arrows, ports, and neighboring layout remain intact;
5. save a new deck version and invalidate prior renders, inventories, manifests, and approvals.

## Build-manifest additions

Bind the following into the existing `figure_build_manifest` or its referenced raster ledger:

- target and actual picture counts;
- target and measured picture-area fraction;
- major-region coverage and asset-type mix;
- source path/URL, hash, author/license, access date, modification, source class, evidence role, claim IDs, scientific job, and replacement state for every picture;
- exact slide number, stable object name, crop ratio, displayed dimensions, native pixels, and effective display resolution;
- visible caption/disclosure text;
- whether labels, borders, arrows, and logic remain separate native objects;
- picture-object inventory from the exact PPTX hash;
- representative replacement-test result;
- current PowerPoint overview, full-slide render, semantic crops, and unresolved-issue count.

## Mixed-visual QA

Audit the exact final PowerPoint render and the intended physical size.

### Richness and coverage

Complete the [mandatory white-box and black-box composition questions](figure-information-density.md#composition-review-required-questions) in the independent report. Apply them to the exact candidate, including manuscript-scale frameworks; high seven-dimension scores cannot replace these answers.

- The page feels visually full because several distinct scientific jobs are visible.
- Pictures are distributed across the reading path and major regions.
- Asset types are varied where the story supports variation.
- No repeated or functionless picture contributes to the count.
- Narrative blocks have a clear hierarchy; comparison blocks may use uniform tiles with meaningful row/column identities. Do not reject a valid scientific matrix as a mere contact sheet.

### Truth and provenance

- Every picture has a source class, scientific job, provenance, and evidence role.
- Visible disclosure prevents contextual or generated imagery from being mistaken for results.
- Rights and attribution are resolved.
- No realistic placeholder, generated result-like content, fake interface, or fake deployment is present in a formal candidate.

### Editability and delivery

- Picture objects are independently selectable and replaceable.
- Logic, labels, frames, and arrows are native objects rather than flattened pixels.
- The object inventory agrees with the exact deck hash.
- Crops are undistorted; native pixels are sufficient at displayed size.
- No picture, label, or mask clips; no connector or arrowhead is obscured.
- PowerPoint rendering, not XML presence alone, confirms visibility.

### Reader tests

- **5 seconds:** the dominant claim and main path are visible before the reader decodes every image.
- **30 seconds:** the reader can state what each major picture represents and why it appears at that point in the workflow.
- **replacement test:** an author can swap a picture without rebuilding the logic layer.

## Vetoes

Fail or return for revision when:

1. a real-world grant/defense framework uses only one token picture despite multiple legitimate picture-bearing stages and gives no bounded reason;
2. pictures are duplicated, decorative, too small to decode, or unrelated to their host nodes;
3. the page reaches a count by fragmenting, repeating, or shrinking assets;
4. a contextual, public, or generated image can be mistaken for project evidence and lacks visible disclosure;
5. any source, rights, scientific job, evidence role, or replacement state is unresolved;
6. the complete figure or a stage is flattened when editability was requested;
7. labels, frames, connectors, or logic are baked into rasters without an explicit non-editable boundary;
8. a picture obscures a critical port, edge, branch condition, or boundary;
9. visual richness weakens the dominant path or final-size readability;
10. generated or simulated result-like content appears in a formal candidate.

Also return for revision when the composition review is omitted, or when avoidable empty regions and isolated tiny images leave the layout sparse despite available, relevant material and adequate final-size space. Record a specific repair or an evidence-backed exception; do not solve sparseness by shrinking labels, duplicating pictures or hiding connectors.

## Reusable composition pattern

For a field-to-decision framework, a useful mixed-visual pattern is:

```text
real scene / observed object
    -> multi-source data textures
    -> processing or mechanism schematic
    -> representative state/output
    -> field or human validation action
    -> governed decision / boundary
```

Native arrows, conditions, and labels carry the logic. Multiple independent picture objects make the inputs, states, actions, and outputs concrete. The figure is rich because every region contributes a different scientific job, not because every blank area is filled.
