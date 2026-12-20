#!/usr/bin/env python3
"""Run deterministic fail-closed smoke tests for pipeline_state.py.

The test creates a new uniquely named workspace and intentionally leaves it in
place for inspection. It never deletes files or directories.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any


sys.dont_write_bytecode = True
from check_skill_dependencies import default_roots, scan


SCRIPT = Path(__file__).with_name("pipeline_state.py").resolve()
CONTRACT_SCRIPT = Path(__file__).with_name("writing_contracts.py").resolve()
INTEGRITY_SCRIPT = Path(__file__).with_name("manuscript_integrity_scan.py").resolve()
FIGURE_VALIDATOR = Path(__file__).with_name("figure_package_validate.py").resolve()


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sha256_path(path: Path) -> str:
    if path.is_file():
        return sha256_file(path)
    digest = hashlib.sha256()
    for item in sorted((entry for entry in path.rglob("*") if entry.is_file()), key=lambda entry: entry.relative_to(path).as_posix()):
        digest.update(item.relative_to(path).as_posix().encode("utf-8"))
        digest.update(b"\0")
        digest.update(bytes.fromhex(sha256_file(item)))
        digest.update(b"\0")
    return digest.hexdigest()


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)


def write_json(path: Path, value: Any) -> None:
    write_text(path, json.dumps(value, ensure_ascii=False, indent=2) + "\n")


def installed_skill(name: str) -> Path:
    roots = [path.resolve() for path in default_roots()]
    index, _, _ = scan(roots)
    candidates = index.get(name, [])
    if not candidates:
        raise AssertionError(f"Required installed Skill is missing: {name}")
    return sorted(candidates, key=lambda item: item.score)[0].path.resolve()


def skill_identity(name: str) -> tuple[Path, str, str | None]:
    path = installed_skill(name)
    text = path.read_text(encoding="utf-8")
    frontmatter = re.match(r"\A---\s*\r?\n(.*?)\r?\n---\s*(?:\r?\n|\Z)", text, re.DOTALL)
    if not frontmatter:
        raise AssertionError(f"Installed Skill has invalid frontmatter: {path}")
    version_match = re.search(r"(?m)^version\s*:\s*[\"']?([^\"'\r\n]+)", frontmatter.group(1))
    if not version_match:
        version_match = re.search(
            r"(?ms)^metadata\s*:\s*\r?\n(?:^[ \t]+.*\r?\n)*?^[ \t]+version\s*:\s*[\"']?([^\"'\r\n]+)",
            frontmatter.group(1),
        )
    version = version_match.group(1).strip() if version_match else None
    return path, sha256_file(path), version


def synthetic_dispatch(
    *,
    dispatch_id: str,
    role: str,
    skill: tuple[Path, str, str | None],
    skill_name: str,
    instance_id: str,
    stage: str,
    stage_visit_id: str,
    manuscript_version: str,
    input_path: Path,
    outputs: list[Path],
    task_mode: str,
) -> dict[str, Any]:
    skill_path, skill_sha256, skill_version = skill
    output_paths = [str(path.resolve()) for path in outputs]
    return {
        "dispatch_id": dispatch_id,
        "role": role,
        "skill": skill_name,
        "skill_path": str(skill_path),
        "skill_sha256": skill_sha256,
        "skill_version": skill_version,
        "instance_id": instance_id,
        "stage": stage,
        "stage_visit_id": stage_visit_id,
        "manuscript_version": manuscript_version,
        "input_path": str(input_path.resolve()),
        "input_sha256": sha256_path(input_path),
        "output_paths": output_paths,
        "task_mode": task_mode,
        "write_scope": output_paths,
        "acceptance_checks": ["Synthetic artifact exists."],
        "stop_conditions": ["Stop on hash or scope mismatch."],
        "created_at": "2026-08-09T00:00:00+00:00",
    }


def synthetic_artifact(
    *,
    kind: str,
    path: Path,
    version: str,
    stage: str,
    stage_visit_id: str,
    producer: str,
    dispatch_id: str,
) -> dict[str, Any]:
    return {
        "kind": kind,
        "path": str(path.resolve()),
        "version": version,
        "stage": stage,
        "stage_visit_id": stage_visit_id,
        "producer": producer,
        "dispatch_id": dispatch_id,
        "sha256": sha256_path(path),
        "frozen": True,
    }


def build_l10_adoption_fixture(root: Path) -> tuple[Path, Path]:
    late_root = root / "late-entry"
    provenance_dir = late_root / "provenance"
    m03 = late_root / "M03.txt"
    candidate = late_root / "M04.txt"
    review = provenance_dir / "L3-review.md"
    patch = provenance_dir / "L5.patch"
    apply_report = provenance_dir / "L5-apply.md"
    response = provenance_dir / "L5-response.md"
    regression = provenance_dir / "L6-regression.md"
    semantic = provenance_dir / "L9-semantic.md"
    ledger = provenance_dir / "issues.json"
    gate_report_path = provenance_dir / "L9-gate.json"
    manifest_path = late_root / "adoption.json"

    write_text(m03, "Synthetic M03 source.\n")
    write_text(candidate, "Synthetic M04 candidate.\n")
    write_text(review, "# L3 review\n\nSynthetic quick-profile review.\n")
    write_text(patch, "Synthetic issue-bound patch.\n")
    write_text(apply_report, "# Apply report\n\nSynthetic apply evidence.\n")
    write_text(response, "# Response matrix\n\nSynthetic response evidence.\n")
    write_text(regression, "# Regression\n\nSynthetic regression evidence.\n")
    write_text(semantic, "# Semantic regression\n\nSynthetic semantic evidence.\n")
    candidate_sha256 = sha256_path(candidate)
    write_json(
        ledger,
        {"manuscript_version": "M04", "manuscript_sha256": candidate_sha256, "issues": []},
    )

    academic_pipeline = skill_identity("academic-pipeline")
    academic_paper = skill_identity("academic-paper")
    nature_polishing = skill_identity("nature-polishing")
    paper_audit = skill_identity("paper-audit")
    dispatches = [
        synthetic_dispatch(
            dispatch_id="late-d-l3-review",
            role="reviewer",
            skill=paper_audit,
            skill_name="paper-audit",
            instance_id="late-i-l3-review",
            stage="L3",
            stage_visit_id="L3-3",
            manuscript_version="M00",
            input_path=m03,
            outputs=[review],
            task_mode="deep-review",
        ),
        synthetic_dispatch(
            dispatch_id="late-d-l5-revision",
            role="producer",
            skill=academic_paper,
            skill_name="academic-paper",
            instance_id="late-i-l5-revision",
            stage="L5",
            stage_visit_id="L5-5",
            manuscript_version="M01",
            input_path=m03,
            outputs=[patch, apply_report, response],
            task_mode="revision",
        ),
        synthetic_dispatch(
            dispatch_id="late-d-l6-regression",
            role="reviewer",
            skill=paper_audit,
            skill_name="paper-audit",
            instance_id="late-i-l6-regression",
            stage="L6",
            stage_visit_id="L6-6",
            manuscript_version="M04",
            input_path=candidate,
            outputs=[regression],
            task_mode="gate",
        ),
        synthetic_dispatch(
            dispatch_id="late-d-l9-candidate",
            role="producer",
            skill=nature_polishing,
            skill_name="nature-polishing",
            instance_id="late-i-l9-candidate",
            stage="L9",
            stage_visit_id="L9-9",
            manuscript_version="M04",
            input_path=m03,
            outputs=[candidate],
            task_mode="polish",
        ),
        synthetic_dispatch(
            dispatch_id="late-d-l9-semantic",
            role="reviewer",
            skill=paper_audit,
            skill_name="paper-audit",
            instance_id="late-i-l9-semantic",
            stage="L9",
            stage_visit_id="L9-9",
            manuscript_version="M04",
            input_path=candidate,
            outputs=[semantic],
            task_mode="gate",
        ),
        synthetic_dispatch(
            dispatch_id="late-d-l4-ledger",
            role="producer",
            skill=academic_pipeline,
            skill_name="academic-pipeline",
            instance_id="late-i-l4-ledger",
            stage="L4",
            stage_visit_id="L4-4",
            manuscript_version="M04",
            input_path=candidate,
            outputs=[ledger],
            task_mode="synthesis",
        ),
        synthetic_dispatch(
            dispatch_id="late-d-l9-gate",
            role="gate",
            skill=paper_audit,
            skill_name="paper-audit",
            instance_id="late-i-l9-gate",
            stage="L9",
            stage_visit_id="L9-9",
            manuscript_version="M04",
            input_path=candidate,
            outputs=[gate_report_path],
            task_mode="gate",
        ),
    ]
    paper_audit_path, paper_audit_sha256, _ = paper_audit
    ledger_sha256 = sha256_path(ledger)
    gate_report = {
        "schema_version": "1.0",
        "pipeline": "manuscript-refinement-pipeline",
        "gate_id": "L9_CANDIDATE_FREEZE",
        "decision": "PASS",
        "stage": "L9",
        "stage_visit_id": "L9-9",
        "manuscript": {"version": "M04", "path": str(candidate.resolve()), "sha256": candidate_sha256},
        "issue_ledger": {
            "path": str(ledger.resolve()),
            "sha256": ledger_sha256,
            "manuscript_version": "M04",
            "manuscript_sha256": candidate_sha256,
        },
        "checker": {
            "skill": "paper-audit",
            "skill_path": str(paper_audit_path),
            "skill_sha256": paper_audit_sha256,
            "instance_id": "late-i-l9-gate",
            "dispatch_id": "late-d-l9-gate",
        },
        "evidence": [
            {"path": str(candidate.resolve()), "sha256": candidate_sha256},
            {"path": str(semantic.resolve()), "sha256": sha256_path(semantic)},
        ],
        "scope": {"checked": ["candidate freeze"], "boundaries": ["synthetic provenance"]},
        "rationale": "Synthetic valid late-adoption gate.",
    }
    write_json(gate_report_path, gate_report)

    artifacts = [
        synthetic_artifact(kind="review_report", path=review, version="M00", stage="L3", stage_visit_id="L3-3", producer="late-i-l3-review", dispatch_id="late-d-l3-review"),
        synthetic_artifact(kind="revision_patch", path=patch, version="M04", stage="L5", stage_visit_id="L5-5", producer="late-i-l5-revision", dispatch_id="late-d-l5-revision"),
        synthetic_artifact(kind="apply_report", path=apply_report, version="M04", stage="L5", stage_visit_id="L5-5", producer="late-i-l5-revision", dispatch_id="late-d-l5-revision"),
        synthetic_artifact(kind="response_matrix", path=response, version="M04", stage="L5", stage_visit_id="L5-5", producer="late-i-l5-revision", dispatch_id="late-d-l5-revision"),
        synthetic_artifact(kind="regression_report", path=regression, version="M04", stage="L6", stage_visit_id="L6-6", producer="late-i-l6-regression", dispatch_id="late-d-l6-regression"),
        synthetic_artifact(kind="manuscript", path=candidate, version="M04", stage="L9", stage_visit_id="L9-9", producer="late-i-l9-candidate", dispatch_id="late-d-l9-candidate"),
        synthetic_artifact(kind="semantic_regression", path=semantic, version="M04", stage="L9", stage_visit_id="L9-9", producer="late-i-l9-semantic", dispatch_id="late-d-l9-semantic"),
        synthetic_artifact(kind="master_issue_ledger", path=ledger, version="M04", stage="L4", stage_visit_id="L4-4", producer="late-i-l4-ledger", dispatch_id="late-d-l4-ledger"),
        synthetic_artifact(kind="gate_report", path=gate_report_path, version="M04", stage="L9", stage_visit_id="L9-9", producer="late-i-l9-gate", dispatch_id="late-d-l9-gate"),
    ]
    gate_report_sha256 = sha256_path(gate_report_path)
    manifest = {
        "schema_version": "1.0",
        "pipeline": "manuscript-refinement-pipeline",
        "entry_stage": "L10",
        "manuscript_version": "M04",
        "manuscript_path": str(candidate.resolve()),
        "manuscript_path_type": "file",
        "manuscript_file_count": 1,
        "manuscript_sha256": candidate_sha256,
        "manuscript_stage": "L9",
        "dispatches": dispatches,
        "artifacts": artifacts,
        "gates": {
            "L9_CANDIDATE_FREEZE": {
                "decision": "PASS",
                "stage": "L9",
                "manuscript_version": "M04",
                "input_path": str(candidate.resolve()),
                "input_sha256": candidate_sha256,
                "report_path": str(gate_report_path.resolve()),
                "report_sha256": gate_report_sha256,
                "checker": "late-i-l9-gate",
                "checker_skill": "paper-audit",
                "checker_skill_path": str(paper_audit_path),
                "checker_skill_sha256": paper_audit_sha256,
                "dispatch_id": "late-d-l9-gate",
                "stage_visit_id": "L9-9",
                "ledger_sha256": ledger_sha256,
                "recorded_at": "2026-08-09T00:00:00+00:00",
            }
        },
        "issue_ledger": {
            "path": str(ledger.resolve()),
            "sha256": ledger_sha256,
            "manuscript_version": "M04",
            "manuscript_sha256": candidate_sha256,
        },
    }
    write_json(manifest_path, manifest)
    return candidate, manifest_path


def run(arguments: list[str], *, expect_ok: bool, contains: str | None = None) -> str:
    result = subprocess.run(
        [sys.executable, "-B", str(SCRIPT), *arguments],
        text=True,
        encoding="utf-8",
        errors="replace",
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        check=False,
    )
    output = result.stdout.strip()
    if expect_ok and result.returncode != 0:
        raise AssertionError(f"Expected success ({' '.join(arguments)}):\n{output}")
    if not expect_ok and result.returncode == 0:
        raise AssertionError(f"Expected failure ({' '.join(arguments)}):\n{output}")
    if contains and contains not in output:
        raise AssertionError(f"Expected {contains!r} in output:\n{output}")
    return output


def run_contract(arguments: list[str], *, expected_code: int) -> dict[str, Any]:
    result = subprocess.run(
        [sys.executable, "-B", str(CONTRACT_SCRIPT), *arguments, "--json"],
        text=True,
        encoding="utf-8",
        errors="replace",
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        check=False,
    )
    if result.returncode != expected_code:
        raise AssertionError(f"Unexpected contract-validator exit ({' '.join(arguments)}):\n{result.stdout}")
    return json.loads(result.stdout)


def run_integrity(arguments: list[str], *, expected_code: int = 0) -> dict[str, Any]:
    result = subprocess.run(
        [sys.executable, "-B", str(INTEGRITY_SCRIPT), *arguments, "--format", "json"],
        text=True,
        encoding="utf-8",
        errors="replace",
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        check=False,
    )
    if result.returncode != expected_code:
        raise AssertionError(f"Unexpected integrity-scanner exit ({' '.join(arguments)}):\n{result.stdout}")
    return json.loads(result.stdout)


def run_figure_validator(manifest: Path, *, expected_code: int) -> dict[str, Any]:
    result = subprocess.run(
        [sys.executable, "-X", "utf8", "-B", str(FIGURE_VALIDATOR), str(manifest)],
        text=True,
        encoding="utf-8",
        errors="replace",
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        check=False,
    )
    if result.returncode != expected_code:
        raise AssertionError(f"Unexpected figure-validator exit for {manifest}:\n{result.stdout}")
    return json.loads(result.stdout)


def load_state(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def dispatch(
    state: Path,
    *,
    dispatch_id: str,
    role: str,
    skill: str,
    skill_path: Path,
    instance: str,
    outputs: list[Path],
    task_mode: str | None = None,
) -> None:
    selected_mode = task_mode or {"producer": "produce", "reviewer": "review", "gate": "gate"}.get(role, "authorize")
    args = [
        "dispatch",
        "--state",
        str(state),
        "--id",
        dispatch_id,
        "--role",
        role,
        "--skill",
        skill,
        "--skill-path",
        str(skill_path),
        "--instance-id",
        instance,
        "--task-mode",
        selected_mode,
        "--acceptance-check",
        "Synthetic output exists and is structurally valid.",
        "--stop-condition",
        "Stop on missing input, hash drift, or scope violation.",
    ]
    for output in outputs:
        args.extend(["--output", str(output)])
        args.extend(["--write-scope", str(output)])
    run(args, expect_ok=True)


def register_artifact(state: Path, dispatch_id: str, kind: str, path: Path, *, version: str = "M00") -> None:
    run(
        [
            "artifact",
            "--state",
            str(state),
            "--dispatch-id",
            dispatch_id,
            "--kind",
            kind,
            "--path",
            str(path),
            "--version",
            version,
            "--frozen",
        ],
        expect_ok=True,
    )


def gate_report(
    state_path: Path,
    *,
    gate_id: str,
    decision: str,
    dispatch_id: str,
    evidence: list[Path],
) -> dict[str, Any]:
    state = load_state(state_path)
    dispatch_record = state["dispatches"][dispatch_id]
    manuscript = next(
        item
        for item in reversed(state["artifacts"])
        if item["kind"] in {"source_manuscript", "manuscript", "latex_project"}
        and item["version"] == state["manuscript_version"]
    )
    issues = state["open_issues"]
    ledger = None
    if issues["assessed"]:
        ledger = {
            "path": issues["ledger"],
            "sha256": issues["ledger_sha256"],
            "manuscript_version": state["manuscript_version"],
            "manuscript_sha256": manuscript["sha256"],
        }
    return {
        "schema_version": "1.0",
        "pipeline": "manuscript-refinement-pipeline",
        "gate_id": gate_id,
        "decision": decision,
        "stage": state["current_stage"],
        "stage_visit_id": state["stage_visit_id"],
        "manuscript": {
            "version": state["manuscript_version"],
            "path": manuscript["path"],
            "sha256": manuscript["sha256"],
        },
        "issue_ledger": ledger,
        "checker": {
            "skill": dispatch_record["skill"],
            "skill_path": dispatch_record["skill_path"],
            "skill_sha256": dispatch_record["skill_sha256"],
            "instance_id": dispatch_record["instance_id"],
            "dispatch_id": dispatch_record["dispatch_id"],
        },
        "evidence": [{"path": str(path.resolve()), "sha256": sha256_path(path)} for path in evidence],
        "scope": {"checked": ["test contract"], "boundaries": ["synthetic smoke-test evidence only"]},
        "rationale": "Synthetic contract test decision.",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workdir", help="New/non-existing test directory; defaults to a unique OS-temp directory")
    args = parser.parse_args()
    if args.workdir:
        root = Path(args.workdir).expanduser().resolve()
        if root.exists():
            raise SystemExit(f"Refusing existing self-test directory: {root}")
        root.mkdir(parents=True)
    else:
        root = Path(tempfile.mkdtemp(prefix="manuscript-refinement-pipeline-selftest-"))

    source = root / "frozen_source"
    source.mkdir()
    write_text(source / "main.tex", "\\documentclass{article}\n\\begin{document}Test\\end{document}\n")
    state = root / "workflow" / "pipeline_state.json"
    artifacts = root / "artifacts"
    academic_pipeline = installed_skill("academic-pipeline")
    paper_audit = installed_skill("paper-audit")
    nature_figure = installed_skill("nature-figure")
    research_figure_design = installed_skill("research-figure-design")

    figure_fixture = root / "figure-package"
    figure_contract = figure_fixture / "F1-contract.json"
    figure_source = figure_fixture / "F1-source.csv"
    figure_export = figure_fixture / "F1.svg"
    figure_manifest = figure_fixture / "F1-build.json"
    figure_manifest_simulated = figure_fixture / "F1-build-simulated.json"
    figure_validation = figure_fixture / "F1-validation.json"
    write_json(figure_contract, {"figure_id": "F1", "core_conclusion": "Synthetic validator fixture only."})
    write_text(figure_source, "x,y\n1,2\n")
    write_text(figure_export, '<svg xmlns="http://www.w3.org/2000/svg" width="10" height="10"></svg>\n')
    nature_figure_sha = sha256_file(nature_figure)
    formal_manifest = {
        "schema_version": "1.0",
        "pipeline": "manuscript-refinement-pipeline",
        "figure_id": "F1",
        "figure_kind": "quantitative",
        "submission_status": "formal_candidate",
        "manuscript": {
            "version": "M00",
            "path": str(source.resolve()),
            "sha256": sha256_path(source),
        },
        "producer": {
            "skill": "nature-figure",
            "skill_path": str(nature_figure),
            "skill_sha256": nature_figure_sha,
        },
        "contract": {
            "path": str(figure_contract.resolve()),
            "sha256": sha256_file(figure_contract),
        },
        "sources": [
            {
                "id": "src-01",
                "path": str(figure_source.resolve()),
                "sha256": sha256_file(figure_source),
                "source_mode": "measured",
                "scientific_role": "synthetic self-test input",
                "claim_ids": ["C1"],
                "counts_toward_density": True,
                "replacement_required": False,
                "transformation": "none",
            }
        ],
        "outputs": [
            {
                "path": str(figure_export.resolve()),
                "sha256": sha256_file(figure_export),
                "format": "svg",
                "role": "vector_export",
            }
        ],
        "comparison_geometry": {
            "applicable": True,
            "locked_fields": ["axes", "limits", "normalization", "method_order"],
        },
        "pptx_qa": {"applicable": False},
    }
    write_json(figure_manifest, formal_manifest)
    figure_report = run_figure_validator(figure_manifest, expected_code=0)
    if figure_report.get("decision") != "PASS" or figure_report.get("l7_eligible") is not True:
        raise AssertionError("Formal measured figure fixture did not pass package validation")
    write_json(figure_validation, figure_report)
    simulated_manifest = json.loads(json.dumps(formal_manifest))
    simulated_manifest["sources"][0]["source_mode"] = "simulated"
    simulated_manifest["sources"][0]["counts_toward_density"] = False
    simulated_manifest["sources"][0]["replacement_required"] = True
    write_json(figure_manifest_simulated, simulated_manifest)
    simulated_report = run_figure_validator(figure_manifest_simulated, expected_code=1)
    if simulated_report.get("l7_eligible") is not False or not any(
        "forbidden in a formal candidate" in item for item in simulated_report.get("errors", [])
    ):
        raise AssertionError("Simulated formal figure fixture was not rejected")

    contracts = root / "contracts"
    positioning = contracts / "positioning.json"
    paragraphs = contracts / "paragraphs.json"
    figure_pass = contracts / "figure-pass.json"
    figure_fail = contracts / "figure-fail.json"
    write_json(
        positioning,
        {
            "paper_type": "method",
            "target_reader": "domain researchers",
            "target_journal": "TARGET_JOURNAL_PENDING",
            "one_sentence_problem": "Existing systems lack a bounded correction loop.",
            "one_sentence_gap": "The action and evidence states are not externally audited.",
            "one_sentence_contribution": "A two-role workflow binds each correction to evidence.",
            "scope_boundary": "Synthetic self-test only.",
            "primary_comparators": ["baseline"],
            "submission_constraints": "UNKNOWN",
        },
    )
    write_json(
        paragraphs,
        {
            "paragraphs": [
                {
                    "paragraph_id": "P001",
                    "section_job": "define the gap",
                    "question": "What is missing?",
                    "claim": "External audit is missing.",
                    "evidence": "synthetic anchor",
                    "reasoning": "The state has no evidence link.",
                    "boundary": "Synthetic self-test only.",
                    "bridge_in": "current capability",
                    "bridge_out": "required response",
                    "action": "keep",
                }
            ]
        },
    )
    figure_base = {
        "figure_id": "F1",
        "core_conclusion": "The tested workflow links actions to evidence.",
        "manuscript_job": "validation",
        "archetype": "quantitative_grid",
        "hero_panel": "a: primary comparison",
        "claim_dependencies": ["C1"],
        "evidence_inventory": ["synthetic.csv: frozen self-test fixture"],
        "panel_map": {
            "a": {
                "question": "Does the workflow improve traceability?",
                "evidence": "synthetic values",
                "unique_contribution": "primary effect",
                "source": "synthetic.csv",
                "transformation": "group summary",
            }
        },
        "cross_panel_links": ["shared sample ID"],
        "evidence_dimensions": ["magnitude", "uncertainty", "failure"],
        "statistics": "n, center, interval, and baseline defined",
        "missing_failure_behavior": "failures remain visible",
        "encoding": "shared axes and units",
        "area_budget": "hero 65%; supporting evidence 25%; legend/whitespace 10%",
        "reading_path": "5 s primary effect; 30 s trace source, interval, and failures",
        "final_size": "183 mm",
        "font_line_policy": "final-size readable",
        "export": ["SVG", "PDF", "TIFF"],
        "caption_job": "state conclusion and definitions",
        "reviewer_risks": ["synthetic evidence only"],
    }
    write_json(
        figure_pass,
        {
            **figure_base,
            "information_density_scores": {
                "claim_coverage": 3,
                "evidence_dimensionality": 3,
                "panel_contribution": 3,
                "cross_panel_linkage": 2,
                "quantitative_verifiability": 3,
                "effective_area_use": 2,
                "decoding_cost": 2,
            },
            "vetoes": [],
        },
    )
    write_json(
        figure_fail,
        {
            **figure_base,
            "information_density_scores": {key: 3 for key in (
                "claim_coverage", "evidence_dimensionality", "panel_contribution",
                "cross_panel_linkage", "quantitative_verifiability",
                "effective_area_use", "decoding_cost"
            )},
            "vetoes": ["empty flowchart"],
        },
    )
    if run_contract(["positioning", str(positioning)], expected_code=0)["decision"] != "PASS":
        raise AssertionError("Positioning contract did not pass")
    if run_contract(["paragraphs", str(paragraphs)], expected_code=0)["decision"] != "PASS":
        raise AssertionError("Paragraph contract did not pass")
    figure_report = run_contract(["figure", str(figure_pass)], expected_code=0)
    if figure_report["decision"] != "PASS" or figure_report["score_total"] != 18:
        raise AssertionError("Figure density PASS threshold is incorrect")
    veto_report = run_contract(["figure", str(figure_fail)], expected_code=1)
    if veto_report["decision"] != "FAIL":
        raise AssertionError("Figure veto did not fail closed")

    integrity_source = contracts / "integrity-sample.md"
    integrity_contract = contracts / "integrity-contract.json"
    write_text(
        integrity_source,
        "# 摘要\n\n本文使用RAG，结果为94.2%。\n\n"
        "# 方法\n\n双代理  方法用于分析，见图2。\n\n"
        "# 结果\n\n最终结果为91.8%。\n\n"
        "# 结论\n\n在本数据范围内，最终结果为91.8%。\n",
    )
    write_json(
        integrity_contract,
        {
            "abbreviations": [
                {
                    "short": "RAG",
                    "full_en": "retrieval-augmented generation",
                    "full_zh": "检索增强生成",
                    "exempt": False,
                }
            ],
            "terms": [{"canonical": "双智能体", "variants": ["双代理"]}],
            "protected_facts": [
                {
                    "id": "F-001",
                    "canonical": ["91.8%"],
                    "forbidden_variants": ["94.2%"],
                    "required_sections": ["abstract", "results", "conclusion"],
                }
            ],
        },
    )
    integrity_report = run_integrity([str(integrity_source), "--contract", str(integrity_contract)])
    integrity_types = {item["type"] for item in integrity_report["findings"]}
    expected_integrity_types = {
        "abbreviation_first_definition_contract",
        "terminology_variant_contract",
        "protected_fact_forbidden_variant",
        "protected_fact_missing_required_section",
        "figure_reference_without_detected_object",
        "repeated_space",
    }
    if integrity_report["decision"] != "CANDIDATES_FOUND" or not expected_integrity_types <= integrity_types:
        raise AssertionError(f"Integrity scanner missed expected candidates: {sorted(expected_integrity_types - integrity_types)}")
    if integrity_report["summary"]["contract_violations"] < 4:
        raise AssertionError("Integrity scanner did not fail the synthetic contracts")

    run(
        [
            "init",
            "--state",
            str(state),
            "--project-id",
            "self-test",
            "--source",
            str(source),
            "--mode",
            "execute",
            "--intensity",
            "quick",
        ],
        expect_ok=True,
    )
    run(
        ["init", "--state", str(state), "--project-id", "again", "--source", str(source)],
        expect_ok=False,
        contains="Refusing to overwrite",
    )
    run(
        [
            "dispatch",
            "--state",
            str(state),
            "--id",
            "bad-source-output",
            "--role",
            "producer",
            "--skill",
            "academic-pipeline",
            "--skill-path",
            str(academic_pipeline),
            "--instance-id",
            "bad-source-instance",
            "--task-mode",
            "produce",
            "--output",
            str(source / "forbidden.md"),
            "--write-scope",
            str(source / "forbidden.md"),
            "--acceptance-check",
            "Output exists.",
            "--stop-condition",
            "Stop on scope violation.",
        ],
        expect_ok=False,
        contains="outside frozen source directory",
    )

    untrusted_skill = root / "untrusted" / "academic-pipeline" / "SKILL.md"
    write_text(
        untrusted_skill,
        "---\nname: academic-pipeline\ndescription: Untrusted test double.\n---\n\n# Fake\n\nThis file must never be dispatched.\n",
    )
    untrusted_output = artifacts / "untrusted-output.md"
    run(
        [
            "dispatch",
            "--state",
            str(state),
            "--id",
            "untrusted-skill",
            "--role",
            "producer",
            "--skill",
            "academic-pipeline",
            "--skill-path",
            str(untrusted_skill),
            "--instance-id",
            "untrusted-skill-instance",
            "--task-mode",
            "produce",
            "--output",
            str(untrusted_output),
            "--write-scope",
            str(untrusted_output),
            "--acceptance-check",
            "Output exists.",
            "--stop-condition",
            "Stop on identity mismatch.",
        ],
        expect_ok=False,
        contains="deterministic installed selection",
    )

    nature_writing = installed_skill("nature-writing")
    premature_output = artifacts / "premature-English.md"
    run(
        [
            "dispatch",
            "--state",
            str(state),
            "--id",
            "premature-English",
            "--role",
            "producer",
            "--skill",
            "nature-writing",
            "--skill-path",
            str(nature_writing),
            "--instance-id",
            "premature-English-instance",
            "--task-mode",
            "produce",
            "--output",
            str(premature_output),
            "--write-scope",
            str(premature_output),
            "--acceptance-check",
            "Output exists.",
            "--stop-condition",
            "Stop before science freeze.",
        ],
        expect_ok=False,
        contains="not authorized at L0",
    )

    manifest = artifacts / "L0-project-manifest.md"
    inventory = artifacts / "L0-evidence-inventory.md"
    dispatch(
        state,
        dispatch_id="L0-material-producer",
        role="producer",
        skill="academic-pipeline",
        skill_path=academic_pipeline,
        instance="academic-pipeline-L0-producer",
        outputs=[manifest, inventory],
    )
    write_text(manifest, "# Project manifest\n\nSynthetic test.\n")
    write_text(inventory, "# Evidence inventory\n\nSynthetic test.\n")
    register_artifact(state, "L0-material-producer", "project_manifest", manifest)
    register_artifact(state, "L0-material-producer", "evidence_inventory", inventory)

    g0_report = artifacts / "L0-G0-report.json"
    dispatch(
        state,
        dispatch_id="L0-G0-gate",
        role="gate",
        skill="academic-pipeline",
        skill_path=academic_pipeline,
        instance="academic-pipeline-L0-gate",
        outputs=[g0_report],
    )
    write_json(g0_report, gate_report(state, gate_id="G0_MATERIALS", decision="PASS", dispatch_id="L0-G0-gate", evidence=[manifest, inventory]))
    run(
        ["gate", "--state", str(state), "--id", "G0_MATERIALS", "--decision", "PASS", "--report", str(g0_report), "--dispatch-id", "L0-G0-gate"],
        expect_ok=True,
    )
    run(["transition", "--state", str(state), "--to", "L1", "--reason", "self-test"], expect_ok=True)

    audit = artifacts / "L1-audit.md"
    ledger_bad = artifacts / "L1-ledger-bad.json"
    ledger_same_evidence = artifacts / "L1-ledger-same-evidence.json"
    ledger_same_dispatch = artifacts / "L1-ledger-same-dispatch.json"
    ledger_open = artifacts / "L1-ledger-open.json"
    ledger_zero = artifacts / "L1-ledger-zero.json"
    same_dispatch_recheck = artifacts / "L1-same-dispatch-recheck.md"
    dispatch(
        state,
        dispatch_id="L1-audit-producer",
        role="reviewer",
        skill="paper-audit",
        skill_path=paper_audit,
        instance="paper-audit-L1-review",
        outputs=[
            audit,
            same_dispatch_recheck,
            ledger_bad,
            ledger_same_evidence,
            ledger_same_dispatch,
            ledger_open,
            ledger_zero,
        ],
    )
    write_text(audit, "# Deterministic audit\n\nSynthetic audit evidence.\n")
    manuscript_hash = load_state(state)["artifacts"][0]["sha256"]
    ledger_base = {"manuscript_version": "M00", "manuscript_sha256": manuscript_hash}
    write_json(
        ledger_bad,
        {
            **ledger_base,
            "issues": [
                {
                    "issue_id": "P0-BAD-CLOSE",
                    "severity": "P0",
                    "status": "resolved",
                    "reviewer_verdict": "addressed",
                    "acceptance_test": "Must have evidence.",
                    "resolved_in_version": "M00",
                    "resolution_evidence": None,
                }
            ],
        },
    )
    write_json(
        ledger_open,
        {
            **ledger_base,
            "issues": [
                {"issue_id": "P0-OPEN", "severity": "P0", "status": "open", "reviewer_verdict": "unresolved"}
            ],
        },
    )
    write_text(same_dispatch_recheck, "# Recheck\n\nSynthetic same-instance recheck.\n")
    write_json(
        ledger_same_evidence,
        {
            **ledger_base,
            "issues": [
                {
                    "issue_id": "P0-SAME-EVIDENCE",
                    "severity": "P0",
                    "status": "resolved",
                    "reviewer_verdict": "addressed",
                    "acceptance_test": "Independent evidence must be distinct.",
                    "resolved_in_version": "M00",
                    "resolution_evidence": str(audit.resolve()),
                    "independent_recheck_evidence": str(audit.resolve()),
                }
            ],
        },
    )
    write_json(
        ledger_same_dispatch,
        {
            **ledger_base,
            "issues": [
                {
                    "issue_id": "P0-SAME-DISPATCH",
                    "severity": "P0",
                    "status": "resolved",
                    "reviewer_verdict": "addressed",
                    "acceptance_test": "Independent evidence must use a fresh instance.",
                    "resolved_in_version": "M00",
                    "resolution_evidence": str(audit.resolve()),
                    "independent_recheck_evidence": str(same_dispatch_recheck.resolve()),
                }
            ],
        },
    )
    write_json(ledger_zero, {**ledger_base, "issues": []})
    register_artifact(state, "L1-audit-producer", "audit_report", audit)
    register_artifact(state, "L1-audit-producer", "regression_report", same_dispatch_recheck)
    register_artifact(state, "L1-audit-producer", "master_issue_ledger", ledger_bad)
    register_artifact(state, "L1-audit-producer", "master_issue_ledger", ledger_same_evidence)
    register_artifact(state, "L1-audit-producer", "master_issue_ledger", ledger_same_dispatch)
    register_artifact(state, "L1-audit-producer", "master_issue_ledger", ledger_open)
    register_artifact(state, "L1-audit-producer", "master_issue_ledger", ledger_zero)
    run(["issues", "--state", str(state), "--ledger", str(ledger_bad)], expect_ok=False, contains="lacks")
    run(
        ["issues", "--state", str(state), "--ledger", str(ledger_same_evidence)],
        expect_ok=False,
        contains="separate resolution and independent-recheck evidence",
    )
    run(
        ["issues", "--state", str(state), "--ledger", str(ledger_same_dispatch)],
        expect_ok=False,
        contains="fresh dispatch and instance",
    )

    g1_unassessed = artifacts / "L1-G1-unassessed.json"
    g1_open = artifacts / "L1-G1-open.json"
    g1_zero = artifacts / "L1-G1-zero.json"
    dispatch(
        state,
        dispatch_id="L1-G1-gate",
        role="gate",
        skill="paper-audit",
        skill_path=paper_audit,
        instance="paper-audit-L1-gate",
        outputs=[g1_unassessed, g1_open, g1_zero],
    )
    write_json(g1_unassessed, gate_report(state, gate_id="G1_INTEGRITY", decision="PASS", dispatch_id="L1-G1-gate", evidence=[audit]))
    run(
        ["gate", "--state", str(state), "--id", "G1_INTEGRITY", "--decision", "PASS", "--report", str(g1_unassessed), "--dispatch-id", "L1-G1-gate"],
        expect_ok=False,
        contains="UNASSESSED",
    )
    run(["issues", "--state", str(state), "--ledger", str(ledger_open)], expect_ok=True)
    write_json(g1_open, gate_report(state, gate_id="G1_INTEGRITY", decision="PASS", dispatch_id="L1-G1-gate", evidence=[audit]))
    run(
        ["gate", "--state", str(state), "--id", "G1_INTEGRITY", "--decision", "PASS", "--report", str(g1_open), "--dispatch-id", "L1-G1-gate"],
        expect_ok=False,
        contains="open: P0",
    )
    run(["issues", "--state", str(state), "--ledger", str(ledger_zero)], expect_ok=True)
    write_json(g1_zero, gate_report(state, gate_id="G1_INTEGRITY", decision="PASS", dispatch_id="L1-G1-gate", evidence=[audit]))
    run(
        ["gate", "--state", str(state), "--id", "G1_INTEGRITY", "--decision", "PASS", "--report", str(g1_zero), "--dispatch-id", "L1-G1-gate"],
        expect_ok=True,
    )
    run(["transition", "--state", str(state), "--to", "L3", "--reason", "self-test"], expect_ok=True)

    spec = importlib.util.spec_from_file_location("pipeline_state_selftest", SCRIPT)
    if spec is None or spec.loader is None:
        raise AssertionError("Cannot import pipeline_state.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.ensure_stage_skill_role("L7", "research-figure-design", "producer")
    module.ensure_stage_skill_role("L7", "nature-figure", "producer")
    module.ensure_stage_skill_role("L7", "matlab", "producer")
    module.ensure_stage_skill_role("L7", "scientific-visualization", "gate")
    try:
        module.ensure_stage_skill_role("L7", "research-figure-design", "reviewer")
    except module.StateError:
        pass
    else:
        raise AssertionError("research-figure-design incorrectly received an L7 reviewer role")
    if module.REQUIRED_ARTIFACT_SKILLS[("L7_FIGURE_QA", "figure_export")] != {
        "research-figure-design",
        "nature-figure",
        "matlab",
    }:
        raise AssertionError("L7 figure_export producer allowlist is incomplete")
    if module.CURRENT_VISIT_REQUIRED_ARTIFACTS["L7_FIGURE_QA"] != (
        "figure_contract",
        "figure_build_manifest",
        "figure_export",
        "figure_package_validation",
        "figure_qa",
    ):
        raise AssertionError("L7 required artifact sequence is incomplete")
    l7_selected = {
        "figure_contract": [{"path": str(figure_contract.resolve()), "sha256": sha256_file(figure_contract)}],
        "figure_build_manifest": [{"path": str(figure_manifest.resolve()), "sha256": sha256_file(figure_manifest)}],
        "figure_export": [{"path": str(figure_export.resolve()), "sha256": sha256_file(figure_export)}],
        "figure_package_validation": [
            {"path": str(figure_validation.resolve()), "sha256": sha256_file(figure_validation)}
        ],
    }
    module.l7_package_coverage_check(l7_selected)
    unvalidated_manifest = figure_fixture / "F2-build-unvalidated.json"
    unvalidated_payload = json.loads(json.dumps(formal_manifest))
    unvalidated_payload["figure_id"] = "F2"
    write_json(unvalidated_manifest, unvalidated_payload)
    l7_selected_unvalidated = json.loads(json.dumps(l7_selected))
    l7_selected_unvalidated["figure_build_manifest"].append(
        {"path": str(unvalidated_manifest.resolve()), "sha256": sha256_file(unvalidated_manifest)}
    )
    try:
        module.l7_package_coverage_check(l7_selected_unvalidated)
    except module.StateError as exc:
        if "for every current-visit build manifest" not in str(exc):
            raise
    else:
        raise AssertionError("L7 package coverage did not reject an unvalidated build manifest")
    module.ensure_publication_track_transition({"publication_track": "chinese"}, "L7", "L9")
    module.ensure_publication_track_transition({"publication_track": "sci-english"}, "L7", "L8")
    for track, target in (("chinese", "L8"), ("sci-english", "L9"), ("bilingual", "L9")):
        try:
            module.ensure_publication_track_transition({"publication_track": track}, "L7", target)
        except module.StateError:
            pass
        else:
            raise AssertionError(f"Publication track {track} incorrectly allowed L7 -> {target}")
    if module.gate_valid(load_state(state), "G1_INTEGRITY"):
        raise AssertionError("A prior-stage gate was replayed after stage_visit changed")

    reviewer_skill = installed_skill("academic-paper-reviewer")
    drift_report = artifacts / "L3-drift-review.md"
    dispatch(
        state,
        dispatch_id="L3-drift-review",
        role="reviewer",
        skill="academic-paper-reviewer",
        skill_path=reviewer_skill,
        instance="academic-paper-reviewer-L3-drift",
        outputs=[drift_report],
    )
    write_text(drift_report, "# Review\n\nShould be rejected because the Skill drifted.\n")
    before_drift = load_state(state)
    drifted = json.loads(json.dumps(before_drift))
    drifted["dispatches"]["L3-drift-review"]["skill_sha256"] = "0" * 64
    write_json(state, drifted)
    run(
        [
            "artifact",
            "--state",
            str(state),
            "--dispatch-id",
            "L3-drift-review",
            "--kind",
            "review_report",
            "--path",
            str(drift_report),
            "--frozen",
        ],
        expect_ok=False,
        contains="Skill content changed",
    )
    write_json(state, before_drift)

    run(["validate", "--state", str(state)], expect_ok=True)

    blocked_state = root / "blocked-workflow" / "pipeline_state.json"
    run(
        [
            "init",
            "--state",
            str(blocked_state),
            "--project-id",
            "blocked-self-test",
            "--source",
            str(source),
            "--mode",
            "execute",
            "--intensity",
            "quick",
        ],
        expect_ok=True,
    )
    run(
        [
            "blocker",
            "--state",
            str(blocked_state),
            "--action",
            "add",
            "--id",
            "missing-data",
            "--kind",
            "missing_evidence",
            "--description",
            "Synthetic data are missing.",
            "--required-action",
            "Author supplies the data.",
            "--run-status",
            "waiting_author",
        ],
        expect_ok=True,
    )
    blocked_output = artifacts / "blocked-producer-output.md"
    run(
        [
            "dispatch",
            "--state",
            str(blocked_state),
            "--id",
            "blocked-producer",
            "--role",
            "producer",
            "--skill",
            "academic-pipeline",
            "--skill-path",
            str(academic_pipeline),
            "--instance-id",
            "blocked-producer-instance",
            "--task-mode",
            "produce",
            "--output",
            str(blocked_output),
            "--write-scope",
            str(blocked_output),
            "--acceptance-check",
            "Output exists.",
            "--stop-condition",
            "Stop while evidence is missing.",
        ],
        expect_ok=False,
        contains="Open blocker(s) permit only",
    )
    documents_skill = installed_skill("documents")
    plan_only_output = artifacts / "blocked-plan-only-audit.md"
    dispatch(
        blocked_state,
        dispatch_id="blocked-plan-only",
        role="reviewer",
        skill="documents",
        skill_path=documents_skill,
        instance="documents-plan-only-instance",
        outputs=[plan_only_output],
        task_mode="plan-only",
    )
    if load_state(blocked_state)["run_status"] != "waiting_author":
        raise AssertionError("Read-only work must not clear waiting_author while a blocker remains open")

    late_candidate, adoption_manifest = build_l10_adoption_fixture(root)
    late_state = root / "late-workflow" / "pipeline_state.json"
    run(
        [
            "init",
            "--state",
            str(late_state),
            "--project-id",
            "late-entry-self-test",
            "--source",
            str(late_candidate),
            "--mode",
            "execute",
            "--intensity",
            "quick",
            "--entry-stage",
            "L10",
            "--manuscript-version",
            "M04",
            "--provenance-manifest",
            str(adoption_manifest),
        ],
        expect_ok=True,
    )
    late_state_data = load_state(late_state)
    if late_state_data["provenance_manifest"].get("candidate_dispatch_id") != "late-d-l9-candidate":
        raise AssertionError("Late-entry provenance did not bind the unique L9 candidate producer dispatch")

    preconfirm_output = artifacts / "late-preconfirm-review.md"
    run(
        [
            "dispatch",
            "--state",
            str(late_state),
            "--id",
            "late-preconfirm-review",
            "--role",
            "reviewer",
            "--skill",
            "paper-audit",
            "--skill-path",
            str(paper_audit),
            "--instance-id",
            "late-preconfirm-review-instance",
            "--task-mode",
            "re-audit",
            "--output",
            str(preconfirm_output),
            "--write-scope",
            str(preconfirm_output),
            "--acceptance-check",
            "Output exists.",
            "--stop-condition",
            "Stop until author provenance confirmation.",
        ],
        expect_ok=False,
        contains="must be confirmed by the author",
    )
    run(
        [
            "checkpoint",
            "--state",
            str(late_state),
            "--id",
            "LATE_ENTRY_PROVENANCE",
            "--decision",
            "CONFIRMED",
            "--record",
            str(adoption_manifest),
            "--actor",
            "author",
        ],
        expect_ok=True,
    )
    if load_state(late_state)["late_entry"] is not False:
        raise AssertionError("Author confirmation did not unlock the verified late-entry state")

    postconfirm_output = artifacts / "late-postconfirm-review.md"
    dispatch(
        late_state,
        dispatch_id="late-postconfirm-review",
        role="reviewer",
        skill="paper-audit",
        skill_path=paper_audit,
        instance="late-postconfirm-review-instance",
        outputs=[postconfirm_output],
        task_mode="re-audit",
    )
    run(
        [
            "dispatch",
            "--state",
            str(late_state),
            "--id",
            "late-illegal-source-reuse",
            "--role",
            "reviewer",
            "--skill",
            "paper-audit",
            "--skill-path",
            str(paper_audit),
            "--instance-id",
            "late-illegal-source-reuse-instance",
            "--task-mode",
            "re-audit",
            "--output",
            str(late_candidate),
            "--write-scope",
            str(late_candidate),
            "--acceptance-check",
            "Output exists.",
            "--stop-condition",
            "Stop on frozen-source reuse.",
        ],
        expect_ok=False,
        contains="cannot reuse frozen source file",
    )

    print("SELF-TEST PASS")
    print(f"Artifacts intentionally retained for inspection: {root}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
