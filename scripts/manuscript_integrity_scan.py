#!/usr/bin/env python3
"""Read-only heuristic scanner for manuscript integrity and language candidates.

The scanner never edits the source and never emits a submission PASS. Its output
must be adjudicated against the manuscript, evidence ledgers, and journal rules.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import zipfile
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Iterable
from xml.etree import ElementTree as ET


sys.dont_write_bytecode = True

SUPPORTED_TEXT = {".txt", ".md", ".markdown", ".tex", ".latex", ".typ"}
SUPPORTED = SUPPORTED_TEXT | {".docx", ".pdf"}
WORD_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"


PATTERNS: dict[str, re.Pattern[str]] = {
    "contrast_not_but": re.compile(r"(?:不是|并非).{0,45}?而是"),
    "contrast_different": re.compile(
        r"(?:和|与)[^，。；：]{1,35}?不同(?:之处|的是|，|。|；|：)|不同于|区别于"
    ),
    "not_only_but_also": re.compile(r"不仅.{0,45}?(?:而且|还|也)"),
    "from_to_rhetoric": re.compile(r"从.{1,30}?(?:走向|转向).{1,30}"),
    "meta_phrase": re.compile(r"值得注意的是|需要指出的是|不难发现|显而易见"),
    "summary_phrase": re.compile(r"综上所述|总体而言|综合来看|由此可见"),
    "empty_claim": re.compile(
        r"(?:充分|有力)?证明了|显著提升|有效解决|全面提升|深度协同|全方位|赋能|范式"
    ),
    "repeated_space": re.compile(r" {2,}"),
    "special_space": re.compile(r"[\u00a0\u1680\u2000-\u200f\u202f\u205f\u2060\u3000\ufeff]"),
    "space_between_chinese": re.compile(r"[\u3400-\u9fff] +[\u3400-\u9fff]"),
    "space_before_cn_punct": re.compile(r" +[，。；：！？、）】》]"),
    "space_after_open_punct": re.compile(r"[（【《] +"),
    "ascii_punct_in_chinese": re.compile(r"[\u3400-\u9fff][,:;!?][\u3400-\u9fff]"),
    "repeated_punct": re.compile(r"[，。；：！？、,.!?;:]{2,}"),
    "tab": re.compile(r"\t"),
}

ACRONYM = re.compile(r"(?<![A-Za-z0-9])([A-Z][A-Z0-9-]{1,11})(?![A-Za-z0-9])")
NUMBER_TOKEN = re.compile(
    r"(?<![\w.])[-+]?(?:\d+(?:\.\d+)?|\.\d+)\s*(?:%|％|[A-Za-zµμ°][A-Za-z0-9µμ°/·^._-]*)?"
)
LATEX_LABEL = re.compile(r"\\label\{([^}]+)\}")
LATEX_REF = re.compile(r"\\(?:ref|eqref|autoref|cref|Cref)\{([^}]+)\}")
LATEX_CITE = re.compile(r"\\cite\w*\{([^}]+)\}")
BIB_ENTRY = re.compile(r"@\w+\s*\{\s*([^,\s]+)\s*,", re.IGNORECASE)
LATEX_ASSET = re.compile(r"\\includegraphics(?:\[[^]]*\])?\{([^}]+)\}")
MARKDOWN_ASSET = re.compile(r"!\[[^]]*\]\(([^)\s]+)(?:\s+['\"][^'\"]*['\"])?\)")

GENERIC_OBJECTS: dict[str, re.Pattern[str]] = {
    "figure": re.compile(r"(?:图|Fig(?:ure)?\.?)[\s~]*([A-Za-z]?\d+(?:[-.]\d+)?)", re.IGNORECASE),
    "table": re.compile(r"(?:表|Table)[\s~]*([A-Za-z]?\d+(?:[-.]\d+)?)", re.IGNORECASE),
    "equation": re.compile(r"(?:式|公式|Eq(?:uation)?\.?)[\s~]*[（(]?([A-Za-z]?\d+(?:[-.]\d+)?)[）)]?", re.IGNORECASE),
}

DELIMITER_PAIRS = (("（", "）"), ("【", "】"), ("《", "》"), ("“", "”"), ("‘", "’"))


class ScanError(RuntimeError):
    """Expected input or extraction failure."""


@dataclass(frozen=True)
class Unit:
    locator: str
    text: str
    section: str
    kind: str
    source_file: str


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def sha256_path(path: Path) -> str:
    if path.is_file():
        return sha256_file(path)
    digest = hashlib.sha256()
    for item in sorted(
        (entry for entry in path.rglob("*") if entry.is_file()),
        key=lambda entry: entry.relative_to(path).as_posix(),
    ):
        digest.update(item.relative_to(path).as_posix().encode("utf-8"))
        digest.update(b"\0")
        digest.update(bytes.fromhex(sha256_file(item)))
        digest.update(b"\0")
    return digest.hexdigest()


def local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def xml_text(element: ET.Element) -> str:
    parts: list[str] = []
    for node in element.iter():
        name = local_name(node.tag)
        if name in {"t", "delText", "instrText"} and node.text:
            parts.append(node.text)
        elif name == "tab":
            parts.append("\t")
        elif name in {"br", "cr"}:
            parts.append("\n")
    return "".join(parts)


def paragraph_style(paragraph: ET.Element) -> str:
    style = paragraph.find(f"{{{WORD_NS}}}pPr/{{{WORD_NS}}}pStyle")
    if style is None:
        return ""
    return style.attrib.get(f"{{{WORD_NS}}}val", "")


def section_key(text: str) -> str | None:
    compact = re.sub(r"\s+", " ", text.strip())
    lower = compact.lower()
    checks = (
        ("abstract", ("摘要", "abstract")),
        ("keywords", ("关键词", "keywords", "key words")),
        ("introduction", ("引言", "绪论", "introduction")),
        ("methods", ("材料与方法", "研究方法", "方法", "methods", "methodology", "materials and methods")),
        ("results", ("实验结果", "研究结果", "结果", "results")),
        ("discussion", ("讨论", "discussion")),
        ("conclusion", ("结论", "结语", "conclusion", "conclusions")),
        ("references", ("参考文献", "references", "bibliography")),
        ("acknowledgements", ("致谢", "acknowledgements", "acknowledgments")),
    )
    stripped = re.sub(r"^[#\s]*", "", lower)
    stripped = re.sub(r"^(?:第?[一二三四五六七八九十\d]+[章节.]?|\d+(?:\.\d+)*[.)、]?)[\s]*", "", stripped)
    for key, names in checks:
        for name in names:
            if stripped == name or stripped.startswith(name + "：") or stripped.startswith(name + ":"):
                return key
    return None


def is_heading(unit: Unit) -> bool:
    text = unit.text.strip()
    if unit.kind == "heading":
        return True
    if re.match(r"^#{1,6}\s+", text):
        return True
    if re.match(r"^\\(?:part|chapter|section|subsection|subsubsection)\*?\{", text):
        return True
    return len(text) <= 80 and section_key(text) is not None


def assign_sections(units: list[Unit]) -> list[Unit]:
    current = "front_matter"
    output: list[Unit] = []
    for unit in units:
        candidate = section_key(unit.text)
        if candidate and (is_heading(unit) or current == "front_matter"):
            current = candidate
        output.append(Unit(unit.locator, unit.text, current, unit.kind, unit.source_file))
    return output


def read_docx(path: Path) -> tuple[list[Unit], str, list[str]]:
    units: list[Unit] = []
    boundaries = [
        "OOXML text extraction does not prove Word pagination, field updates, style correctness, or final rendering.",
        "Formula semantics and visual equation layout require contextual and rendered-page review.",
    ]
    with zipfile.ZipFile(path) as archive:
        names = set(archive.namelist())
        if "word/document.xml" not in names:
            raise ScanError("DOCX is missing word/document.xml")
        main_bytes = archive.read("word/document.xml")
        main = ET.fromstring(main_bytes)
        body = main.find(f".//{{{WORD_NS}}}body")
        if body is None:
            raise ScanError("DOCX document body is missing")
        paragraph_no = 0
        table_no = 0
        for child in list(body):
            name = local_name(child.tag)
            if name == "p":
                text = xml_text(child)
                if not text.strip():
                    continue
                paragraph_no += 1
                style = paragraph_style(child)
                if re.search(r"caption|题注", style, re.IGNORECASE):
                    kind = "caption"
                else:
                    kind = "heading" if re.search(r"heading|标题", style, re.IGNORECASE) else "paragraph"
                units.append(Unit(f"document:p{paragraph_no:04d}", text, "", kind, str(path)))
            elif name == "tbl":
                table_no += 1
                for row_no, row in enumerate(child.findall(f".//{{{WORD_NS}}}tr"), 1):
                    cells = []
                    for cell in row.findall(f"{{{WORD_NS}}}tc"):
                        cells.append(" ".join(xml_text(p).strip() for p in cell.findall(f".//{{{WORD_NS}}}p") if xml_text(p).strip()))
                    text = " | ".join(cells)
                    if text.strip(" |"):
                        units.append(Unit(f"document:table{table_no}:row{row_no}", text, "", "table", str(path)))

        extra_parts = [
            name
            for name in sorted(names)
            if re.fullmatch(r"word/(?:header\d+|footer\d+|footnotes|endnotes|comments)\.xml", name)
        ]
        for part in extra_parts:
            root = ET.fromstring(archive.read(part))
            for index, paragraph in enumerate(root.findall(f".//{{{WORD_NS}}}p"), 1):
                text = xml_text(paragraph)
                if text.strip():
                    units.append(Unit(f"{part}:p{index:04d}", text, "", "auxiliary", str(path)))

        if b"<w:ins" in main_bytes or b"<w:del" in main_bytes:
            boundaries.append("Tracked-change markup is present; accept/reject state and visible revisions require Word-level review.")
        if "word/comments.xml" in names:
            boundaries.append("Comments are present and must be adjudicated before clean submission packaging.")
    return assign_sections(units), "docx-ooxml", boundaries


def strip_latex_comment(line: str) -> str:
    output: list[str] = []
    for index, char in enumerate(line):
        if char == "%" and (index == 0 or line[index - 1] != "\\"):
            break
        output.append(char)
    return "".join(output)


def text_units(path: Path, *, root: Path | None = None) -> list[Unit]:
    try:
        lines = path.read_text(encoding="utf-8-sig", errors="strict").splitlines()
    except UnicodeError as exc:
        raise ScanError(f"Text input is not strict UTF-8/UTF-8-SIG: {path}: {exc}") from exc
    units: list[Unit] = []
    base = root or path.parent
    label = path.relative_to(base).as_posix() if root and path.is_relative_to(root) else path.name
    for line_no, raw in enumerate(lines, 1):
        text = strip_latex_comment(raw) if path.suffix.lower() in {".tex", ".latex"} else raw
        if not text.strip() and not raw.endswith(" "):
            continue
        kind = "heading" if re.match(r"^#{1,6}\s+|^\\(?:part|chapter|section|subsection|subsubsection)\*?\{", text.strip()) or (path.suffix.lower() == ".typ" and re.match(r"^=+\s+", text.strip())) else "line"
        units.append(Unit(f"{label}:line{line_no}", text, "", kind, str(path)))
    return units


def read_text_source(path: Path) -> tuple[list[Unit], str, list[str]]:
    if path.is_dir():
        tex_files = sorted(entry for entry in path.rglob("*") if entry.is_file() and entry.suffix.lower() in {".tex", ".typ"})
        if not tex_files:
            raise ScanError("A source directory must contain at least one .tex or .typ file")
        units: list[Unit] = []
        for item in tex_files:
            units.extend(text_units(item, root=path))
        boundaries = [
            "LaTeX source checks do not replace compilation, bibliography validation, or rendered-PDF inspection.",
            "Custom macros may hide semantic text or references from the heuristic scanner.",
        ]
        if any(p.suffix.lower() == ".typ" for p in tex_files):
            boundaries.append("Typst source is not evaluated; imports, expressions and references need compiler/PDF checks.")
        method = "latex-tree-utf8" if all(p.suffix.lower() == ".tex" for p in tex_files) else "typst-or-mixed-tree-utf8"
        return assign_sections(units), method, boundaries
    units = assign_sections(text_units(path))
    if path.suffix.lower() == ".typ":
        return units, "typst-source-utf8", ["Typst source-only heuristic scan; imports, evaluated expressions, labels and references require Typst compilation and PDF review. No semantic/compile/page PASS is inferred."]
    return units, f"{path.suffix.lower().lstrip('.')}-utf8", [
        "Plain/source-text extraction does not establish final layout or semantic correctness."
    ]


def read_pdf(path: Path) -> tuple[list[Unit], str, list[str]]:
    boundaries = [
        "PDF text extraction can change reading order, hyphenation, symbols, equations, and spaces.",
        "Page-level conclusions require full PDF rendering and visual inspection.",
    ]
    try:
        import fitz  # type: ignore

        document = fitz.open(path)
        units = []
        for page_no, page in enumerate(document, 1):
            for block_no, block in enumerate(page.get_text("blocks"), 1):
                text = str(block[4]).strip()
                if text:
                    units.append(Unit(f"page{page_no}:block{block_no}", text, "", "pdf_block", str(path)))
        return assign_sections(units), "pdf-pymupdf", boundaries
    except ImportError:
        pass
    except Exception as exc:
        raise ScanError(f"PyMuPDF could not extract the PDF: {exc}") from exc
    try:
        from pypdf import PdfReader  # type: ignore

        reader = PdfReader(str(path))
        units = []
        for page_no, page in enumerate(reader.pages, 1):
            for paragraph_no, text in enumerate((page.extract_text() or "").splitlines(), 1):
                if text.strip():
                    units.append(Unit(f"page{page_no}:line{paragraph_no}", text, "", "pdf_line", str(path)))
        return assign_sections(units), "pdf-pypdf", boundaries
    except ImportError as exc:
        raise ScanError("PDF extraction requires PyMuPDF (fitz) or pypdf; use the pdf Skill/rendering workflow") from exc
    except Exception as exc:
        raise ScanError(f"pypdf could not extract the PDF: {exc}") from exc


def read_source(source: str) -> tuple[list[Unit], dict[str, Any]]:
    if source == "-":
        units = [Unit(f"stdin:line{index}", text, "", "line", "stdin") for index, text in enumerate(sys.stdin.read().splitlines(), 1) if text.strip()]
        return assign_sections(units), {
            "path": "stdin",
            "sha256": None,
            "format": "plain-text",
            "extraction_method": "stdin",
            "boundaries": ["stdin has no recoverable source-path hash or layout surface."],
        }
    path = Path(source).expanduser().resolve()
    if not path.exists():
        raise ScanError(f"Source does not exist: {path}")
    if path.is_dir():
        units, method, boundaries = read_text_source(path)
        source_format = "latex-directory" if method == "latex-tree-utf8" else "typst-or-mixed-directory"
    else:
        suffix = path.suffix.lower()
        if suffix not in SUPPORTED:
            raise ScanError(f"Unsupported source type {suffix!r}; expected one of {sorted(SUPPORTED)}")
        if suffix == ".docx":
            units, method, boundaries = read_docx(path)
        elif suffix == ".pdf":
            units, method, boundaries = read_pdf(path)
        else:
            units, method, boundaries = read_text_source(path)
        source_format = suffix.lstrip(".")
    return units, {
        "path": str(path),
        "sha256": sha256_path(path),
        "format": source_format,
        "extraction_method": method,
        "boundaries": boundaries,
    }


def excerpt(text: str, start: int = 0, end: int | None = None, radius: int = 36) -> str:
    actual_end = len(text) if end is None else end
    left = max(0, start - radius)
    right = min(len(text), actual_end + radius)
    return re.sub(r"\s+", " ", text[left:right]).strip()


def add_finding(findings: list[dict[str, Any]], unit: Unit, kind: str, evidence: str, *, start: int = 0, end: int | None = None) -> None:
    findings.append(
        {
            "type": kind,
            "evidence_class": evidence,
            "locator": unit.locator,
            "section": unit.section,
            "excerpt": excerpt(unit.text, start, end),
        }
    )


def acronym_defined(text: str, token: str) -> bool:
    escaped = re.escape(token)
    english = re.compile(
        rf"[A-Za-z][A-Za-z0-9-]*(?:\s+[A-Za-z][A-Za-z0-9-]*){{1,12}}\s*[（(]\s*{escaped}\s*[）)]",
        re.IGNORECASE,
    )
    bilingual = re.compile(
        rf"[\u3400-\u9fff]{{2,40}}[（(][^）)]*[A-Za-z][^）)]*[，,]\s*{escaped}\s*[）)]",
        re.IGNORECASE,
    )
    return bool(english.search(text) or bilingual.search(text))


def scan_acronyms(units: list[Unit]) -> list[dict[str, Any]]:
    occurrences: dict[str, list[Unit]] = defaultdict(list)
    for unit in units:
        for match in ACRONYM.finditer(unit.text):
            occurrences[match.group(1)].append(unit)
    rows: list[dict[str, Any]] = []
    for token, items in sorted(occurrences.items(), key=lambda pair: units.index(pair[1][0])):
        first = items[0]
        abstract = next((unit for unit in items if unit.section == "abstract"), None)
        body = next((unit for unit in items if unit.section not in {"abstract", "front_matter", "references"}), None)
        rows.append(
            {
                "token": token,
                "count": len(items),
                "first": first.locator,
                "first_section": first.section,
                "defined_at_first": acronym_defined(first.text, token),
                "first_abstract": abstract.locator if abstract else None,
                "defined_at_first_abstract": acronym_defined(abstract.text, token) if abstract else None,
                "first_body": body.locator if body else None,
                "defined_at_first_body": acronym_defined(body.text, token) if body else None,
                "note": "Candidate only; verify field/journal exemptions and independent abstract/body expansion.",
            }
        )
    return rows


def scan_delimiters(units: Iterable[Unit], findings: list[dict[str, Any]]) -> None:
    for unit in units:
        mismatches = [f"{left}{right}:{unit.text.count(left)}/{unit.text.count(right)}" for left, right in DELIMITER_PAIRS if unit.text.count(left) != unit.text.count(right)]
        ascii_open = len(re.findall(r"(?<!\\)\(", unit.text))
        ascii_close = len(re.findall(r"(?<!\\)\)", unit.text))
        if ascii_open != ascii_close:
            mismatches.append(f"():{ascii_open}/{ascii_close}")
        if mismatches:
            add_finding(findings, unit, "unbalanced_delimiter_candidate", "heuristic")
            findings[-1]["detail"] = mismatches


def scan_cross_references(units: list[Unit], findings: list[dict[str, Any]]) -> dict[str, Any]:
    generic: dict[str, dict[str, list[dict[str, str]]]] = {}
    for object_kind, pattern in GENERIC_OBJECTS.items():
        declarations: dict[str, list[dict[str, str]]] = defaultdict(list)
        references: dict[str, list[dict[str, str]]] = defaultdict(list)
        first_order: list[str] = []
        for unit in units:
            stripped = unit.text.strip()
            for match in pattern.finditer(unit.text):
                object_id = match.group(1)
                record = {"locator": unit.locator, "section": unit.section}
                starts_with_object = bool(pattern.match(stripped))
                remainder = stripped[match.end() :].lstrip(" ：:.-—") if starts_with_object else ""
                prose_verb = re.match(r"(?:显示|表明|给出|展示|说明|可见|中|为|比较|列出|presents?|shows?|illustrates?)", remainder, re.IGNORECASE)
                is_caption = object_kind in {"figure", "table"} and (
                    unit.kind == "caption"
                    or (starts_with_object and len(stripped) <= 220 and not prose_verb)
                )
                if is_caption:
                    declarations[object_id].append(record)
                else:
                    references[object_id].append(record)
                    if object_id not in first_order:
                        first_order.append(object_id)
        for object_id in sorted(set(references) - set(declarations)):
            unit = next(unit for unit in units if unit.locator == references[object_id][0]["locator"])
            add_finding(findings, unit, f"{object_kind}_reference_without_detected_object", "heuristic")
            findings[-1]["object_id"] = object_id
        for object_id in sorted(set(declarations) - set(references)):
            unit = next(unit for unit in units if unit.locator == declarations[object_id][0]["locator"])
            add_finding(findings, unit, f"{object_kind}_object_without_body_reference", "heuristic")
            findings[-1]["object_id"] = object_id
        numeric_order = [int(match.group(0)) for item in first_order if (match := re.search(r"\d+", item))]
        if len(numeric_order) > 1 and numeric_order != sorted(numeric_order):
            unit = next(unit for unit in units if unit.locator == references[first_order[0]][0]["locator"])
            add_finding(findings, unit, f"{object_kind}_first_reference_order_candidate", "heuristic")
            findings[-1]["observed_order"] = first_order
        generic[object_kind] = {
            "declarations": [{"id": key, "locations": value} for key, value in sorted(declarations.items())],
            "references": [{"id": key, "locations": value} for key, value in sorted(references.items())],
            "first_reference_order": first_order,
        }

    labels: dict[str, list[str]] = defaultdict(list)
    refs: dict[str, list[str]] = defaultdict(list)
    citations: dict[str, list[str]] = defaultdict(list)
    for unit in units:
        for match in LATEX_LABEL.finditer(unit.text):
            labels[match.group(1)].append(unit.locator)
        for match in LATEX_REF.finditer(unit.text):
            refs[match.group(1)].append(unit.locator)
        for match in LATEX_CITE.finditer(unit.text):
            for key in (item.strip() for item in match.group(1).split(",")):
                if key:
                    citations[key].append(unit.locator)
    for key in sorted(set(refs) - set(labels)):
        unit = next(unit for unit in units if unit.locator == refs[key][0])
        add_finding(findings, unit, "latex_reference_missing_label", "deterministic")
        findings[-1]["label"] = key
    for key in sorted(set(labels) - set(refs)):
        unit = next(unit for unit in units if unit.locator == labels[key][0])
        add_finding(findings, unit, "latex_label_without_reference_candidate", "heuristic")
        findings[-1]["label"] = key

    bib_keys: dict[str, list[str]] = defaultdict(list)
    source_files = sorted({Path(unit.source_file) for unit in units if unit.source_file not in {"stdin"}})
    if citations and any(path.suffix.lower() in {".tex", ".latex"} for path in source_files):
        common = Path(source_files[0]).parent
        if len(source_files) > 1:
            try:
                common = Path(__import__("os").path.commonpath([str(path) for path in source_files]))
            except ValueError:
                pass
        for bib_path in sorted(common.rglob("*.bib")) if common.is_dir() else []:
            try:
                text = bib_path.read_text(encoding="utf-8-sig", errors="strict")
            except (OSError, UnicodeError):
                continue
            for match in BIB_ENTRY.finditer(text):
                bib_keys[match.group(1)].append(str(bib_path))
    for key in sorted(set(citations) - set(bib_keys)):
        unit = next(unit for unit in units if unit.locator == citations[key][0])
        add_finding(findings, unit, "latex_citation_missing_bib_entry", "deterministic" if bib_keys else "heuristic")
        findings[-1]["citation_key"] = key

    return {
        "generic": generic,
        "latex": {
            "labels": dict(sorted(labels.items())),
            "references": dict(sorted(refs.items())),
            "citations": dict(sorted(citations.items())),
            "bibliography_keys": dict(sorted(bib_keys.items())),
        },
    }


def resolve_asset(base_file: Path, value: str) -> bool:
    if re.match(r"^(?:https?|data):", value, re.IGNORECASE):
        return True
    candidate = (base_file.parent / value).resolve()
    if candidate.exists():
        return True
    if not candidate.suffix:
        return any(candidate.with_suffix(extension).exists() for extension in (".pdf", ".png", ".jpg", ".jpeg", ".tif", ".tiff", ".eps", ".svg"))
    return False


def scan_assets(units: list[Unit], findings: list[dict[str, Any]]) -> None:
    for unit in units:
        if unit.source_file == "stdin":
            continue
        base = Path(unit.source_file)
        for pattern in (LATEX_ASSET, MARKDOWN_ASSET):
            for match in pattern.finditer(unit.text):
                if not resolve_asset(base, match.group(1)):
                    add_finding(findings, unit, "missing_linked_asset", "deterministic", start=match.start(), end=match.end())
                    findings[-1]["asset"] = match.group(1)


def load_contract(path_value: str | None) -> dict[str, Any] | None:
    if not path_value:
        return None
    path = Path(path_value).expanduser().resolve()
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig", errors="strict"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ScanError(f"Cannot read contract JSON: {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise ScanError("Contract root must be a JSON object")
    for key in ("abbreviations", "terms", "protected_facts"):
        if key in data and not isinstance(data[key], list):
            raise ScanError(f"Contract field {key!r} must be a list")
    return data


def locate_text(units: list[Unit], needle: str, *, case_sensitive: bool = True, section: str | None = None) -> list[Unit]:
    found = []
    target = needle if case_sensitive else needle.casefold()
    for unit in units:
        if section and unit.section != section:
            continue
        haystack = unit.text if case_sensitive else unit.text.casefold()
        if target in haystack:
            found.append(unit)
    return found


def apply_contract(units: list[Unit], contract: dict[str, Any] | None, findings: list[dict[str, Any]]) -> dict[str, Any]:
    if not contract:
        return {"provided": False, "checks": [], "violations": 0}
    checks: list[dict[str, Any]] = []
    violation_count = 0
    for item in contract.get("abbreviations", []):
        if not isinstance(item, dict) or not str(item.get("short", "")).strip():
            raise ScanError("Each abbreviation contract requires a non-empty short value")
        short = str(item["short"])
        hits = [unit for unit in units if re.search(rf"(?<![A-Za-z0-9]){re.escape(short)}(?![A-Za-z0-9])", unit.text)]
        status = "NOT_PRESENT"
        if hits:
            if item.get("exempt") is True:
                status = "EXEMPT"
            else:
                first = hits[0]
                full_en = str(item.get("full_en", "")).strip()
                full_zh = str(item.get("full_zh", "")).strip()
                en_ok = not full_en or full_en.casefold() in first.text.casefold()
                zh_ok = not full_zh or full_zh in first.text
                status = "PASS" if en_ok and zh_ok else "FAIL"
                if status == "FAIL":
                    add_finding(findings, first, "abbreviation_first_definition_contract", "deterministic")
                    findings[-1].update({"token": short, "required_full_en": full_en or None, "required_full_zh": full_zh or None})
                    violation_count += 1
        elif item.get("required") is True:
            status = "FAIL"
            synthetic = units[0] if units else Unit("source", "", "front_matter", "source", "source")
            add_finding(findings, synthetic, "required_abbreviation_missing", "deterministic")
            findings[-1]["token"] = short
            violation_count += 1
        checks.append({"kind": "abbreviation", "id": short, "status": status, "occurrences": len(hits)})

    for item in contract.get("terms", []):
        if not isinstance(item, dict) or not str(item.get("canonical", "")).strip():
            raise ScanError("Each term contract requires a non-empty canonical value")
        canonical = str(item["canonical"])
        case_sensitive = bool(item.get("case_sensitive", True))
        canonical_hits = locate_text(units, canonical, case_sensitive=case_sensitive)
        variants = item.get("variants", [])
        if not isinstance(variants, list):
            raise ScanError(f"Term variants for {canonical!r} must be a list")
        variant_hits = 0
        for variant in variants:
            for unit in locate_text(units, str(variant), case_sensitive=case_sensitive):
                add_finding(findings, unit, "terminology_variant_contract", "deterministic")
                findings[-1].update({"canonical": canonical, "variant": str(variant)})
                variant_hits += 1
                violation_count += 1
        checks.append({"kind": "term", "id": canonical, "status": "FAIL" if variant_hits else "PASS", "canonical_occurrences": len(canonical_hits), "variant_occurrences": variant_hits})

    for item in contract.get("protected_facts", []):
        if not isinstance(item, dict) or not str(item.get("id", "")).strip():
            raise ScanError("Each protected fact contract requires a non-empty id")
        fact_id = str(item["id"])
        canonical = item.get("canonical", [])
        forbidden = item.get("forbidden_variants", [])
        required_sections = item.get("required_sections", [])
        if not all(isinstance(value, list) for value in (canonical, forbidden, required_sections)):
            raise ScanError(f"Protected fact {fact_id!r} fields must be lists")
        failures = 0
        for value in forbidden:
            for unit in locate_text(units, str(value), case_sensitive=True):
                add_finding(findings, unit, "protected_fact_forbidden_variant", "deterministic")
                findings[-1].update({"fact_id": fact_id, "forbidden_value": str(value)})
                failures += 1
        for section in required_sections:
            present = any(locate_text(units, str(value), case_sensitive=True, section=str(section)) for value in canonical)
            if not present:
                synthetic = next((unit for unit in units if unit.section == str(section)), units[0] if units else Unit("source", "", str(section), "source", "source"))
                add_finding(findings, synthetic, "protected_fact_missing_required_section", "deterministic")
                findings[-1].update({"fact_id": fact_id, "required_section": str(section), "canonical": canonical})
                failures += 1
        violation_count += failures
        checks.append({"kind": "protected_fact", "id": fact_id, "status": "FAIL" if failures else "PASS", "violations": failures})
    return {"provided": True, "checks": checks, "violations": violation_count}


def numeric_inventory(units: list[Unit]) -> list[dict[str, Any]]:
    occurrences: dict[str, list[str]] = defaultdict(list)
    sections: dict[str, set[str]] = defaultdict(set)
    for unit in units:
        for match in NUMBER_TOKEN.finditer(unit.text):
            token = re.sub(r"\s+", "", match.group(0))
            if not (re.search(r"[.%％A-Za-zµμ°]", token) or len(re.sub(r"\D", "", token)) >= 2):
                continue
            if len(occurrences[token]) < 20:
                occurrences[token].append(unit.locator)
            sections[token].add(unit.section)
    return [
        {"token": token, "count": len(locations), "locations": locations, "sections": sorted(sections[token])}
        for token, locations in sorted(occurrences.items(), key=lambda pair: (-len(pair[1]), pair[0]))
    ]


def scan(units: list[Unit], source_meta: dict[str, Any], contract: dict[str, Any] | None) -> dict[str, Any]:
    findings: list[dict[str, Any]] = []
    for unit in units:
        for name, pattern in PATTERNS.items():
            for match in pattern.finditer(unit.text):
                if name == "repeated_space" and match.start() == 0 and Path(unit.source_file).suffix.lower() in SUPPORTED_TEXT:
                    continue
                evidence = "heuristic" if name in {"contrast_not_but", "contrast_different", "not_only_but_also", "from_to_rhetoric", "meta_phrase", "summary_phrase", "empty_claim", "ascii_punct_in_chinese", "repeated_punct"} else "deterministic_candidate"
                add_finding(findings, unit, name, evidence, start=match.start(), end=match.end())
        if unit.text.endswith(" "):
            add_finding(findings, unit, "trailing_space", "deterministic_candidate", start=max(0, len(unit.text) - 1))
    scan_delimiters(units, findings)
    scan_assets(units, findings)
    cross_references = scan_cross_references(units, findings)
    contract_result = apply_contract(units, contract, findings)
    acronyms = scan_acronyms(units)
    acronym_review = sum(
        1
        for row in acronyms
        if row["defined_at_first"] is False
        or row["defined_at_first_abstract"] is False
        or row["defined_at_first_body"] is False
    )
    section_counts = Counter(unit.section for unit in units)
    type_counts = Counter(item["type"] for item in findings)
    return {
        "schema_version": "1.0",
        "tool": "manuscript-integrity-scan",
        "source": source_meta,
        "decision": "CANDIDATES_FOUND" if findings or acronym_review else "NO_HEURISTIC_CANDIDATES",
        "warning": "This is a read-only candidate inventory, not an error verdict or submission PASS. Contextual and rendered-page review remain mandatory.",
        "summary": {
            "units_scanned": len(units),
            "sections": dict(sorted(section_counts.items())),
            "findings": len(findings),
            "finding_types": dict(sorted(type_counts.items())),
            "acronyms": len(acronyms),
            "acronyms_needing_review": acronym_review,
            "contract_violations": contract_result["violations"],
        },
        "findings": findings,
        "acronyms": acronyms,
        "cross_references": cross_references,
        "numeric_inventory": numeric_inventory(units),
        "contract": contract_result,
        "manual_review_required": [
            "formula necessity, section goal, symbol semantics, dimensions/units, and code parity",
            "protected-fact meaning, denominator, rounding, and claim-strength propagation",
            "abbreviation exemptions and independent abstract/body rules",
            "terminology meaning and specialist spelling against authoritative sources",
            "figure/table/caption truthfulness and source-data parity",
            "citation semantic support, originality, ethics, and journal-specific rules",
            "all page-layout and embedded-figure conclusions from controlled rendering",
        ],
    }


def markdown(report: dict[str, Any]) -> str:
    summary = report["summary"]
    lines = [
        "# Manuscript integrity scan",
        "",
        f"**Decision:** `{report['decision']}` (candidate inventory only; never a submission PASS)",
        "",
        report["warning"],
        "",
        "## Source and scope",
        "",
        f"- Path: `{report['source']['path']}`",
        f"- SHA-256: `{report['source']['sha256'] or 'UNAVAILABLE'}`",
        f"- Format/extraction: `{report['source']['format']}` / `{report['source']['extraction_method']}`",
        f"- Units scanned: {summary['units_scanned']}",
        f"- Findings: {summary['findings']}",
        f"- Acronyms needing review: {summary['acronyms_needing_review']}",
        f"- Contract violations: {summary['contract_violations']}",
        "",
        "Extraction boundaries:",
        "",
    ]
    lines.extend(f"- {item}" for item in report["source"]["boundaries"])
    lines.extend(["", "## Findings", "", "| Type | Evidence | Section | Locator | Excerpt |", "|---|---|---|---|---|"])
    for item in report["findings"]:
        safe = str(item["excerpt"]).replace("|", "\\|")
        lines.append(f"| {item['type']} | {item['evidence_class']} | {item['section']} | `{item['locator']}` | {safe} |")
    if not report["findings"]:
        lines.append("| — | — | — | — | No matched candidates |")
    lines.extend(["", "## Abbreviation first occurrences", "", "| Token | Count | First | Defined | Abstract | Body |", "|---|---:|---|---|---|---|"])
    for item in report["acronyms"]:
        lines.append(
            f"| {item['token']} | {item['count']} | `{item['first']}` | {item['defined_at_first']} | "
            f"{item['first_abstract'] or '—'} / {item['defined_at_first_abstract']} | "
            f"{item['first_body'] or '—'} / {item['defined_at_first_body']} |"
        )
    if not report["acronyms"]:
        lines.append("| — | — | — | — | — | — |")
    lines.extend(["", "## Manual review still required", ""])
    lines.extend(f"- {item}" for item in report["manual_review_required"])
    return "\n".join(lines) + "\n"


def write_output(path_value: str, content: str, source_path: str) -> None:
    path = Path(path_value).expanduser().resolve()
    if path.exists():
        raise ScanError(f"Refusing to overwrite existing report: {path}")
    if not path.parent.is_dir():
        raise ScanError(f"Report parent directory does not exist: {path.parent}")
    if source_path != "stdin" and path == Path(source_path).resolve():
        raise ScanError("Report path cannot equal the source path")
    path.write_text(content, encoding="utf-8", newline="\n")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", help="DOCX/PDF/Markdown/LaTeX/text path, complete LaTeX directory, or - for stdin")
    parser.add_argument("--contract", help="Optional UTF-8 JSON abbreviation/term/protected-fact contract")
    parser.add_argument("--format", choices=("markdown", "json"), default="markdown")
    parser.add_argument("--output", help="New report path; existing files are never overwritten")
    args = parser.parse_args()
    try:
        units, source_meta = read_source(args.source)
        contract = load_contract(args.contract)
        report = scan(units, source_meta, contract)
        content = json.dumps(report, ensure_ascii=False, indent=2) + "\n" if args.format == "json" else markdown(report)
        if args.output:
            write_output(args.output, content, source_meta["path"])
            print(f"WROTE {Path(args.output).expanduser().resolve()}")
        else:
            print(content, end="")
        return 0
    except ScanError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
