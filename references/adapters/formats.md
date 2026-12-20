# Source and render adapters

| Source | Candidate scan | Specialist input | Render/QA boundary |
|---|---|---|---|
| DOCX | bundled OOXML extraction | documents; paper-audit consumes a rendered PDF with anchor mapping | Preserve paragraph/table anchors; inspect actual pages |
| PDF | bundled PyMuPDF/pypdf extraction when installed | pdf / paper-audit | Text order and equations can change; no source-style claims |
| Markdown/text | bundled UTF-8 scan | contextual specialist review; convert to PDF if paper-audit CLI requires it | No page gate until a real output layout exists |
| LaTeX | bundled source/tree scan | paper-audit / latex-paper-en | Freeze complete source tree, compile and check bibliography/PDF |
| Typst | bundled UTF-8 source candidate scan | paper-audit; Typst compiler for evaluated output | Source scan does not evaluate imports, expressions or references; retain compiled PDF and source mappings |

For conversion, create a new derivative with source hash, command/tool, output hash and an `anchor_map` mapping original paragraphs/sections/pages to review anchors. Give the original source as authority and derivative as an adapter. Never overwrite a frozen source or infer a source-only defect from PDF extraction.

No format is fully accepted merely because its suffix is supported. Report missing compiler, fonts, extraction library or rendering capability at the requested surface; continue checks possible without it. Do not silently label a converted Markdown draft as an inspected Word document.

Dependency roots are discovered by the resolver; duplicate skill names require one selected path per run. Pin the selected SKILL.md plus the actual references/scripts used in the module request or full dispatch. Changing a bound file requires rechecking affected work; do not silently rewrite historical hashes.
