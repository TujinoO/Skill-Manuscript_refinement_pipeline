#!/usr/bin/env python3
"""Validate a formal manuscript-figure build manifest without network access.

The validator checks source classes, frozen hashes, producer identity, output
provenance, logic-contract evidence, comparison geometry, and PowerPoint-native
QA binding. It does not judge scientific correctness or visual quality; those
remain independent-review tasks. The script never edits figure sources or exports.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import struct
import sys
from pathlib import Path
from typing import Any


SCHEMA_VERSION = "1.0"
PIPELINE = "manuscript-refinement-pipeline"
FIGURE_KINDS = {
    "architecture_pptx",
    "workflow_pptx",
    "quantitative",
    "qualitative",
    "map",
    "mixed",
    "graphical_abstract",
}
SUBMISSION_STATUSES = {"formal_candidate", "prototype"}
SOURCE_MODES = {
    "measured",
    "source-derived",
    "numerical-simulation",
    "author-verified-conceptual",
    "generated-concept",
    "simulated",
    "layout-placeholder",
}
EMPIRICAL_SOURCE_MODES = {"measured", "source-derived", "numerical-simulation"}  # Evidence-bearing, not necessarily measured.
NON_EVIDENCE_SOURCE_MODES = {
    "author-verified-conceptual",
    "generated-concept",
    "simulated",
    "layout-placeholder",
}
PRODUCER_SKILLS = {"research-figure-design", "nature-figure", "matlab"}
HEX64 = re.compile(r"[0-9a-f]{64}")


class ValidationFailure(RuntimeError):
    pass


def hash_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def hash_path(path: Path) -> str:
    if path.is_file():
        return hash_file(path)
    if not path.is_dir():
        raise ValidationFailure(f"Referenced path does not exist: {path}")
    digest = hashlib.sha256()
    files = sorted(
        (entry for entry in path.rglob("*") if entry.is_file()),
        key=lambda entry: entry.relative_to(path).as_posix(),
    )
    for entry in files:
        digest.update(entry.relative_to(path).as_posix().encode("utf-8"))
        digest.update(b"\0")
        digest.update(bytes.fromhex(hash_file(entry)))
        digest.update(b"\0")
    return digest.hexdigest()


def read_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8", errors="strict"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ValidationFailure(f"Cannot read strict UTF-8 JSON {path}: {exc}") from exc


def absolute_path(value: Any, *, label: str, errors: list[str]) -> Path | None:
    if not isinstance(value, str) or not value.strip():
        errors.append(f"{label}.path must be a non-empty absolute path")
        return None
    path = Path(value)
    if not path.is_absolute():
        errors.append(f"{label}.path must be absolute: {value}")
        return None
    return path.resolve()


def verify_reference(
    value: Any,
    *,
    label: str,
    errors: list[str],
    require_file: bool = False,
) -> Path | None:
    if not isinstance(value, dict):
        errors.append(f"{label} must be an object with path and sha256")
        return None
    path = absolute_path(value.get("path"), label=label, errors=errors)
    digest = value.get("sha256")
    if not isinstance(digest, str) or not HEX64.fullmatch(digest):
        errors.append(f"{label}.sha256 must be lowercase 64-hex")
    if path is None:
        return None
    if not path.exists():
        errors.append(f"{label}.path does not exist: {path}")
        return path
    if require_file and not path.is_file():
        errors.append(f"{label}.path must be a file: {path}")
        return path
    try:
        actual = hash_path(path)
    except (OSError, ValidationFailure) as exc:
        errors.append(f"{label} cannot be hashed: {exc}")
        return path
    if isinstance(digest, str) and HEX64.fullmatch(digest) and digest != actual:
        errors.append(f"{label}.sha256 mismatch: expected {digest}, actual {actual}")
    return path


def png_dimensions(path: Path) -> tuple[int, int] | None:
    try:
        with path.open("rb") as handle:
            header = handle.read(24)
    except OSError:
        return None
    if len(header) < 24 or header[:8] != b"\x89PNG\r\n\x1a\n" or header[12:16] != b"IHDR":
        return None
    return struct.unpack(">II", header[16:24])


def validate_image_record(value: Any, *, label: str, errors: list[str]) -> tuple[Path | None, int | None, int | None]:
    path = verify_reference(value, label=label, errors=errors, require_file=True)
    if not isinstance(value, dict):
        return path, None, None
    width = value.get("width_px")
    height = value.get("height_px")
    if not isinstance(width, int) or width <= 0 or not isinstance(height, int) or height <= 0:
        errors.append(f"{label} requires positive integer width_px and height_px")
        return path, None, None
    if path and path.is_file():
        actual = png_dimensions(path)
        if actual is None:
            errors.append(f"{label}.path must be a decodable PNG for deterministic dimension checking")
        elif actual != (width, height):
            errors.append(f"{label} dimensions mismatch: declared {width}x{height}, actual {actual[0]}x{actual[1]}")
    return path, width, height


def validate_skill_identity(value: Any, errors: list[str]) -> str | None:
    if not isinstance(value, dict):
        errors.append("producer must be an object")
        return None
    skill = value.get("skill")
    if skill not in PRODUCER_SKILLS:
        errors.append("producer.skill must be research-figure-design, nature-figure or matlab")
    path = verify_reference(
        {"path": value.get("skill_path"), "sha256": value.get("skill_sha256")},
        label="producer.skill",
        errors=errors,
        require_file=True,
    )
    if path and path.name != "SKILL.md":
        errors.append("producer.skill_path must point to SKILL.md")
    if path and path.is_file() and isinstance(skill, str):
        try:
            text = path.read_text(encoding="utf-8", errors="strict")
        except (OSError, UnicodeError) as exc:
            errors.append(f"producer.skill_path cannot be read: {exc}")
        else:
            match = re.search(r"(?m)^name\s*:\s*['\"]?([a-z0-9-]+)", text)
            if not match or match.group(1) != skill:
                errors.append("producer.skill does not match the selected SKILL.md frontmatter")
    return skill if isinstance(skill, str) else None


def validate_sources(
    values: Any,
    *,
    formal: bool,
    figure_kind: str | None,
    errors: list[str],
    warnings: list[str],
) -> int:
    if not isinstance(values, list) or not values:
        errors.append("sources must be a non-empty array")
        return 0
    seen: set[str] = set()
    empirical_count = 0
    for index, source in enumerate(values):
        label = f"sources[{index}]"
        if not isinstance(source, dict):
            errors.append(f"{label} must be an object")
            continue
        source_id = source.get("id")
        if not isinstance(source_id, str) or not source_id.strip():
            errors.append(f"{label}.id is required")
        elif source_id in seen:
            errors.append(f"duplicate source id: {source_id}")
        else:
            seen.add(source_id)
        verify_reference(source, label=label, errors=errors)
        mode = source.get("source_mode")
        if mode not in SOURCE_MODES:
            errors.append(f"{label}.source_mode is invalid")
            continue
        if mode == "numerical-simulation":
            simulation = source.get("simulation")
            if not isinstance(simulation, dict):
                errors.append(f"{label} numerical-simulation requires reproducibility and disclosure metadata")
            else:
                for key in ("code", "configuration"):
                    verify_reference(simulation.get(key), label=f"{label}.simulation.{key}", errors=errors)
                for key in ("seed_policy", "assumptions", "validation", "claim_boundary", "disclosure_location"):
                    if not isinstance(simulation.get(key), str) or not simulation[key].strip():
                        errors.append(f"{label}.simulation.{key} is required")
        counts = source.get("counts_toward_density")
        replacement = source.get("replacement_required")
        if not isinstance(counts, bool):
            errors.append(f"{label}.counts_toward_density must be boolean")
        if not isinstance(replacement, bool):
            errors.append(f"{label}.replacement_required must be boolean")
        if not isinstance(source.get("scientific_role"), str) or not source.get("scientific_role", "").strip():
            errors.append(f"{label}.scientific_role is required")
        claim_ids = source.get("claim_ids")
        if not isinstance(claim_ids, list) or not all(isinstance(item, str) and item.strip() for item in claim_ids):
            errors.append(f"{label}.claim_ids must be an array of non-empty strings")
        if mode in EMPIRICAL_SOURCE_MODES:
            empirical_count += 1
            if mode == "source-derived" and str(source.get("transformation", "")).strip().lower() in {"", "none"}:
                errors.append(f"{label} source-derived evidence requires a documented transformation")
        if mode in NON_EVIDENCE_SOURCE_MODES and counts is not False:
            errors.append(f"{label} non-evidence source mode cannot count toward density")
        if mode == "generated-concept":
            if source.get("author_verified") is not True:
                errors.append(f"{label} generated-concept requires author_verified=true")
            if not isinstance(source.get("disclosure_location"), str) or not source.get("disclosure_location", "").strip():
                errors.append(f"{label} generated-concept requires disclosure_location")
            if figure_kind not in {"architecture_pptx", "workflow_pptx", "graphical_abstract", "mixed"}:
                errors.append(f"{label} generated-concept is not allowed for figure_kind={figure_kind}")
        if formal and mode in {"simulated", "layout-placeholder"}:
            errors.append(f"{label} {mode} content is forbidden in a formal candidate")
        if formal and replacement is True:
            errors.append(f"{label} replacement_required=true blocks formal eligibility")
        if not formal and mode in EMPIRICAL_SOURCE_MODES:
            warnings.append(f"{label} is empirical but the package is marked prototype")
    return empirical_count


def validate_outputs(values: Any, errors: list[str]) -> list[tuple[Path, str, str]]:
    outputs: list[tuple[Path, str, str]] = []
    if not isinstance(values, list) or not values:
        errors.append("outputs must be a non-empty array")
        return outputs
    for index, output in enumerate(values):
        label = f"outputs[{index}]"
        path = verify_reference(output, label=label, errors=errors)
        if not isinstance(output, dict):
            continue
        fmt = output.get("format")
        role = output.get("role")
        if not isinstance(fmt, str) or not fmt.strip():
            errors.append(f"{label}.format is required")
        if not isinstance(role, str) or not role.strip():
            errors.append(f"{label}.role is required")
        if path and isinstance(fmt, str) and isinstance(role, str):
            outputs.append((path, fmt.lower(), role))
    return outputs


def validate_comparison_geometry(value: Any, *, figure_kind: str | None, errors: list[str], warnings: list[str]) -> None:
    if not isinstance(value, dict) or not isinstance(value.get("applicable"), bool):
        errors.append("comparison_geometry requires boolean applicable")
        return
    if value["applicable"]:
        locked = value.get("locked_fields")
        if not isinstance(locked, list) or not locked or not all(isinstance(item, str) and item.strip() for item in locked):
            errors.append("comparison_geometry.locked_fields must list the locked comparison fields")
    elif figure_kind in {"qualitative", "mixed"}:
        warnings.append(f"comparison_geometry is not applicable for a {figure_kind} figure; verify that no panels invite comparison")


def validate_logic_qa(
    value: Any,
    *,
    required: bool,
    formal: bool,
    errors: list[str],
    warnings: list[str],
) -> None:
    if value is None and not required:
        return
    if not isinstance(value, dict) or not isinstance(value.get("applicable"), bool):
        errors.append("logic_qa requires boolean applicable")
        return
    applicable = value["applicable"]
    if required and not applicable:
        errors.append("logic_qa.applicable must be true for architecture/workflow figures")
        return
    if not applicable:
        return

    contract_path = verify_reference(
        value.get("contract"), label="logic_qa.contract", errors=errors, require_file=True
    )
    report_path = verify_reference(
        value.get("validation_report"),
        label="logic_qa.validation_report",
        errors=errors,
        require_file=True,
    )
    declared = value.get("decision")
    allowed_decisions = {"PASS"} if formal else {"PASS", "PROTOTYPE_ONLY"}
    if declared not in allowed_decisions:
        errors.append(
            "logic_qa.decision must be PASS for a formal candidate"
            if formal else "logic_qa.decision must be PASS or PROTOTYPE_ONLY for a prototype"
        )
    if report_path and report_path.is_file():
        try:
            report = read_json(report_path)
        except ValidationFailure as exc:
            errors.append(f"logic_qa.validation_report cannot be parsed: {exc}")
        else:
            if not isinstance(report, dict):
                errors.append("logic_qa.validation_report root must be an object")
            else:
                if report.get("validator") != "validate_logic_diagram.py":
                    errors.append("logic_qa.validation_report has the wrong validator identity")
                if report.get("structure_pass") is not True:
                    errors.append("logic_qa.validation_report must have structure_pass=true")
                if report.get("decision") != declared:
                    errors.append("logic_qa.decision does not match the validation report")
                if contract_path and isinstance(report.get("contract"), str):
                    if Path(report["contract"]).resolve() != contract_path:
                        errors.append("logic_qa.validation_report is bound to a different contract")
                elif contract_path:
                    errors.append("logic_qa.validation_report lacks its contract binding")
    for key in ("path_reconstruction", "boundary_integrity", "branch_closure"):
        if value.get(key) != "PASS":
            errors.append(f"logic_qa.{key} must be PASS")
    for key in ("connector_crossings", "unresolved_logic_issues"):
        if value.get(key) != 0:
            errors.append(f"logic_qa.{key} must be 0")
    if not formal:
        warnings.append("Logic structure passed, but prototype status remains non-submittable")


def validate_pptx_qa(
    value: Any,
    *,
    outputs: list[tuple[Path, str, str]],
    required: bool,
    formal: bool,
    errors: list[str],
    warnings: list[str],
) -> None:
    if not isinstance(value, dict) or not isinstance(value.get("applicable"), bool):
        errors.append("pptx_qa requires boolean applicable")
        return
    applicable = value["applicable"]
    if required and not applicable:
        errors.append("pptx_qa.applicable must be true when a PPTX is delivered")
        return
    if not applicable:
        return

    complexity = value.get("complexity")
    if complexity not in {"standard", "dense"}:
        errors.append("pptx_qa.complexity must be standard or dense")
    pptx_path = verify_reference(
        {"path": value.get("pptx_path"), "sha256": value.get("pptx_sha256")},
        label="pptx_qa.pptx",
        errors=errors,
        require_file=True,
    )
    pptx_outputs = {path for path, fmt, _ in outputs if fmt == "pptx"}
    if pptx_path and pptx_path not in pptx_outputs:
        errors.append("pptx_qa.pptx_path must match a registered PPTX output")
    if value.get("powerpoint_export_status") != "PASS":
        errors.append("pptx_qa.powerpoint_export_status must be PASS")

    _, overview_w, overview_h = validate_image_record(value.get("overview"), label="pptx_qa.overview", errors=errors)
    _, full_w, full_h = validate_image_record(value.get("full"), label="pptx_qa.full", errors=errors)
    if all(isinstance(item, int) and item > 0 for item in (overview_w, overview_h, full_w, full_h)):
        assert overview_w is not None and overview_h is not None and full_w is not None and full_h is not None
        if full_w * full_h <= overview_w * overview_h:
            errors.append("pptx_qa.full must contain materially more pixels than the overview")
        if abs((overview_w / overview_h) - (full_w / full_h)) > 0.01:
            errors.append("pptx_qa overview/full aspect ratios do not match")

    crops = value.get("adaptive_crops")
    if not isinstance(crops, dict):
        errors.append("pptx_qa.adaptive_crops must be an object")
    else:
        count = crops.get("count")
        minimum = 12 if complexity == "dense" else 6
        if not isinstance(count, int) or count < minimum:
            errors.append(f"pptx_qa.adaptive_crops.count must be at least {minimum} for complexity={complexity}")
        coverage = crops.get("coverage")
        if not isinstance(coverage, list) or not coverage or not all(isinstance(item, str) and item.strip() for item in coverage):
            errors.append("pptx_qa.adaptive_crops.coverage must be a non-empty string array")
        files = crops.get("files")
        if not isinstance(files, list) or not isinstance(count, int) or len(files) != count:
            errors.append("pptx_qa.adaptive_crops.files length must equal count")
        else:
            for index, item in enumerate(files):
                verify_reference(item, label=f"pptx_qa.adaptive_crops.files[{index}]", errors=errors, require_file=True)

    for key in ("text_inventory", "arrow_inventory", "equation_inventory", "raster_ledger"):
        verify_reference(value.get(key), label=f"pptx_qa.{key}", errors=errors, require_file=True)
    if value.get("unresolved_visual_issues") != 0:
        errors.append("pptx_qa.unresolved_visual_issues must be 0")
    independent = value.get("independent_render_status")
    if independent not in {"PASS", "WAIVED"}:
        errors.append("pptx_qa.independent_render_status must be PASS or WAIVED")
    if independent == "WAIVED" and not isinstance(value.get("independent_render_boundary"), str):
        errors.append("pptx_qa independent-render waiver requires independent_render_boundary")
    if not formal:
        warnings.append("PPTX QA passed structurally, but prototype status remains non-submittable")


def validate_manifest(path: Path) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []
    root = read_json(path)
    if not isinstance(root, dict):
        raise ValidationFailure("Manifest root must be a JSON object")
    if root.get("schema_version") != SCHEMA_VERSION:
        errors.append(f"schema_version must be {SCHEMA_VERSION}")
    if root.get("pipeline") != PIPELINE:
        errors.append(f"pipeline must be {PIPELINE}")
    figure_id = root.get("figure_id")
    if not isinstance(figure_id, str) or not figure_id.strip():
        errors.append("figure_id is required")
    figure_kind = root.get("figure_kind")
    if figure_kind not in FIGURE_KINDS:
        errors.append("figure_kind is invalid")
        figure_kind = None
    status = root.get("submission_status")
    if status not in SUBMISSION_STATUSES:
        errors.append("submission_status must be formal_candidate or prototype")
    formal = status == "formal_candidate"

    manuscript = root.get("manuscript")
    manuscript_path = verify_reference(manuscript, label="manuscript", errors=errors)
    if isinstance(manuscript, dict):
        if not re.fullmatch(r"M\d{2,}", str(manuscript.get("version", ""))):
            errors.append("manuscript.version must look like M00, M01, ...")
    if manuscript_path is None:
        errors.append("manuscript reference is incomplete")

    validate_skill_identity(root.get("producer"), errors)
    verify_reference(root.get("contract"), label="contract", errors=errors, require_file=True)
    empirical_count = validate_sources(
        root.get("sources"),
        formal=formal,
        figure_kind=figure_kind,
        errors=errors,
        warnings=warnings,
    )
    outputs = validate_outputs(root.get("outputs"), errors)
    validate_comparison_geometry(root.get("comparison_geometry"), figure_kind=figure_kind, errors=errors, warnings=warnings)

    logic_required = figure_kind in {"architecture_pptx", "workflow_pptx"}
    validate_logic_qa(
        root.get("logic_qa"),
        required=logic_required,
        formal=formal,
        errors=errors,
        warnings=warnings,
    )

    has_pptx = any(fmt == "pptx" for _, fmt, _ in outputs)
    pptx_required = has_pptx or figure_kind in {"architecture_pptx", "workflow_pptx"}
    validate_pptx_qa(
        root.get("pptx_qa"),
        outputs=outputs,
        required=pptx_required,
        formal=formal,
        errors=errors,
        warnings=warnings,
    )
    if figure_kind in {"architecture_pptx", "workflow_pptx"} and not has_pptx:
        errors.append(f"figure_kind={figure_kind} requires a PPTX output")
    if formal and figure_kind in {"quantitative", "qualitative", "map", "mixed"} and empirical_count == 0:
        errors.append(f"formal {figure_kind} figures require measured, source-derived or documented numerical-simulation evidence")

    if errors:
        decision = "FAIL"
        eligible = False
    elif not formal:
        decision = "PROTOTYPE_ONLY"
        eligible = False
    else:
        decision = "PASS"
        eligible = True
    return {
        "schema_version": SCHEMA_VERSION,
        "validator": "figure_package_validate.py",
        "manifest": {"path": str(path.resolve()), "sha256": hash_file(path)},
        "decision": decision,
        "l7_eligible": eligible,
        "errors": errors,
        "warnings": warnings,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", help="Strict UTF-8 JSON figure build manifest")
    parser.add_argument("--output", help="Write the JSON validation report to a new path")
    args = parser.parse_args()

    manifest = Path(args.manifest).expanduser().resolve()
    try:
        if not manifest.is_file():
            raise ValidationFailure(f"Manifest is not a file: {manifest}")
        report = validate_manifest(manifest)
    except ValidationFailure as exc:
        report = {
            "schema_version": SCHEMA_VERSION,
            "validator": "figure_package_validate.py",
            "manifest": {"path": str(manifest), "sha256": hash_file(manifest) if manifest.is_file() else None},
            "decision": "FAIL",
            "l7_eligible": False,
            "errors": [str(exc)],
            "warnings": [],
        }

    payload = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        output = Path(args.output).expanduser().resolve()
        if output.exists():
            print(f"Refusing to overwrite existing output: {output}", file=sys.stderr)
            return 1
        output.parent.mkdir(parents=True, exist_ok=True)
        with output.open("w", encoding="utf-8", newline="\n") as handle:
            handle.write(payload)
    print(payload, end="")
    return 0 if report["decision"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
