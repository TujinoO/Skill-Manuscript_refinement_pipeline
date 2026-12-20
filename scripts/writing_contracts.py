#!/usr/bin/env python3
"""Validate positioning, paragraph-job, and figure-contract JSON files.

This validator is deliberately fail-closed and read-only. It checks contract
structure and the figure information-density decision; it cannot prove that
scientific evidence, prose, or a rendered figure is correct.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any


POSITIONING_REQUIRED = {
    "paper_type",
    "target_reader",
    "target_journal",
    "one_sentence_problem",
    "one_sentence_gap",
    "one_sentence_contribution",
    "scope_boundary",
    "primary_comparators",
    "submission_constraints",
}

PARAGRAPH_REQUIRED = {
    "paragraph_id",
    "section_job",
    "question",
    "claim",
    "evidence",
    "reasoning",
    "boundary",
    "bridge_in",
    "bridge_out",
    "action",
}

FIGURE_REQUIRED = {
    "figure_id",
    "core_conclusion",
    "manuscript_job",
    "archetype",
    "hero_panel",
    "claim_dependencies",
    "evidence_inventory",
    "panel_map",
    "cross_panel_links",
    "evidence_dimensions",
    "statistics",
    "missing_failure_behavior",
    "encoding",
    "area_budget",
    "reading_path",
    "final_size",
    "font_line_policy",
    "export",
    "caption_job",
    "reviewer_risks",
}

SCORE_KEYS = {
    "claim_coverage",
    "evidence_dimensionality",
    "panel_contribution",
    "cross_panel_linkage",
    "quantitative_verifiability",
    "effective_area_use",
    "decoding_cost",
}


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def missing_fields(record: dict[str, Any], required: set[str]) -> list[str]:
    missing: list[str] = []
    for key in sorted(required):
        value = record.get(key)
        if value is None or value == "" or value == [] or value == {}:
            missing.append(key)
    return missing


def validate_positioning(payload: Any) -> dict[str, Any]:
    errors: list[str] = []
    if not isinstance(payload, dict):
        errors.append("Positioning contract must be a JSON object.")
    else:
        missing = missing_fields(payload, POSITIONING_REQUIRED)
        if missing:
            errors.append("Missing positioning fields: " + ", ".join(missing))
    return {"kind": "positioning", "decision": "PASS" if not errors else "FAIL", "errors": errors}


def validate_paragraphs(payload: Any) -> dict[str, Any]:
    errors: list[str] = []
    records = payload.get("paragraphs") if isinstance(payload, dict) else payload
    if not isinstance(records, list) or not records:
        errors.append("Paragraph contract must contain a non-empty 'paragraphs' list.")
    else:
        seen: set[str] = set()
        for index, record in enumerate(records):
            if not isinstance(record, dict):
                errors.append(f"paragraphs[{index}] must be an object.")
                continue
            missing = missing_fields(record, PARAGRAPH_REQUIRED)
            if missing:
                errors.append(f"paragraphs[{index}] missing: {', '.join(missing)}")
            paragraph_id = str(record.get("paragraph_id", ""))
            if paragraph_id in seen:
                errors.append(f"Duplicate paragraph_id: {paragraph_id}")
            seen.add(paragraph_id)
    return {"kind": "paragraphs", "decision": "PASS" if not errors else "FAIL", "errors": errors}


def validate_figure(payload: Any) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []
    if not isinstance(payload, dict):
        return {"kind": "figure", "decision": "FAIL", "errors": ["Figure contract must be a JSON object."], "warnings": []}

    missing = missing_fields(payload, FIGURE_REQUIRED)
    if missing:
        errors.append("Missing figure fields: " + ", ".join(missing))

    panel_map = payload.get("panel_map")
    if isinstance(panel_map, dict):
        if not panel_map:
            errors.append("panel_map cannot be empty.")
        for panel_id, panel in panel_map.items():
            if not isinstance(panel, dict):
                errors.append(f"panel_map.{panel_id} must be an object.")
                continue
            panel_missing = missing_fields(panel, {"question", "evidence", "unique_contribution", "source", "transformation"})
            if panel_missing:
                errors.append(f"panel_map.{panel_id} missing: {', '.join(panel_missing)}")

    scores = payload.get("information_density_scores")
    profile = payload.get("scoring_profile", "quantitative")
    if profile not in {"quantitative", "logic", "single-panel"}:
        errors.append("scoring_profile must be quantitative, logic or single-panel")
    not_applicable = payload.get("score_not_applicable", {})
    permitted_na = {"evidence_dimensionality", "quantitative_verifiability", "cross_panel_linkage"} if profile == "logic" else {"cross_panel_linkage"} if profile == "single-panel" else set()
    if not isinstance(not_applicable, dict) or not set(not_applicable) <= permitted_na or any(not isinstance(v, str) or not v.strip() for v in not_applicable.values()):
        errors.append("score_not_applicable requires type-appropriate dimensions with explicit reasons")
        not_applicable = {}
    total: int | None = None
    if not isinstance(scores, dict):
        errors.append("information_density_scores must be an object.")
    else:
        missing_scores = sorted(SCORE_KEYS - scores.keys())
        extra_scores = sorted(scores.keys() - SCORE_KEYS)
        if missing_scores:
            errors.append("Missing score fields: " + ", ".join(missing_scores))
        if extra_scores:
            warnings.append("Unknown score fields: " + ", ".join(extra_scores))
        values: list[int] = []
        for key in sorted(SCORE_KEYS):
            value = scores.get(key)
            if key in not_applicable:
                if value is not None:
                    errors.append(f"Not applicable score {key} must be null, not free points")
                continue
            if not isinstance(value, int) or isinstance(value, bool) or not 0 <= value <= 3:
                errors.append(f"Score {key} must be an integer from 0 to 3.")
            else:
                values.append(value)
        if len(values) == len(SCORE_KEYS) - len(not_applicable):
            total = sum(values) * len(SCORE_KEYS) / len(values)

    vetoes = payload.get("vetoes", [])
    if not isinstance(vetoes, list):
        errors.append("vetoes must be a list.")
        vetoes = ["invalid veto structure"]

    if errors:
        decision = "FAIL"
    elif vetoes:
        decision = "FAIL"
    elif total is not None and total >= 18:
        decision = "PASS"
    elif total is not None and total >= 15:
        decision = "REVISE"
    else:
        decision = "FAIL"

    return {
        "kind": "figure",
        "decision": decision,
        "score_total": total,
        "scoring_profile": profile,
        "score_not_applicable": not_applicable,
        "score_scale": "Normalized to 21 over applicable dimensions; N/A receives no free points",
        "vetoes": vetoes,
        "errors": errors,
        "warnings": warnings,
        "boundary": "Structural contract validation only; scientific and rendered-figure QA remain required.",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kind", choices=("positioning", "paragraphs", "figure"))
    parser.add_argument("path", type=Path)
    parser.add_argument("--json", action="store_true", help="Emit JSON only")
    args = parser.parse_args()

    try:
        payload = load_json(args.path)
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        report = {"kind": args.kind, "decision": "FAIL", "errors": [f"Cannot load strict UTF-8 JSON: {exc}"]}
    else:
        validators = {
            "positioning": validate_positioning,
            "paragraphs": validate_paragraphs,
            "figure": validate_figure,
        }
        report = validators[args.kind](payload)

    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report.get("decision") == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
