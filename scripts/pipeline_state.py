#!/usr/bin/env python3
"""Fail-closed state manager for manuscript-refinement-pipeline.

The script never edits manuscript prose. It binds gates to an exact stage,
manuscript version/hash, structured issue ledger, checker, and report hash;
records file or directory artifacts; and enforces legal workflow transitions.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import re
import sys
import tempfile
from contextlib import contextmanager
from datetime import datetime, timezone
from io import StringIO
from pathlib import Path
from typing import Any, Iterator

from check_skill_dependencies import (
    PROFILES as DEPENDENCY_PROFILES,
    default_roots as dependency_roots,
    scan as scan_dependency_roots,
)


SCHEMA_VERSION = "1.3"
GATE_REPORT_SCHEMA_VERSION = "1.0"
PIPELINE_NAME = "manuscript-refinement-pipeline"
MODES = {"plan", "execute", "resume", "status", "audit-only"}
INTENSITIES = {"quick", "standard", "strict"}
PUBLICATION_TRACKS = {"chinese", "sci-english", "bilingual"}
RUN_STATUSES = {"active", "waiting_author", "blocked", "complete"}
ISSUE_LEVELS = ("P0", "P1", "P2", "P3")

STAGES = {
    "L0": "project initialization and version freeze",
    "L1": "deterministic integrity gate",
    "L2": "evidence statistics formula and reference repair",
    "L3": "independent multi-route review",
    "L4": "synthesis and author scope decision",
    "L5": "patch-based scientific revision",
    "L6": "numeric statistical formula and reference regression",
    "L7": "figure reconstruction and independent QA",
    "L8": "SCI English argument rebuilding",
    "L9": "language polishing and document formatting",
    "L10": "independent re-review",
    "L11": "final integrity and submission gates",
    "L12": "submission package",
}

ALLOWED_TRANSITIONS = {
    "L0": {"L1"},
    "L1": {"L2", "L3"},
    "L2": {"L1"},
    "L3": {"L4"},
    "L4": {"L2", "L5"},
    "L5": {"L6"},
    "L6": {"L2", "L5", "L7"},
    "L7": {"L2", "L5", "L8", "L9"},
    "L8": {"L5", "L9"},
    "L9": {"L5", "L8", "L10"},
    "L10": {"L2", "L5", "L8", "L9", "L11"},
    "L11": {"L2", "L5", "L8", "L9", "L12"},
    "L12": set(),
}

RECOVERY_TRANSITIONS = {
    ("L1", "L2"),
    ("L2", "L1"),
    ("L4", "L2"),
    ("L6", "L2"),
    ("L6", "L5"),
    ("L7", "L2"),
    ("L7", "L5"),
    ("L8", "L5"),
    ("L9", "L5"),
    ("L9", "L8"),
    ("L10", "L2"),
    ("L10", "L5"),
    ("L10", "L8"),
    ("L10", "L9"),
    ("L11", "L2"),
    ("L11", "L5"),
    ("L11", "L8"),
    ("L11", "L9"),
}

GATE_STAGE = {
    "G0_MATERIALS": "L0",
    "G1_INTEGRITY": "L1",
    "L3_REVIEWS_COMPLETE": "L3",
    "G2_AUTHOR_SCOPE": "L4",
    "L5_PATCH_APPLIED": "L5",
    "G3_SCIENCE_FREEZE": "L6",
    "L7_FIGURE_QA": "L7",
    "L9_CANDIDATE_FREEZE": "L9",
    "G4_REREVIEW": "L10",
    "G5_CONTENT": "L11",
    "G5_PAGE": "L11",
}

CHECKPOINT_STAGE = {
    "STRUCTURAL_REWRITE": {"L4", "L5"},
    "ENGLISH_STRUCTURE": {"L8"},
    "TARGET_JOURNAL_CHANGE": set(STAGES),
    "SUBMISSION_AUTHORIZATION": {"L11", "L12"},
    "LATE_ENTRY_PROVENANCE": set(STAGES) - {"L0"},
    "EXTRA_REVISION_ROUND": {"L10"},
}

FORWARD_REQUIREMENTS: dict[tuple[str, str], tuple[str, ...]] = {
    ("L0", "L1"): ("gate:G0_MATERIALS",),
    ("L1", "L3"): ("gate:G1_INTEGRITY", "issues:P0"),
    ("L3", "L4"): ("gate:L3_REVIEWS_COMPLETE",),
    ("L4", "L5"): ("gate:G2_AUTHOR_SCOPE",),
    ("L5", "L6"): ("gate:L5_PATCH_APPLIED",),
    ("L6", "L7"): ("gate:G3_SCIENCE_FREEZE", "issues:P0,P1"),
    ("L7", "L8"): ("gate:L7_FIGURE_QA", "issues:P0"),
    ("L7", "L9"): ("gate:L7_FIGURE_QA", "issues:P0"),
    ("L8", "L9"): ("checkpoint:ENGLISH_STRUCTURE",),
    ("L9", "L10"): ("gate:L9_CANDIDATE_FREEZE", "issues:P0"),
    ("L10", "L11"): ("gate:G4_REREVIEW", "issues:P0,P1"),
    ("L11", "L12"): (
        "gate:G5_CONTENT",
        "gate:G5_PAGE",
        "checkpoint:SUBMISSION_AUTHORIZATION",
        "issues:P0,P1,P2",
    ),
}

ISSUE_GATE_LEVELS = {
    "G1_INTEGRITY": ("P0",),
    "G3_SCIENCE_FREEZE": ("P0", "P1"),
    "L7_FIGURE_QA": ("P0",),
    "L9_CANDIDATE_FREEZE": ("P0",),
    "G4_REREVIEW": ("P0", "P1"),
    "G5_CONTENT": ("P0", "P1", "P2"),
}

INDEPENDENT_CHECKER_GATES = {
    "G1_INTEGRITY",
    "G3_SCIENCE_FREEZE",
    "L7_FIGURE_QA",
    "G4_REREVIEW",
    "G5_CONTENT",
    "G5_PAGE",
}

MANUSCRIPT_KINDS = {"source_manuscript", "manuscript", "latex_project"}
LATE_ENTRY_STAGES = {"L10", "L11"}
LATE_ENTRY_GATES = {
    "L10": ("L9_CANDIDATE_FREEZE",),
    "L11": ("L9_CANDIDATE_FREEZE", "G4_REREVIEW"),
}
LATE_ENTRY_REQUIRED_KINDS = {
    "L10": {
        "review_report",
        "revision_patch",
        "apply_report",
        "response_matrix",
        "regression_report",
        "semantic_regression",
    },
    "L11": {
        "review_report",
        "revision_patch",
        "apply_report",
        "response_matrix",
        "regression_report",
        "semantic_regression",
        "re_review_report",
    },
}
L11_ALLOWED_ARTIFACT_KINDS = {
    "master_issue_ledger",
    "reference_report",
    "data_availability_report",
    "final_integrity_report",
    "submission_pdf",
    "submission_manifest",
    "page_qa",
    "gate_report",
    "audit_report",
}
EXPECTED_REVIEW_ROUTES = {"academic-paper-reviewer", "nature-reviewer", "paper-audit"}
EXPECTED_GATE_SKILLS = {
    "G1_INTEGRITY": {"paper-audit"},
    "G3_SCIENCE_FREEZE": {"paper-audit"},
    "L7_FIGURE_QA": {"scientific-visualization"},
    "G4_REREVIEW": {"academic-paper-reviewer", "nature-reviewer"},
    "G5_CONTENT": {"paper-audit"},
    "G5_PAGE": {"documents", "pdf"},
}
DISPATCH_ROLES = {"producer", "renderer", "reviewer", "gate", "author"}
BLOCKER_SAFE_TASK_MODES = {"plan-only", "read-only", "audit-only", "status", "fact-check", "citation-check"}
STAGE_SKILL_ROLES: dict[str, dict[str, set[str]]] = {
    "L0": {
        "academic-pipeline": {"producer", "gate"},
        "documents": {"reviewer"},
        "pdf": {"reviewer"},
    },
    "L1": {
        "paper-audit": {"reviewer", "gate"},
        "nature-statistics": {"reviewer"},
        "nature-ref-verifier": {"reviewer"},
        "documents": {"reviewer"},
        "pdf": {"reviewer"},
    },
    "L2": {
        "academic-pipeline": {"producer"},
        "academic-paper": {"producer"},
        "nature-statistics": {"reviewer", "producer"},
        "nature-ref-verifier": {"reviewer", "producer"},
        "academic-search": {"producer"},
        "bib-search-citation": {"producer"},
        "nature-data": {"producer", "reviewer"},
        "paper-audit": {"reviewer", "gate"},
    },
    "L3": {
        "academic-paper-reviewer": {"reviewer"},
        "nature-reviewer": {"reviewer"},
        "paper-audit": {"reviewer"},
        "academic-pipeline": {"gate"},
    },
    "L4": {"academic-pipeline": {"producer", "gate"}},
    "L5": {
        "academic-paper": {"producer"},
        "academic-pipeline": {"gate"},
        "paper-audit": {"reviewer", "gate"},
    },
    "L6": {
        "paper-audit": {"reviewer", "gate"},
        "nature-statistics": {"producer", "reviewer", "gate"},
        "nature-ref-verifier": {"producer", "reviewer", "gate"},
        "academic-pipeline": {"producer"},
    },
    "L7": {
        "research-figure-design": {"producer"},
        "nature-figure": {"producer"},
        "scientific-visualization": {"reviewer", "gate"},
    },
    "L8": {
        "nature-writing": {"producer"},
        "paper-audit": {"reviewer", "gate"},
        "nature-reviewer": {"reviewer"},
        "academic-pipeline": {"gate"},
    },
    "L9": {
        "nature-polishing": {"producer"},
        "nature-writing": {"producer"},
        "latex-paper-en": {"producer"},
        "documents": {"producer"},
        "nature-data": {"producer", "reviewer"},
        "paper-audit": {"reviewer", "gate"},
    },
    "L10": {
        "academic-paper-reviewer": {"reviewer", "gate"},
        "nature-reviewer": {"reviewer", "gate"},
        "paper-audit": {"reviewer"},
        "academic-pipeline": {"producer"},
    },
    "L11": {
        "paper-audit": {"reviewer", "gate"},
        "nature-ref-verifier": {"reviewer", "gate"},
        "nature-data": {"reviewer", "gate"},
        "academic-pipeline": {"gate"},
        "documents": {"renderer", "reviewer", "gate"},
        "pdf": {"renderer", "reviewer", "gate"},
        "latex-paper-en": {"renderer"},
    },
    "L12": {},
}
LEDGER_RESOLUTION_EVIDENCE_KINDS = {
    "revision_patch",
    "apply_report",
    "response_matrix",
    "regression_report",
    "semantic_regression",
    "audit_report",
    "review_report",
    "re_review_report",
    "figure_qa",
    "figure_package_validation",
    "reference_report",
    "data_availability_report",
    "final_integrity_report",
    "gate_report",
    "page_qa",
}
LEDGER_RECHECK_EVIDENCE_KINDS = {
    "regression_report",
    "semantic_regression",
    "audit_report",
    "review_report",
    "re_review_report",
    "figure_qa",
    "figure_package_validation",
    "reference_report",
    "final_integrity_report",
    "gate_report",
    "page_qa",
}
LEDGER_REQUIRED_GATES = set(ISSUE_GATE_LEVELS) | {"G2_AUTHOR_SCOPE", "L5_PATCH_APPLIED", "L9_CANDIDATE_FREEZE"}
CURRENT_VISIT_REQUIRED_ARTIFACTS: dict[str, tuple[str, ...]] = {
    "G0_MATERIALS": ("project_manifest", "evidence_inventory"),
    "G1_INTEGRITY": ("audit_report",),
    "L3_REVIEWS_COMPLETE": ("review_report",),
    "G2_AUTHOR_SCOPE": ("master_issue_ledger",),
    "L5_PATCH_APPLIED": ("@current_manuscript", "revision_patch", "apply_report", "response_matrix"),
    "G3_SCIENCE_FREEZE": ("regression_report",),
    "L7_FIGURE_QA": (
        "figure_contract",
        "figure_build_manifest",
        "figure_export",
        "figure_package_validation",
        "figure_qa",
    ),
    "L9_CANDIDATE_FREEZE": ("@current_manuscript", "semantic_regression"),
    "G4_REREVIEW": ("re_review_report",),
    "G5_CONTENT": ("final_integrity_report", "reference_report", "data_availability_report", "submission_manifest"),
    "G5_PAGE": ("submission_pdf", "page_qa"),
}
ALL_GATE_EVIDENCE_KINDS = {
    "review_report",
    "re_review_report",
    "figure_contract",
    "figure_build_manifest",
    "figure_export",
    "figure_package_validation",
    "figure_qa",
}
REQUIRED_ARTIFACT_SKILLS: dict[tuple[str, str], set[str]] = {
    ("G0_MATERIALS", "project_manifest"): {"academic-pipeline"},
    ("G0_MATERIALS", "evidence_inventory"): {"academic-pipeline"},
    ("G1_INTEGRITY", "audit_report"): {"paper-audit"},
    ("G2_AUTHOR_SCOPE", "master_issue_ledger"): {"academic-pipeline"},
    ("L5_PATCH_APPLIED", "@current_manuscript"): {"academic-paper"},
    ("L5_PATCH_APPLIED", "revision_patch"): {"academic-paper"},
    ("L5_PATCH_APPLIED", "apply_report"): {"academic-paper"},
    ("L5_PATCH_APPLIED", "response_matrix"): {"academic-paper"},
    ("G3_SCIENCE_FREEZE", "regression_report"): {"paper-audit", "nature-statistics", "nature-ref-verifier"},
    ("L7_FIGURE_QA", "figure_contract"): {"research-figure-design", "nature-figure"},
    ("L7_FIGURE_QA", "figure_build_manifest"): {"research-figure-design", "nature-figure"},
    ("L7_FIGURE_QA", "figure_export"): {"research-figure-design", "nature-figure"},
    ("L7_FIGURE_QA", "figure_package_validation"): {"scientific-visualization"},
    ("L7_FIGURE_QA", "figure_qa"): {"scientific-visualization"},
    ("L9_CANDIDATE_FREEZE", "@current_manuscript"): {"nature-polishing", "latex-paper-en", "documents", "nature-writing"},
    ("L9_CANDIDATE_FREEZE", "semantic_regression"): {"paper-audit"},
    ("G5_CONTENT", "final_integrity_report"): {"paper-audit"},
    ("G5_CONTENT", "reference_report"): {"nature-ref-verifier"},
    ("G5_CONTENT", "data_availability_report"): {"nature-data"},
    ("G5_CONTENT", "submission_manifest"): {"academic-pipeline"},
    ("G5_PAGE", "submission_pdf"): {"documents", "pdf", "latex-paper-en"},
    ("G5_PAGE", "page_qa"): {"documents", "pdf"},
}
AUDIT_ONLY_ARTIFACT_KINDS = {
    "project_manifest",
    "terminology_ledger",
    "evidence_inventory",
    "gate_report",
    "review_report",
    "master_issue_ledger",
    "reference_report",
    "audit_report",
}
OPEN_STATUSES = {"open", "in_progress", "deferred"}
CLOSED_STATUSES = {"resolved", "limitation", "rejected_with_reason"}
OPEN_VERDICTS = {"partial", "unresolved", "made_worse", "regressed", "persisting", "new"}


class StateError(RuntimeError):
    pass


def now_utc() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def canonical_path(value: str | Path) -> Path:
    return Path(value).expanduser().resolve()


def is_within(path: Path, parent: Path) -> bool:
    try:
        path.relative_to(parent)
        return True
    except ValueError:
        return False


def ensure_outside_frozen_source(state: dict[str, Any], path: Path, *, label: str) -> None:
    for source in state.get("artifacts", []):
        if not source.get("frozen") or not (source.get("kind") == "source_manuscript" or source.get("dispatch_id") == "INIT"):
            continue
        source_path = Path(source["path"])
        if source.get("path_type") == "directory" and is_within(path, source_path):
            raise StateError(f"{label} must be outside frozen source directory: {source_path}")
        if source.get("path_type") == "file" and path == source_path:
            raise StateError(f"{label} cannot reuse frozen source file: {source_path}")


def hash_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_bytes_snapshot(path: Path, *, label: str) -> tuple[bytes, str]:
    """Read one immutable byte snapshot and hash exactly those bytes."""
    try:
        payload = path.read_bytes()
    except OSError as exc:
        raise StateError(f"Cannot read {label}: {exc}") from exc
    return payload, hashlib.sha256(payload).hexdigest()


def read_json_snapshot(path: Path, *, label: str) -> tuple[Any, str]:
    payload, digest = read_bytes_snapshot(path, label=label)
    try:
        text = payload.decode("utf-8", errors="strict")
        root = json.loads(text)
    except (UnicodeError, json.JSONDecodeError) as exc:
        raise StateError(f"Cannot parse {label} as strict UTF-8 JSON: {exc}") from exc
    return root, digest


def hash_path(path: Path) -> tuple[str, str, int]:
    if path.is_file():
        return "file", hash_file(path), 1
    if not path.is_dir():
        raise StateError(f"Artifact path does not exist: {path}")
    digest = hashlib.sha256()
    files = sorted((item for item in path.rglob("*") if item.is_file()), key=lambda item: item.relative_to(path).as_posix())
    for item in files:
        relative = item.relative_to(path).as_posix()
        digest.update(relative.encode("utf-8"))
        digest.update(b"\0")
        digest.update(bytes.fromhex(hash_file(item)))
        digest.update(b"\0")
    return "directory", digest.hexdigest(), len(files)


@contextmanager
def state_lock(state_path: Path) -> Iterator[None]:
    lock_path = state_path.with_name(state_path.name + ".lock")
    lock_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        descriptor = os.open(str(lock_path), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError as exc:
        raise StateError(f"State is locked by another writer or a stale lock exists: {lock_path}") from exc
    try:
        try:
            os.write(descriptor, f"pid={os.getpid()} time={now_utc()}\n".encode("utf-8"))
        finally:
            os.close(descriptor)
        yield
    finally:
        try:
            lock_path.unlink()
        except FileNotFoundError:
            pass


def append_event(state: dict[str, Any], event: str, **details: Any) -> None:
    timestamp = now_utc()
    state["updated_at"] = timestamp
    state["history"].append({"time": timestamp, "event": event, **details})


def validate_artifact_record(record: Any, index: int) -> list[str]:
    errors: list[str] = []
    required = {
        "kind",
        "path",
        "path_type",
        "file_count",
        "version",
        "stage",
        "stage_visit_id",
        "sha256",
        "frozen",
        "producer",
        "dispatch_id",
        "recorded_at",
    }
    if not isinstance(record, dict):
        return [f"artifacts[{index}] must be an object"]
    missing = required - set(record)
    if missing:
        errors.append(f"artifacts[{index}] missing: {', '.join(sorted(missing))}")
    if record.get("path_type") not in {"file", "directory"}:
        errors.append(f"artifacts[{index}].path_type is invalid")
    if not isinstance(record.get("file_count"), int) or record.get("file_count", -1) < 0:
        errors.append(f"artifacts[{index}].file_count is invalid")
    if record.get("stage") not in STAGES:
        errors.append(f"artifacts[{index}].stage is invalid")
    if not re.fullmatch(r"L(?:[0-9]|1[0-2])-\d+", str(record.get("stage_visit_id", ""))):
        errors.append(f"artifacts[{index}].stage_visit_id is invalid")
    elif str(record.get("stage_visit_id", "")).split("-", 1)[0] != record.get("stage"):
        errors.append(f"artifacts[{index}] stage/stage_visit_id mismatch")
    if not Path(str(record.get("path", ""))).is_absolute():
        errors.append(f"artifacts[{index}].path must be absolute")
    if not re.fullmatch(r"M\d{2,}", str(record.get("version", ""))):
        errors.append(f"artifacts[{index}].version is invalid")
    if not re.fullmatch(r"[0-9a-f]{64}", str(record.get("sha256", ""))):
        errors.append(f"artifacts[{index}].sha256 is invalid")
    if not isinstance(record.get("frozen"), bool):
        errors.append(f"artifacts[{index}].frozen must be boolean")
    if not str(record.get("producer", "")).strip():
        errors.append(f"artifacts[{index}].producer is required")
    if not str(record.get("dispatch_id", "")).strip():
        errors.append(f"artifacts[{index}].dispatch_id is required")
    return errors


def validate_state(data: Any) -> list[str]:
    if not isinstance(data, dict):
        return ["root must be a JSON object"]
    errors: list[str] = []
    required = {
        "schema_version",
        "pipeline",
        "state_revision",
        "stage_epoch",
        "stage_visit_id",
        "project_id",
        "mode",
        "intensity",
        "run_status",
        "target_journal",
        "current_stage",
        "manuscript_version",
        "revision_round",
        "late_entry",
        "provenance_manifest",
        "gates",
        "checkpoints",
        "open_issues",
        "blockers",
        "dispatches",
        "artifacts",
        "history",
    }
    missing = required - set(data)
    if missing:
        errors.append("missing keys: " + ", ".join(sorted(missing)))
    if data.get("schema_version") != SCHEMA_VERSION:
        errors.append(f"schema_version must be {SCHEMA_VERSION}")
    if data.get("pipeline") != PIPELINE_NAME:
        errors.append(f"pipeline must be {PIPELINE_NAME}")
    if not isinstance(data.get("state_revision"), int) or data.get("state_revision", -1) < 0:
        errors.append("state_revision must be a non-negative integer")
    if not isinstance(data.get("stage_epoch"), int) or data.get("stage_epoch", -1) < 0:
        errors.append("stage_epoch must be a non-negative integer")
    if not re.fullmatch(r"L(?:[0-9]|1[0-2])-\d+", str(data.get("stage_visit_id", ""))):
        errors.append("stage_visit_id is invalid")
    elif str(data.get("stage_visit_id", "")).split("-", 1)[0] != data.get("current_stage"):
        errors.append("current_stage and stage_visit_id do not match")
    if data.get("mode") not in MODES:
        errors.append("mode is unknown")
    if data.get("intensity") not in INTENSITIES:
        errors.append("intensity is unknown")
    if data.get("publication_track", "sci-english") not in PUBLICATION_TRACKS:
        errors.append("publication_track is unknown")
    if data.get("run_status") not in RUN_STATUSES:
        errors.append("run_status is unknown")
    if data.get("current_stage") not in STAGES:
        errors.append("current_stage is unknown")
    if not re.fullmatch(r"M\d{2,}", str(data.get("manuscript_version", ""))):
        errors.append("manuscript_version must look like M00, M01, ...")
    if not isinstance(data.get("revision_round"), int) or data.get("revision_round", -1) < 0:
        errors.append("revision_round must be a non-negative integer")
    if not isinstance(data.get("late_entry"), bool):
        errors.append("late_entry must be boolean")
    if data.get("late_entry") and not isinstance(data.get("provenance_manifest"), dict):
        errors.append("late entry requires provenance_manifest")

    issues = data.get("open_issues")
    if not isinstance(issues, dict):
        errors.append("open_issues must be an object")
    else:
        assessed = issues.get("assessed")
        if not isinstance(assessed, bool):
            errors.append("open_issues.assessed must be boolean")
        for level in ISSUE_LEVELS:
            value = issues.get(level)
            if assessed and (not isinstance(value, int) or value < 0):
                errors.append(f"open_issues.{level} must be a non-negative integer when assessed")
            if not assessed and value is not None:
                errors.append(f"open_issues.{level} must be null before assessment")
        if assessed:
            if not issues.get("ledger") or not re.fullmatch(r"[0-9a-f]{64}", str(issues.get("ledger_sha256", ""))):
                errors.append("assessed issues require ledger path and SHA-256")
            if not re.fullmatch(r"M\d{2,}", str(issues.get("manuscript_version", ""))):
                errors.append("assessed issues require manuscript_version")
            if not re.fullmatch(r"[0-9a-f]{64}", str(issues.get("manuscript_sha256", ""))):
                errors.append("assessed issues require manuscript_sha256")

    gates = data.get("gates")
    if not isinstance(gates, dict):
        errors.append("gates must be an object")
    else:
        gate_fields = {
            "decision",
            "report_path",
            "report_sha256",
            "checker",
            "checker_skill",
            "checker_skill_path",
            "checker_skill_sha256",
            "dispatch_id",
            "input_path",
            "input_sha256",
            "stage",
            "stage_visit_id",
            "manuscript_version",
            "recorded_at",
        }
        for gate_id, record in gates.items():
            if gate_id not in GATE_STAGE or not isinstance(record, dict):
                errors.append(f"invalid gate record: {gate_id}")
                continue
            missing_gate = gate_fields - set(record)
            if missing_gate:
                errors.append(f"gate {gate_id} missing: {', '.join(sorted(missing_gate))}")
            if record.get("decision") not in {"PASS", "FAIL", "PENDING"}:
                errors.append(f"gate {gate_id} decision is invalid")
            if record.get("stage") != GATE_STAGE[gate_id]:
                errors.append(f"gate {gate_id} recorded at wrong stage")
            if not re.fullmatch(r"L(?:[0-9]|1[0-2])-\d+", str(record.get("stage_visit_id", ""))):
                errors.append(f"gate {gate_id} stage_visit_id is invalid")
            elif str(record.get("stage_visit_id", "")).split("-", 1)[0] != record.get("stage"):
                errors.append(f"gate {gate_id} stage/stage_visit_id mismatch")

    checkpoints = data.get("checkpoints")
    if not isinstance(checkpoints, dict):
        errors.append("checkpoints must be an object")
    else:
        checkpoint_fields = {
            "decision",
            "record_path",
            "record_sha256",
            "actor",
            "stage",
            "stage_visit_id",
            "manuscript_version",
            "input_path",
            "input_sha256",
            "recorded_at",
        }
        for checkpoint_id, record in checkpoints.items():
            if checkpoint_id not in CHECKPOINT_STAGE or not isinstance(record, dict):
                errors.append(f"invalid checkpoint record: {checkpoint_id}")
                continue
            missing_checkpoint = checkpoint_fields - set(record)
            if missing_checkpoint:
                errors.append(f"checkpoint {checkpoint_id} missing: {', '.join(sorted(missing_checkpoint))}")
            if record.get("decision") not in {"CONFIRMED", "REJECTED", "PENDING"}:
                errors.append(f"checkpoint {checkpoint_id} decision is invalid")
            if record.get("stage") not in CHECKPOINT_STAGE[checkpoint_id]:
                errors.append(f"checkpoint {checkpoint_id} recorded at wrong stage")

    blockers = data.get("blockers")
    if not isinstance(blockers, list):
        errors.append("blockers must be an array")
    else:
        for index, blocker in enumerate(blockers):
            if not isinstance(blocker, dict) or not {"blocker_id", "kind", "description", "required_action", "status", "created_at"} <= set(blocker):
                errors.append(f"blockers[{index}] is invalid")

    dispatches = data.get("dispatches")
    if not isinstance(dispatches, dict):
        errors.append("dispatches must be an object")
    else:
        dispatch_fields = {
            "dispatch_id",
            "role",
            "skill",
            "skill_path",
            "skill_sha256",
            "instance_id",
            "stage",
            "stage_visit_id",
            "manuscript_version",
            "input_path",
            "input_sha256",
            "output_paths",
            "task_mode",
            "write_scope",
            "acceptance_checks",
            "stop_conditions",
            "created_at",
        }
        for dispatch_id, record in dispatches.items():
            if not isinstance(record, dict) or dispatch_fields - set(record):
                errors.append(f"dispatch {dispatch_id} is incomplete")
                continue
            if record.get("dispatch_id") != dispatch_id:
                errors.append(f"dispatch key/id mismatch: {dispatch_id}")
            if record.get("role") not in DISPATCH_ROLES:
                errors.append(f"dispatch {dispatch_id} role is invalid")
            if record.get("stage") not in STAGES:
                errors.append(f"dispatch {dispatch_id} stage is invalid")
            elif record.get("role") in DISPATCH_ROLES:
                try:
                    ensure_stage_skill_role(
                        str(record.get("stage")), str(record.get("skill")), str(record.get("role"))
                    )
                except StateError as exc:
                    errors.append(f"dispatch {dispatch_id} authorization is invalid: {exc}")
            if not re.fullmatch(r"L(?:[0-9]|1[0-2])-\d+", str(record.get("stage_visit_id", ""))):
                errors.append(f"dispatch {dispatch_id} stage_visit_id is invalid")
            elif str(record.get("stage_visit_id", "")).split("-", 1)[0] != record.get("stage"):
                errors.append(f"dispatch {dispatch_id} stage/stage_visit_id mismatch")
            if not re.fullmatch(r"M\d{2,}", str(record.get("manuscript_version", ""))):
                errors.append(f"dispatch {dispatch_id} manuscript_version is invalid")
            if not re.fullmatch(r"[0-9a-f]{64}", str(record.get("input_sha256", ""))):
                errors.append(f"dispatch {dispatch_id} input_sha256 is invalid")
            if not isinstance(record.get("output_paths"), list) or not all(isinstance(item, str) and item for item in record.get("output_paths", [])):
                errors.append(f"dispatch {dispatch_id} output_paths is invalid")
            if not isinstance(record.get("task_mode"), str) or not record.get("task_mode", "").strip():
                errors.append(f"dispatch {dispatch_id} task_mode is invalid")
            for field in ("write_scope", "acceptance_checks", "stop_conditions"):
                value = record.get(field)
                if not isinstance(value, list) or not value or not all(isinstance(item, str) and item.strip() for item in value):
                    errors.append(f"dispatch {dispatch_id} {field} is invalid")
            if isinstance(record.get("write_scope"), list) and set(record.get("write_scope", [])) != set(record.get("output_paths", [])):
                errors.append(f"dispatch {dispatch_id} write_scope must equal output_paths")
            if record.get("role") == "author":
                if record.get("skill") != "author" or record.get("skill_path") is not None or record.get("skill_sha256") is not None:
                    errors.append(f"dispatch {dispatch_id} author identity is invalid")
            elif not record.get("skill_path") or not re.fullmatch(r"[0-9a-f]{64}", str(record.get("skill_sha256", ""))):
                errors.append(f"dispatch {dispatch_id} requires a Skill path/hash")

    artifacts = data.get("artifacts")
    if not isinstance(artifacts, list):
        errors.append("artifacts must be an array")
    else:
        for index, record in enumerate(artifacts):
            errors.extend(validate_artifact_record(record, index))
            if isinstance(record, dict) and record.get("dispatch_id") != "INIT" and record.get("dispatch_id") not in (dispatches or {}):
                errors.append(f"artifacts[{index}] references unknown dispatch_id")
            elif isinstance(record, dict) and record.get("dispatch_id") != "INIT" and isinstance(dispatches, dict):
                dispatch = dispatches[record["dispatch_id"]]
                if (
                    record.get("producer") != dispatch.get("instance_id")
                    or record.get("stage") != dispatch.get("stage")
                    or record.get("stage_visit_id") != dispatch.get("stage_visit_id")
                ):
                    errors.append(f"artifacts[{index}] identity/stage does not match its dispatch")
    if isinstance(gates, dict) and isinstance(dispatches, dict):
        for gate_id, record in gates.items():
            if isinstance(record, dict) and record.get("dispatch_id") not in dispatches:
                errors.append(f"gate {gate_id} references unknown dispatch_id")
            elif isinstance(record, dict):
                dispatch = dispatches[record["dispatch_id"]]
                if (
                    record.get("checker") != dispatch.get("instance_id")
                    or record.get("checker_skill") != dispatch.get("skill")
                    or record.get("checker_skill_path") != dispatch.get("skill_path")
                    or record.get("checker_skill_sha256") != dispatch.get("skill_sha256")
                    or record.get("stage") != dispatch.get("stage")
                    or record.get("stage_visit_id") != dispatch.get("stage_visit_id")
                ):
                    errors.append(f"gate {gate_id} checker/stage does not match its dispatch")
    if not isinstance(data.get("history"), list):
        errors.append("history must be an array")
    return errors


def read_state(path: Path) -> dict[str, Any]:
    if not path.is_file():
        raise StateError(f"State file does not exist: {path}")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise StateError(f"Cannot read valid JSON state: {exc}") from exc
    errors = validate_state(data)
    if errors:
        raise StateError("Invalid state:\n- " + "\n- ".join(errors))
    return data


def write_state(path: Path, state: dict[str, Any], *, increment_revision: bool = True) -> None:
    if increment_revision:
        state["state_revision"] = int(state.get("state_revision", 0)) + 1
    errors = validate_state(state)
    if errors:
        raise StateError("Refusing to write invalid state:\n- " + "\n- ".join(errors))
    path.parent.mkdir(parents=True, exist_ok=True)
    temp_name: str | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            newline="\n",
            dir=path.parent,
            prefix=path.name + ".",
            suffix=".tmp",
            delete=False,
        ) as handle:
            temp_name = handle.name
            json.dump(state, handle, ensure_ascii=False, indent=2)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp_name, path)
        temp_name = None
    finally:
        if temp_name:
            try:
                Path(temp_name).unlink()
            except FileNotFoundError:
                pass


def find_artifacts(state: dict[str, Any], *, kind: str | None = None, version: str | None = None) -> list[dict[str, Any]]:
    rows = state["artifacts"]
    if kind is not None:
        rows = [item for item in rows if item.get("kind") == kind]
    if version is not None:
        rows = [item for item in rows if item.get("version") == version]
    return rows


def current_manuscript(state: dict[str, Any]) -> dict[str, Any]:
    candidates = [
        item
        for item in state["artifacts"]
        if item.get("kind") in MANUSCRIPT_KINDS
        and item.get("version") == state["manuscript_version"]
        and item.get("frozen") is True
    ]
    if not candidates:
        raise StateError(f"No frozen manuscript artifact is registered for {state['manuscript_version']}")
    return candidates[-1]


def verify_record(record: dict[str, Any]) -> None:
    path = Path(record["path"])
    path_type, digest, file_count = hash_path(path)
    if path_type != record["path_type"] or file_count != record["file_count"] or digest != record["sha256"]:
        raise StateError(f"Frozen artifact changed: {path}")


def verify_frozen_artifacts(state: dict[str, Any]) -> int:
    verified_provenance = verify_provenance(state)
    verify_dispatches(state, verified_provenance=verified_provenance)
    count = 0
    for record in state["artifacts"]:
        if record.get("frozen"):
            verify_record(record)
            count += 1
    return count


def verify_issue_ledger(state: dict[str, Any]) -> None:
    issues = state["open_issues"]
    if not issues.get("assessed"):
        raise StateError("Issue ledger is UNASSESSED")
    manuscript = current_manuscript(state)
    verify_record(manuscript)
    if issues.get("manuscript_version") != state["manuscript_version"] or issues.get("manuscript_sha256") != manuscript["sha256"]:
        raise StateError("Issue counts were not computed for the current manuscript version/hash")
    ledger = Path(issues["ledger"])
    if not ledger.is_file():
        raise StateError("Issue ledger is missing")
    counts, row_count, digest, evidence_paths = read_structured_ledger(
        ledger,
        expected_version=state["manuscript_version"],
        expected_manuscript_sha256=manuscript["sha256"],
    )
    if digest != issues.get("ledger_sha256"):
        raise StateError("Issue ledger changed since issue counts were computed")
    if row_count != issues.get("row_count") or any(counts[level] != issues.get(level) for level in ISSUE_LEVELS):
        raise StateError("Stored issue counts do not match the authoritative ledger")
    ensure_ledger_evidence_registered(state, evidence_paths)


def validate_ledger_evidence_records(
    *,
    artifacts: list[dict[str, Any]],
    dispatches: dict[str, dict[str, Any]],
    evidence_requirements: list[dict[str, str]],
    version: str,
    manuscript_path: str,
    manuscript_sha256: str,
) -> None:
    resolved: dict[str, dict[str, tuple[dict[str, Any], dict[str, Any]]]] = {}
    for requirement in evidence_requirements:
        raw_path = requirement["path"]
        evidence_role = requirement["evidence_role"]
        allowed_kinds = (
            LEDGER_RECHECK_EVIDENCE_KINDS
            if evidence_role == "independent_recheck"
            else LEDGER_RESOLUTION_EVIDENCE_KINDS
        )
        candidates = [
            item
            for item in artifacts
            if item.get("path") == raw_path
            and item.get("version") == version
            and item.get("frozen") is True
            and item.get("kind") in allowed_kinds
            and item.get("path") != manuscript_path
        ]
        selected: tuple[dict[str, Any], dict[str, Any]] | None = None
        for candidate in reversed(candidates):
            dispatch = dispatches.get(str(candidate.get("dispatch_id")))
            if not dispatch:
                continue
            if evidence_role == "independent_recheck":
                if dispatch.get("role") not in {"reviewer", "gate"}:
                    continue
                if (
                    dispatch.get("manuscript_version") != version
                    or dispatch.get("input_path") != manuscript_path
                    or dispatch.get("input_sha256") != manuscript_sha256
                ):
                    continue
            selected = (candidate, dispatch)
            break
        if selected is None:
            raise StateError(
                f"Ledger {evidence_role} evidence is not an allowed frozen current-version artifact: {raw_path}"
            )
        verify_record(selected[0])
        issue_records = resolved.setdefault(requirement["issue_id"], {})
        issue_records[evidence_role] = selected

    for issue_id, records in resolved.items():
        resolution = records.get("resolution")
        recheck = records.get("independent_recheck")
        if not recheck:
            continue
        if not resolution:
            raise StateError(f"Issue {issue_id} has independent recheck evidence without resolution evidence")
        resolution_record, resolution_dispatch = resolution
        recheck_record, recheck_dispatch = recheck
        if resolution_record["path"] == recheck_record["path"]:
            raise StateError(f"Issue {issue_id} must use separate resolution and independent-recheck evidence")
        if (
            resolution_dispatch.get("dispatch_id") == recheck_dispatch.get("dispatch_id")
            or resolution_dispatch.get("instance_id") == recheck_dispatch.get("instance_id")
        ):
            raise StateError(f"Issue {issue_id} independent recheck must use a fresh dispatch and instance")


def ensure_ledger_evidence_registered(
    state: dict[str, Any], evidence_requirements: list[dict[str, str]]
) -> None:
    manuscript = current_manuscript(state)
    validate_ledger_evidence_records(
        artifacts=state["artifacts"],
        dispatches=state["dispatches"],
        evidence_requirements=evidence_requirements,
        version=state["manuscript_version"],
        manuscript_path=manuscript["path"],
        manuscript_sha256=manuscript["sha256"],
    )


def issue_counts(state: dict[str, Any]) -> dict[str, int]:
    verify_issue_ledger(state)
    return {level: int(state["open_issues"][level]) for level in ISSUE_LEVELS}


def ensure_mode_allows_mutation(state: dict[str, Any], operation: str, *, artifact_kind: str | None = None) -> None:
    mode = state["mode"]
    if mode in {"plan", "status"}:
        raise StateError(f"Mode {mode} is read-only; {operation} is not allowed")
    if mode == "audit-only" and artifact_kind and artifact_kind not in AUDIT_ONLY_ARTIFACT_KINDS:
        raise StateError(f"audit-only mode cannot register producer artifact kind: {artifact_kind}")


def unresolved_blockers(state: dict[str, Any]) -> list[dict[str, Any]]:
    return [item for item in state["blockers"] if item.get("status") == "open"]


def checkpoint_valid(state: dict[str, Any], checkpoint_id: str) -> bool:
    record = state["checkpoints"].get(checkpoint_id)
    if not record or record.get("decision") != "CONFIRMED":
        return False
    if (
        record.get("stage") != state["current_stage"]
        or record.get("stage_visit_id") != state["stage_visit_id"]
        or record.get("stage") not in CHECKPOINT_STAGE[checkpoint_id]
        or record.get("manuscript_version") != state["manuscript_version"]
    ):
        return False
    path = Path(record.get("record_path", ""))
    try:
        manuscript = current_manuscript(state)
        verify_record(manuscript)
    except StateError:
        return False
    return (
        path.is_file()
        and hash_file(path) == record.get("record_sha256")
        and record.get("actor") == "author"
        and record.get("input_path") == manuscript.get("path")
        and record.get("input_sha256") == manuscript.get("sha256")
    )


def gate_valid(state: dict[str, Any], gate_id: str) -> bool:
    record = state["gates"].get(gate_id)
    if not record or record.get("decision") != "PASS":
        return False
    if (
        record.get("stage") != state["current_stage"]
        or record.get("stage_visit_id") != state["stage_visit_id"]
        or record.get("manuscript_version") != state["manuscript_version"]
    ):
        return False
    try:
        manuscript = current_manuscript(state)
        verify_record(manuscript)
        if record.get("input_path") != manuscript["path"] or record.get("input_sha256") != manuscript["sha256"]:
            return False
        dispatch = validate_dispatch_current(state, str(record.get("dispatch_id", "")))
        if (
            record.get("checker") != dispatch.get("instance_id")
            or record.get("checker_skill") != dispatch.get("skill")
            or record.get("checker_skill_path") != dispatch.get("skill_path")
            or record.get("checker_skill_sha256") != dispatch.get("skill_sha256")
        ):
            return False
        validate_gate_independence(state, gate_id, dispatch)
        report = Path(record.get("report_path", ""))
        _, report_digest = validate_gate_report(
            state,
            gate_id=gate_id,
            decision="PASS",
            report=report,
            dispatch=dispatch,
        )
        if report_digest != record.get("report_sha256"):
            return False
        report_artifacts = [
            item
            for item in find_artifacts(state, kind="gate_report", version=state["manuscript_version"])
            if item.get("path") == str(report)
            and item.get("sha256") == report_digest
            and item.get("frozen") is True
            and item.get("stage_visit_id") == state["stage_visit_id"]
            and item.get("producer") == dispatch.get("instance_id")
            and item.get("dispatch_id") == dispatch.get("dispatch_id")
        ]
        if not report_artifacts:
            return False
        verify_record(report_artifacts[-1])
        required_artifact_check(state, gate_id)
    except (StateError, KeyError):
        return False
    if gate_id in LEDGER_REQUIRED_GATES:
        try:
            verify_issue_ledger(state)
        except StateError:
            return False
        if record.get("ledger_sha256") != state["open_issues"].get("ledger_sha256"):
            return False
    return True


def ensure_late_entry_confirmed(state: dict[str, Any]) -> None:
    if state.get("late_entry") and not checkpoint_valid(state, "LATE_ENTRY_PROVENANCE"):
        raise StateError("Late-entry provenance must be confirmed by the author for this stage/version")


def artifact_record(
    path: Path,
    *,
    kind: str,
    version: str,
    stage: str,
    stage_visit_id: str,
    frozen: bool,
    producer: str,
    dispatch_id: str,
) -> dict[str, Any]:
    path_type, digest, file_count = hash_path(path)
    return {
        "kind": kind,
        "path": str(path),
        "path_type": path_type,
        "file_count": file_count,
        "version": version,
        "stage": stage,
        "stage_visit_id": stage_visit_id,
        "sha256": digest,
        "frozen": frozen,
        "producer": producer,
        "dispatch_id": dispatch_id,
        "recorded_at": now_utc(),
    }


def add_artifact(state: dict[str, Any], record: dict[str, Any]) -> None:
    for existing in state["artifacts"]:
        if (
            existing.get("path") == record["path"]
            and existing.get("version") == record["version"]
            and existing.get("kind") == record["kind"]
        ):
            raise StateError(f"Artifact already registered for kind/version: {record['path']}")
    source_paths = {
        item["path"]
        for item in state["artifacts"]
        if item.get("kind") == "source_manuscript" and item.get("frozen")
    }
    if record["kind"] in {"manuscript", "latex_project"} and record["version"] != "M00" and record["path"] in source_paths:
        raise StateError("A revised manuscript cannot reuse the frozen source path")
    if record["kind"] in MANUSCRIPT_KINDS:
        same_version = [
            item
            for item in state["artifacts"]
            if item.get("kind") in MANUSCRIPT_KINDS and item.get("version") == record["version"]
        ]
        if same_version:
            raise StateError(f"A manuscript artifact is already registered for {record['version']}")
    state["artifacts"].append(record)


def read_structured_ledger(
    path: Path,
    *,
    expected_version: str,
    expected_manuscript_sha256: str,
) -> tuple[dict[str, int], int, str, list[dict[str, str]]]:
    """Parse and hash one authoritative ledger byte snapshot.

    JSON ledgers must be an object with manuscript bindings and an ``issues``
    array. CSV ledgers carry the same bindings in every row. Closed P0/P1 rows
    require separate independent recheck evidence. Typed evidence requirements
    are returned so callers can enforce allowed artifact kinds and independent
    current-candidate reviewer/gate dispatches.
    """
    payload, ledger_digest = read_bytes_snapshot(path, label="issue ledger")
    suffix = path.suffix.lower()
    try:
        if suffix == ".json":
            root = json.loads(payload.decode("utf-8", errors="strict"))
            if not isinstance(root, dict) or not isinstance(root.get("issues"), list):
                raise StateError("JSON ledger must be an object with manuscript_version, manuscript_sha256, and issues")
            if root.get("manuscript_version") != expected_version:
                raise StateError("JSON ledger manuscript_version does not match the current candidate")
            if root.get("manuscript_sha256") != expected_manuscript_sha256:
                raise StateError("JSON ledger manuscript_sha256 does not match the current candidate")
            rows = root["issues"]
        elif suffix == ".csv":
            text = payload.decode("utf-8-sig", errors="strict")
            rows = list(csv.DictReader(StringIO(text, newline="")))
            if not rows:
                raise StateError("An empty authoritative ledger must use bound JSON, not header-only CSV")
            for index, row in enumerate(rows):
                if row.get("manuscript_version") != expected_version or row.get("manuscript_sha256") != expected_manuscript_sha256:
                    raise StateError(f"CSV issue row {index + 1} is not bound to the current manuscript version/hash")
        else:
            raise StateError("Authoritative issue ledger must be .json or .csv")
    except (UnicodeError, json.JSONDecodeError, csv.Error) as exc:
        raise StateError(f"Cannot parse issue ledger: {exc}") from exc

    def evidence_path(value: Any, *, label: str) -> Path:
        raw_path = value.get("path") if isinstance(value, dict) else value
        if not isinstance(raw_path, str) or not raw_path.strip():
            raise StateError(f"{label} must name an absolute evidence path")
        candidate = canonical_path(raw_path)
        if not candidate.is_file():
            raise StateError(f"{label} does not exist: {candidate}")
        _, digest, _ = hash_path(candidate)
        if isinstance(value, dict) and value.get("sha256") and value.get("sha256") != digest:
            raise StateError(f"{label} hash mismatch: {candidate}")
        return candidate

    counts = {level: 0 for level in ISSUE_LEVELS}
    seen_ids: set[str] = set()
    evidence_requirements: list[dict[str, str]] = []
    for index, row in enumerate(rows):
        if not isinstance(row, dict):
            raise StateError(f"Issue row {index + 1} must be an object")
        issue_id = str(row.get("issue_id", "")).strip()
        if not issue_id or issue_id in seen_ids:
            raise StateError(f"Issue row {index + 1} has a missing or duplicate issue_id")
        seen_ids.add(issue_id)
        severity = str(row.get("severity", "")).strip().upper()
        if not re.fullmatch(r"P[0-3]", severity):
            raise StateError(f"Issue {issue_id} has invalid severity")
        status = str(row.get("status", "")).strip().lower()
        verdict = str(row.get("reviewer_verdict", "")).strip().lower()
        if verdict in OPEN_VERDICTS or status in OPEN_STATUSES:
            is_open = True
        elif status in CLOSED_STATUSES:
            is_open = False
        else:
            raise StateError(f"Issue {issue_id} has invalid status/verdict mapping")
        if is_open:
            counts[severity] += 1
            continue

        required_resolution = ("acceptance_test", "resolution_evidence", "resolved_in_version")
        missing_resolution = [field for field in required_resolution if not row.get(field)]
        if missing_resolution:
            raise StateError(f"Closed issue {issue_id} lacks: {', '.join(missing_resolution)}")
        if str(row.get("resolved_in_version", "")).strip() != expected_version:
            raise StateError(f"Closed issue {issue_id} was not resolved in current version {expected_version}")
        resolution = evidence_path(row.get("resolution_evidence"), label=f"Issue {issue_id} resolution_evidence")
        evidence_requirements.append(
            {"issue_id": issue_id, "evidence_role": "resolution", "path": str(resolution)}
        )
        if severity in {"P0", "P1"}:
            recheck = evidence_path(
                row.get("independent_recheck_evidence"),
                label=f"Issue {issue_id} independent_recheck_evidence",
            )
            if recheck == resolution:
                raise StateError(
                    f"Issue {issue_id} must use separate resolution and independent-recheck evidence"
                )
            evidence_requirements.append(
                {"issue_id": issue_id, "evidence_role": "independent_recheck", "path": str(recheck)}
            )
    return counts, len(rows), ledger_digest, evidence_requirements


def validate_adoption_manifest(
    manifest_path: Path,
    *,
    source: Path,
    entry_stage: str,
    version: str,
    intensity: str,
) -> tuple[dict[str, Any], list[dict[str, Any]], dict[str, dict[str, Any]]]:
    if manifest_path.suffix.lower() != ".json":
        raise StateError("Late-entry provenance manifest must be structured JSON")
    root, manifest_digest = read_json_snapshot(manifest_path, label="provenance manifest")
    if not isinstance(root, dict):
        raise StateError("Provenance manifest root must be an object")
    expected_root = {
        "schema_version": "1.0",
        "pipeline": PIPELINE_NAME,
        "entry_stage": entry_stage,
        "manuscript_version": version,
        "manuscript_path": str(source),
        "manuscript_stage": "L9" if entry_stage in {"L10", "L11"} else None,
    }
    for key, expected in expected_root.items():
        if expected is not None and root.get(key) != expected:
            raise StateError(f"Provenance manifest {key} must equal {expected!r}")
    source_type, source_digest, source_count = hash_path(source)
    if root.get("manuscript_sha256") != source_digest:
        raise StateError("Provenance manuscript hash does not match the adopted source")
    if root.get("manuscript_path_type") != source_type or root.get("manuscript_file_count") != source_count:
        raise StateError("Provenance manuscript path type/file count does not match the adopted source")
    if int(version[1:]) < 4:
        raise StateError("L10/L11 late entry requires an M04-or-later frozen candidate")

    raw_dispatches = root.get("dispatches")
    if not isinstance(raw_dispatches, list):
        raise StateError("Provenance manifest dispatches must be an array")
    normalized_dispatches: dict[str, dict[str, Any]] = {}
    seen_instances: set[str] = set()
    dispatch_fields = {
        "dispatch_id",
        "role",
        "skill",
        "skill_path",
        "skill_sha256",
        "skill_version",
        "instance_id",
        "stage",
        "stage_visit_id",
        "manuscript_version",
        "input_path",
        "input_sha256",
        "output_paths",
        "task_mode",
        "write_scope",
        "acceptance_checks",
        "stop_conditions",
        "created_at",
    }
    for index, raw in enumerate(raw_dispatches):
        if not isinstance(raw, dict) or dispatch_fields - set(raw):
            raise StateError(f"Provenance dispatch {index + 1} is incomplete")
        dispatch_id = str(raw["dispatch_id"]).strip()
        instance_id = str(raw["instance_id"]).strip()
        if not dispatch_id or dispatch_id in normalized_dispatches:
            raise StateError(f"Provenance dispatch has a missing or duplicate ID: {dispatch_id!r}")
        if not instance_id or instance_id in seen_instances:
            raise StateError(f"Provenance dispatch has a missing or duplicate instance: {instance_id!r}")
        if raw.get("role") not in DISPATCH_ROLES or raw.get("stage") not in STAGES:
            raise StateError(f"Provenance dispatch {dispatch_id} has invalid role/stage")
        ensure_stage_skill_role(str(raw.get("stage")), str(raw.get("skill")), str(raw.get("role")))
        if not re.fullmatch(r"L(?:[0-9]|1[0-2])-\d+", str(raw.get("stage_visit_id", ""))):
            raise StateError(f"Provenance dispatch {dispatch_id} has invalid stage_visit_id")
        if not re.fullmatch(r"M\d{2,}", str(raw.get("manuscript_version", ""))):
            raise StateError(f"Provenance dispatch {dispatch_id} has invalid manuscript_version")
        input_path = canonical_path(str(raw["input_path"]))
        if not input_path.exists():
            raise StateError(f"Provenance dispatch input is missing: {input_path}")
        _, input_digest, _ = hash_path(input_path)
        if input_digest != raw.get("input_sha256"):
            raise StateError(f"Provenance dispatch input hash mismatch: {dispatch_id}")
        if raw.get("role") == "author":
            if raw.get("skill") != "author" or raw.get("skill_path") is not None or raw.get("skill_sha256") is not None:
                raise StateError(f"Provenance author dispatch identity is invalid: {dispatch_id}")
            skill_path: str | None = None
            skill_digest: str | None = None
            skill_version: str | None = None
        else:
            skill_file = canonical_path(str(raw.get("skill_path", "")))
            skill_digest, skill_version = read_skill_identity(skill_file, str(raw.get("skill", "")))
            if skill_digest != raw.get("skill_sha256") or skill_version != raw.get("skill_version"):
                raise StateError(f"Provenance Skill identity mismatch: {dispatch_id}")
            skill_path = str(skill_file)
        output_paths = [str(canonical_path(str(item))) for item in raw.get("output_paths", [])]
        if len(output_paths) != len(set(output_paths)):
            raise StateError(f"Provenance dispatch has duplicate output paths: {dispatch_id}")
        write_scope = [str(canonical_path(str(item))) for item in raw.get("write_scope", [])]
        if not isinstance(raw.get("task_mode"), str) or not raw["task_mode"].strip():
            raise StateError(f"Provenance dispatch task_mode is invalid: {dispatch_id}")
        if not write_scope or set(write_scope) != set(output_paths):
            raise StateError(f"Provenance dispatch write_scope must equal output_paths: {dispatch_id}")
        for field in ("acceptance_checks", "stop_conditions"):
            value = raw.get(field)
            if not isinstance(value, list) or not value or not all(isinstance(item, str) and item.strip() for item in value):
                raise StateError(f"Provenance dispatch {field} is invalid: {dispatch_id}")
        normalized_dispatches[dispatch_id] = {
            **raw,
            "dispatch_id": dispatch_id,
            "instance_id": instance_id,
            "skill_path": skill_path,
            "skill_sha256": skill_digest,
            "skill_version": skill_version,
            "input_path": str(input_path),
            "input_sha256": input_digest,
            "output_paths": output_paths,
            "write_scope": write_scope,
        }
        seen_instances.add(instance_id)

    raw_artifacts = root.get("artifacts")
    if not isinstance(raw_artifacts, list):
        raise StateError("Provenance manifest artifacts must be an array")
    normalized_artifacts: list[dict[str, Any]] = []
    for index, raw in enumerate(raw_artifacts):
        if not isinstance(raw, dict):
            raise StateError(f"Provenance artifact {index + 1} must be an object")
        required = {"kind", "path", "version", "stage", "stage_visit_id", "producer", "dispatch_id", "sha256", "frozen"}
        missing = required - set(raw)
        if missing:
            raise StateError(f"Provenance artifact {index + 1} missing: {', '.join(sorted(missing))}")
        artifact_path = canonical_path(str(raw["path"]))
        if not artifact_path.exists():
            raise StateError(f"Provenance artifact is missing: {artifact_path}")
        if raw.get("stage") not in STAGES or not re.fullmatch(r"M\d{2,}", str(raw.get("version", ""))):
            raise StateError(f"Provenance artifact {artifact_path} has invalid stage/version")
        if raw.get("frozen") is not True:
            raise StateError(f"Provenance artifact must be frozen: {artifact_path}")
        dispatch_id = str(raw["dispatch_id"])
        if dispatch_id != "INIT" and dispatch_id not in normalized_dispatches:
            raise StateError(f"Provenance artifact references unknown dispatch: {dispatch_id}")
        if dispatch_id != "INIT" and str(artifact_path) not in normalized_dispatches[dispatch_id]["output_paths"]:
            raise StateError(f"Provenance artifact path was not registered by dispatch {dispatch_id}")
        if dispatch_id != "INIT":
            artifact_dispatch = normalized_dispatches[dispatch_id]
            if (
                raw.get("producer") != artifact_dispatch.get("instance_id")
                or raw.get("stage") != artifact_dispatch.get("stage")
                or raw.get("stage_visit_id") != artifact_dispatch.get("stage_visit_id")
            ):
                raise StateError(f"Provenance artifact identity/stage does not match dispatch {dispatch_id}")
        record = artifact_record(
            artifact_path,
            kind=str(raw["kind"]),
            version=str(raw["version"]),
            stage=str(raw["stage"]),
            stage_visit_id=str(raw["stage_visit_id"]),
            frozen=True,
            producer=str(raw["producer"]),
            dispatch_id=dispatch_id,
        )
        if record["sha256"] != raw.get("sha256"):
            raise StateError(f"Provenance artifact hash mismatch: {artifact_path}")
        normalized_artifacts.append(record)

    required_kinds = LATE_ENTRY_REQUIRED_KINDS[entry_stage]
    present_kinds = {item["kind"] for item in normalized_artifacts}
    missing_kinds = sorted(required_kinds - present_kinds)
    if missing_kinds:
        raise StateError("Provenance is missing required artifact kind(s): " + ", ".join(missing_kinds))

    candidate_artifacts = [
        item
        for item in normalized_artifacts
        if item["kind"] in {"manuscript", "latex_project"}
        and item["path"] == str(source)
        and item["version"] == version
        and item["stage"] == "L9"
    ]
    if not candidate_artifacts:
        raise StateError("Late adoption requires the M04+ source as a frozen L9 manuscript/latex_project artifact")
    if len(candidate_artifacts) != 1:
        raise StateError("Late adoption requires exactly one frozen L9 candidate artifact for the adopted source")
    candidate_dispatch_id = candidate_artifacts[0]["dispatch_id"]
    candidate_dispatch = normalized_dispatches.get(candidate_dispatch_id)
    if (
        not candidate_dispatch
        or candidate_dispatch.get("role") != "producer"
        or candidate_dispatch.get("skill") not in REQUIRED_ARTIFACT_SKILLS[("L9_CANDIDATE_FREEZE", "@current_manuscript")]
    ):
        raise StateError("Adopted L9 candidate has no valid writing/formatting producer dispatch")

    semantic = [
        item
        for item in normalized_artifacts
        if item["kind"] == "semantic_regression" and item["version"] == version and item["stage"] == "L9"
    ]
    if not semantic:
        raise StateError("Late L10/L11 adoption requires a frozen L9 semantic_regression for the current version")
    if any(
        normalized_dispatches[item["dispatch_id"]].get("skill") != "paper-audit"
        or normalized_dispatches[item["dispatch_id"]].get("role") != "reviewer"
        for item in semantic
    ):
        raise StateError("Adopted L9 semantic_regression must come from paper-audit")
    if any(
        normalized_dispatches[item["dispatch_id"]].get("manuscript_version") != version
        or normalized_dispatches[item["dispatch_id"]].get("input_path") != str(source)
        or normalized_dispatches[item["dispatch_id"]].get("input_sha256") != source_digest
        for item in semantic
    ):
        raise StateError("Adopted L9 semantic_regression dispatch is bound to another manuscript candidate")
    for required_kind in ("revision_patch", "apply_report", "response_matrix"):
        if any(
            normalized_dispatches[item["dispatch_id"]].get("skill") != "academic-paper"
            or normalized_dispatches[item["dispatch_id"]].get("role") != "producer"
            for item in normalized_artifacts
            if item["kind"] == required_kind
        ):
            raise StateError(f"Adopted {required_kind} must come from academic-paper")
    if any(
        normalized_dispatches[item["dispatch_id"]].get("skill")
        not in REQUIRED_ARTIFACT_SKILLS[("G3_SCIENCE_FREEZE", "regression_report")]
        for item in normalized_artifacts
        if item["kind"] == "regression_report"
    ):
        raise StateError("Adopted regression_report has an invalid producer Skill")

    def require_routes(report_kind: str, *, current_candidate: bool) -> list[dict[str, Any]]:
        reports = [item for item in normalized_artifacts if item["kind"] == report_kind]
        dispatches = [normalized_dispatches.get(item["dispatch_id"]) for item in reports]
        if any(not dispatch or dispatch.get("role") != "reviewer" for dispatch in dispatches):
            raise StateError(f"Provenance {report_kind} artifacts require reviewer dispatches")
        skills = {str(dispatch["skill"]) for dispatch in dispatches if dispatch}
        if intensity == "quick":
            if "paper-audit" not in skills:
                raise StateError(f"Quick provenance requires a paper-audit {report_kind}")
        elif not EXPECTED_REVIEW_ROUTES <= skills:
            raise StateError(f"Provenance must include {report_kind} artifacts from all three required routes")
        if report_kind == "review_report" and any(item["stage"] != "L3" for item in reports):
            raise StateError("Round-1 provenance review_report artifacts must be from L3")
        if current_candidate and any(item["version"] != version or item["stage"] != "L10" for item in reports):
            raise StateError("L11 adoption re_review_report artifacts must be from L10 and the current version")
        if current_candidate and any(
            dispatch.get("manuscript_version") != version
            or dispatch.get("input_path") != str(source)
            or dispatch.get("input_sha256") != source_digest
            for dispatch in dispatches
            if dispatch
        ):
            raise StateError("L11 adoption re-review dispatch is bound to another manuscript candidate")
        return reports

    require_routes("review_report", current_candidate=False)
    re_review_reports: list[dict[str, Any]] = []
    if entry_stage == "L11":
        re_review_reports = require_routes("re_review_report", current_candidate=True)

    gates = root.get("gates")
    if not isinstance(gates, dict):
        raise StateError("Provenance gates must be an object")

    issue_info = root.get("issue_ledger")
    if not isinstance(issue_info, dict):
        raise StateError("Provenance requires a current authoritative issue_ledger record")
    issue_path = canonical_path(str(issue_info.get("path", "")))
    if not issue_path.is_file() or hash_file(issue_path) != issue_info.get("sha256"):
        raise StateError("Provenance issue ledger is missing or changed")
    if issue_info.get("manuscript_version") != version or issue_info.get("manuscript_sha256") != source_digest:
        raise StateError("Provenance issue ledger is not bound to the adopted candidate")
    counts, _, issue_digest, evidence_requirements = read_structured_ledger(
        issue_path,
        expected_version=version,
        expected_manuscript_sha256=source_digest,
    )
    if issue_digest != issue_info.get("sha256"):
        raise StateError("Provenance issue ledger byte snapshot hash mismatch")
    registered_paths = {item["path"] for item in normalized_artifacts} | {str(source)}
    missing_evidence = sorted(
        {item["path"] for item in evidence_requirements} - registered_paths
    )
    if missing_evidence:
        raise StateError("Provenance ledger closure evidence is not registered: " + ", ".join(missing_evidence))
    validate_ledger_evidence_records(
        artifacts=normalized_artifacts,
        dispatches=normalized_dispatches,
        evidence_requirements=evidence_requirements,
        version=version,
        manuscript_path=str(source),
        manuscript_sha256=source_digest,
    )

    required_gate_fields = {
        "decision",
        "stage",
        "manuscript_version",
        "input_path",
        "input_sha256",
        "report_path",
        "report_sha256",
        "checker",
        "checker_skill",
        "checker_skill_path",
        "checker_skill_sha256",
        "dispatch_id",
        "stage_visit_id",
        "ledger_sha256",
    }
    expected_report_manuscript = {"version": version, "path": str(source), "sha256": source_digest}
    expected_report_ledger = {
        "path": str(issue_path),
        "sha256": issue_digest,
        "manuscript_version": version,
        "manuscript_sha256": source_digest,
    }
    artifact_by_path = {item["path"]: item for item in normalized_artifacts}
    required_gate_checkers: dict[str, str] = {}
    for gate_id in LATE_ENTRY_GATES[entry_stage]:
        gate = gates.get(gate_id)
        if not isinstance(gate, dict):
            raise StateError(f"Provenance is missing required gate {gate_id}")
        if required_gate_fields - set(gate):
            raise StateError(f"Provenance gate {gate_id} is incomplete")
        if (
            gate.get("decision") != "PASS"
            or gate.get("stage") != GATE_STAGE[gate_id]
            or gate.get("manuscript_version") != version
            or gate.get("input_path") != str(source)
            or gate.get("input_sha256") != source_digest
        ):
            raise StateError(f"Provenance gate {gate_id} is not bound to the adopted candidate")
        gate_dispatch = normalized_dispatches.get(str(gate.get("dispatch_id")))
        if not gate_dispatch or gate_dispatch.get("role") != "gate":
            raise StateError(f"Provenance gate {gate_id} has no valid gate dispatch")
        if (
            gate_dispatch.get("stage") != gate.get("stage")
            or gate_dispatch.get("stage_visit_id") != gate.get("stage_visit_id")
            or gate_dispatch.get("manuscript_version") != version
            or gate_dispatch.get("input_path") != str(source)
            or gate_dispatch.get("input_sha256") != source_digest
        ):
            raise StateError(f"Provenance gate {gate_id} dispatch is stale or bound to another candidate")
        if (
            gate.get("checker") != gate_dispatch.get("instance_id")
            or gate.get("checker_skill") != gate_dispatch.get("skill")
            or gate.get("checker_skill_path") != gate_dispatch.get("skill_path")
            or gate.get("checker_skill_sha256") != gate_dispatch.get("skill_sha256")
        ):
            raise StateError(f"Provenance gate {gate_id} checker identity does not match its dispatch")
        expected_skills = EXPECTED_GATE_SKILLS.get(gate_id)
        if expected_skills and gate_dispatch.get("skill") not in expected_skills:
            raise StateError(f"Provenance gate {gate_id} checker Skill is invalid")
        if gate_id == "G4_REREVIEW" and gate_dispatch["dispatch_id"] in {
            item["dispatch_id"] for item in re_review_reports
        }:
            raise StateError("G4 provenance requires a fresh editorial synthesis dispatch, not a re-review route")
        if gate_id == "L9_CANDIDATE_FREEZE" and (
            candidate_artifacts[0].get("stage_visit_id") != gate.get("stage_visit_id")
            or any(item.get("stage_visit_id") != gate.get("stage_visit_id") for item in semantic)
        ):
            raise StateError("L9 provenance artifacts and candidate gate must share one stage visit")
        if gate_id == "G4_REREVIEW" and any(
            item.get("stage_visit_id") != gate.get("stage_visit_id") for item in re_review_reports
        ):
            raise StateError("G4 provenance re-review reports and gate must share one L10 stage visit")
        nonzero = [level for level in ISSUE_GATE_LEVELS.get(gate_id, ()) if counts[level] != 0]
        if nonzero:
            raise StateError(f"Provenance gate {gate_id} conflicts with open issue level(s): {', '.join(nonzero)}")
        if gate.get("ledger_sha256") != issue_info.get("sha256"):
            raise StateError(f"Provenance gate {gate_id} is not bound to the current issue ledger")

        gate_report = canonical_path(str(gate["report_path"]))
        if not gate_report.is_file() or hash_file(gate_report) != gate.get("report_sha256"):
            raise StateError(f"Provenance gate report is missing or changed: {gate_report}")
        report_artifacts = [
            item
            for item in normalized_artifacts
            if item["kind"] == "gate_report"
            and item["path"] == str(gate_report)
            and item["dispatch_id"] == gate_dispatch["dispatch_id"]
        ]
        if not report_artifacts:
            raise StateError(f"Provenance gate report is not a registered frozen artifact: {gate_report}")
        report_root, report_digest = read_json_snapshot(gate_report, label=f"{gate_id} gate report")
        if report_digest != gate.get("report_sha256") or not isinstance(report_root, dict):
            raise StateError(f"Provenance gate report is invalid: {gate_report}")
        if (
            report_root.get("schema_version") != GATE_REPORT_SCHEMA_VERSION
            or report_root.get("pipeline") != PIPELINE_NAME
            or report_root.get("gate_id") != gate_id
            or report_root.get("decision") != "PASS"
            or report_root.get("stage") != gate.get("stage")
            or report_root.get("stage_visit_id") != gate.get("stage_visit_id")
        ):
            raise StateError(f"Provenance gate report fields do not match {gate_id}")
        expected_report_checker = {
            "skill": gate_dispatch.get("skill"),
            "skill_path": gate_dispatch.get("skill_path"),
            "skill_sha256": gate_dispatch.get("skill_sha256"),
            "instance_id": gate_dispatch.get("instance_id"),
            "dispatch_id": gate_dispatch.get("dispatch_id"),
        }
        if report_root.get("manuscript") != expected_report_manuscript:
            raise StateError(f"Provenance gate report manuscript binding is invalid: {gate_id}")
        if report_root.get("checker") != expected_report_checker:
            raise StateError(f"Provenance gate report checker binding is invalid: {gate_id}")
        if report_root.get("issue_ledger") != expected_report_ledger:
            raise StateError(f"Provenance gate report ledger binding is invalid: {gate_id}")
        scope = report_root.get("scope")
        if (
            not isinstance(scope, dict)
            or not isinstance(scope.get("checked"), list)
            or not scope.get("checked")
            or not isinstance(scope.get("boundaries"), list)
            or not isinstance(report_root.get("rationale"), str)
            or not report_root["rationale"].strip()
        ):
            raise StateError(f"Provenance gate report scope/rationale is invalid: {gate_id}")
        report_evidence = report_root.get("evidence")
        if not isinstance(report_evidence, list) or not report_evidence:
            raise StateError(f"Provenance gate report has no structured evidence: {gate_id}")
        report_evidence_paths: set[str] = set()
        for index, item in enumerate(report_evidence):
            if not isinstance(item, dict) or set(item) != {"path", "sha256"}:
                raise StateError(f"Provenance gate report evidence {index + 1} is invalid")
            evidence_path = canonical_path(str(item.get("path", "")))
            if str(evidence_path) not in registered_paths or not evidence_path.exists():
                raise StateError(f"Provenance gate report evidence is not registered: {evidence_path}")
            _, evidence_digest, _ = hash_path(evidence_path)
            if item.get("sha256") != evidence_digest:
                raise StateError(f"Provenance gate report evidence hash mismatch: {evidence_path}")
            artifact = artifact_by_path.get(str(evidence_path))
            if artifact and artifact.get("sha256") != evidence_digest:
                raise StateError(f"Provenance gate evidence/artifact mismatch: {evidence_path}")
            report_evidence_paths.add(str(evidence_path))
        if gate_id == "L9_CANDIDATE_FREEZE":
            required_report_paths = {str(source)} | {item["path"] for item in semantic}
        else:
            required_report_paths = {item["path"] for item in re_review_reports}
        omitted_report_paths = sorted(required_report_paths - report_evidence_paths)
        if omitted_report_paths:
            raise StateError("Provenance gate report omits required evidence: " + ", ".join(omitted_report_paths))
        required_gate_checkers[gate_id] = str(gate.get("checker"))

    provenance = {
        "path": str(manifest_path),
        "sha256": manifest_digest,
        "entry_stage": entry_stage,
        "manuscript_version": version,
        "manuscript_path": str(source),
        "manuscript_sha256": source_digest,
        "candidate_dispatch_id": candidate_dispatch_id,
        "required_gates": list(LATE_ENTRY_GATES[entry_stage]),
        "required_gate_checkers": required_gate_checkers,
        "issue_ledger_path": str(issue_path),
        "issue_ledger_sha256": issue_info.get("sha256"),
        "validated_at": now_utc(),
    }
    return provenance, normalized_artifacts, normalized_dispatches


def verify_provenance(state: dict[str, Any]) -> dict[str, Any] | None:
    provenance = state.get("provenance_manifest")
    if not provenance:
        return None
    manifest = Path(provenance["path"])
    source = Path(provenance["manuscript_path"])
    if not manifest.is_file() or hash_file(manifest) != provenance.get("sha256"):
        raise StateError("Late-entry provenance manifest is missing or changed")
    validated_provenance, normalized, normalized_dispatches = validate_adoption_manifest(
        manifest,
        source=source,
        entry_stage=provenance["entry_stage"],
        version=provenance["manuscript_version"],
        intensity=state["intensity"],
    )
    if validated_provenance.get("candidate_dispatch_id") != provenance.get("candidate_dispatch_id"):
        raise StateError("Late-entry candidate producer dispatch changed or is missing")
    expected = {(item["kind"], item["path"], item["version"], item["sha256"]) for item in normalized}
    registered = {(item["kind"], item["path"], item["version"], item["sha256"]) for item in state["artifacts"]}
    if not expected <= registered:
        raise StateError("Imported provenance artifacts are no longer fully registered in state")
    for dispatch_id, expected_dispatch in normalized_dispatches.items():
        if state.get("dispatches", {}).get(dispatch_id) != expected_dispatch:
            raise StateError(f"Imported provenance dispatch changed or is missing: {dispatch_id}")
    return validated_provenance


def l7_package_coverage_check(selected: dict[str, list[dict[str, Any]]]) -> None:
    """Require one validated, fully registered package for every L7 build manifest."""

    def reference_key(value: Any, *, label: str) -> tuple[str, str]:
        if not isinstance(value, dict):
            raise StateError(f"{label} must be an object with path and sha256")
        raw_path = value.get("path")
        digest = value.get("sha256")
        if not isinstance(raw_path, str) or not raw_path.strip() or not Path(raw_path).is_absolute():
            raise StateError(f"{label}.path must be a non-empty absolute path")
        if not isinstance(digest, str) or re.fullmatch(r"[0-9a-f]{64}", digest) is None:
            raise StateError(f"{label}.sha256 must be lowercase 64-hex")
        return str(canonical_path(raw_path)), digest

    manifests = selected.get("figure_build_manifest", [])
    validations = selected.get("figure_package_validation", [])
    contracts = {(item["path"], item["sha256"]) for item in selected.get("figure_contract", [])}
    exports = {(item["path"], item["sha256"]) for item in selected.get("figure_export", [])}

    manifest_keys = {(item["path"], item["sha256"]) for item in manifests}
    validated_keys: set[tuple[str, str]] = set()
    for record in validations:
        root, _ = read_json_snapshot(Path(record["path"]), label="figure package validation report")
        if not isinstance(root, dict):
            raise StateError("figure_package_validation root must be a JSON object")
        validated_keys.add(reference_key(root.get("manifest"), label="figure_package_validation.manifest"))

    missing_validations = sorted(manifest_keys - validated_keys)
    if missing_validations:
        raise StateError(
            "L7 requires a PASS figure_package_validation for every current-visit build manifest: "
            + ", ".join(path for path, _ in missing_validations)
        )
    unknown_validations = sorted(validated_keys - manifest_keys)
    if unknown_validations:
        raise StateError(
            "L7 package validation references an unregistered current-visit build manifest: "
            + ", ".join(path for path, _ in unknown_validations)
        )

    used_contracts: set[tuple[str, str]] = set()
    used_exports: set[tuple[str, str]] = set()
    figure_ids: set[str] = set()
    for record in manifests:
        root, _ = read_json_snapshot(Path(record["path"]), label="figure build manifest")
        if not isinstance(root, dict):
            raise StateError("figure_build_manifest root must be a JSON object")
        figure_id = root.get("figure_id")
        if not isinstance(figure_id, str) or not figure_id.strip():
            raise StateError("figure_build_manifest.figure_id is required")
        if figure_id in figure_ids:
            raise StateError(f"Duplicate current-visit figure_id: {figure_id}")
        figure_ids.add(figure_id)

        contract_key = reference_key(root.get("contract"), label=f"figure {figure_id} contract")
        if contract_key not in contracts:
            raise StateError(f"Figure {figure_id} contract is not a registered frozen current-visit figure_contract")
        used_contracts.add(contract_key)

        outputs = root.get("outputs")
        if not isinstance(outputs, list) or not outputs:
            raise StateError(f"Figure {figure_id} outputs must be a non-empty array")
        for index, output in enumerate(outputs):
            output_key = reference_key(output, label=f"figure {figure_id} outputs[{index}]")
            if output_key not in exports:
                raise StateError(
                    f"Figure {figure_id} output is not a registered frozen current-visit figure_export: {output_key[0]}"
                )
            used_exports.add(output_key)

    unused_contracts = sorted(contracts - used_contracts)
    if unused_contracts:
        raise StateError(
            "L7 has registered figure_contract artifacts that are not bound by a build manifest: "
            + ", ".join(path for path, _ in unused_contracts)
        )
    unused_exports = sorted(exports - used_exports)
    if unused_exports:
        raise StateError(
            "L7 has registered figure_export artifacts that are not bound by a build manifest: "
            + ", ".join(path for path, _ in unused_exports)
        )


def required_artifact_check(state: dict[str, Any], gate_id: str) -> None:
    version = state["manuscript_version"]
    missing: list[str] = []
    selected: dict[str, list[dict[str, Any]]] = {}
    for kind in CURRENT_VISIT_REQUIRED_ARTIFACTS.get(gate_id, ()):
        if kind == "@current_manuscript":
            manuscript = current_manuscript(state)
            candidates = [manuscript] if (
                manuscript.get("stage") == state["current_stage"]
                and manuscript.get("stage_visit_id") == state["stage_visit_id"]
            ) else []
        else:
            candidates = [
                item
                for item in find_artifacts(state, kind=kind, version=version)
                if item.get("frozen") is True
                and item.get("stage") == state["current_stage"]
                and item.get("stage_visit_id") == state["stage_visit_id"]
            ]
        if not candidates:
            missing.append(kind)
            continue
        allowed_skills = REQUIRED_ARTIFACT_SKILLS.get((gate_id, kind))
        if allowed_skills:
            for candidate in candidates:
                producer_dispatch = state["dispatches"].get(str(candidate.get("dispatch_id")))
                if not producer_dispatch or producer_dispatch.get("skill") not in allowed_skills:
                    raise StateError(
                        f"Gate {gate_id} artifact {kind} must come from: {', '.join(sorted(allowed_skills))}"
                    )
        selected[kind] = candidates
        for candidate in candidates:
            verify_record(candidate)
    if missing:
        raise StateError(f"Gate {gate_id} missing required artifact kind(s): {', '.join(missing)}")

    if gate_id == "L7_FIGURE_QA":
        l7_package_coverage_check(selected)

    if gate_id in {"L3_REVIEWS_COMPLETE", "G4_REREVIEW"}:
        kind = "review_report" if gate_id == "L3_REVIEWS_COMPLETE" else "re_review_report"
        reports = selected.get(kind, [])
        dispatches = [state["dispatches"].get(str(item.get("dispatch_id"))) for item in reports]
        if any(not dispatch or dispatch.get("role") != "reviewer" for dispatch in dispatches):
            raise StateError(f"Gate {gate_id} requires reports from registered reviewer dispatches")
        producers = {item.get("producer") for item in reports}
        dispatch_ids = {item.get("dispatch_id") for item in reports}
        skills = {str(dispatch.get("skill")) for dispatch in dispatches if dispatch}
        if state["intensity"] == "quick":
            if len(reports) < 1 or len(producers) < 1 or len(dispatch_ids) < 1 or "paper-audit" not in skills:
                raise StateError(f"Gate {gate_id} quick profile requires a fresh paper-audit reviewer report")
        elif (
            len(reports) < 3
            or len(producers) < 3
            or len(dispatch_ids) < 3
            or not EXPECTED_REVIEW_ROUTES <= skills
        ):
            raise StateError(
                f"Gate {gate_id} requires independent current-visit reports from "
                "academic-paper-reviewer, nature-reviewer, and paper-audit"
            )


def cmd_init(args: argparse.Namespace) -> None:
    state_path = canonical_path(args.state)
    source = canonical_path(args.source)
    if not source.exists():
        raise StateError(f"Source manuscript does not exist: {source}")
    if (source.is_dir() and is_within(state_path, source)) or (source.is_file() and state_path == source):
        raise StateError("State, lock, and temporary files must be outside the frozen source path")
    entry_stage = args.entry_stage
    version = args.manuscript_version
    if not re.fullmatch(r"M\d{2,}", version):
        raise StateError("manuscript version must look like M00, M01, ...")
    if entry_stage == "L0" and version != "M00":
        raise StateError("Normal initialization at L0 must use M00")
    provenance: dict[str, Any] | None = None
    imported_artifacts: list[dict[str, Any]] = []
    imported_dispatches: dict[str, dict[str, Any]] = {}
    if entry_stage != "L0":
        if entry_stage not in LATE_ENTRY_STAGES:
            raise StateError("Guarded late-stage initialization is limited to L10 or L11; use normal state progression elsewhere")
        if not args.provenance_manifest:
            raise StateError("Late-stage initialization requires --provenance-manifest")
        manifest = canonical_path(args.provenance_manifest)
        if not manifest.is_file():
            raise StateError(f"Provenance manifest is not a file: {manifest}")
        if source.is_dir() and is_within(manifest, source):
            raise StateError("Provenance manifest must be outside the frozen source directory")
        provenance, imported_artifacts, imported_dispatches = validate_adoption_manifest(
            manifest,
            source=source,
            entry_stage=entry_stage,
            version=version,
            intensity=args.intensity,
        )

    with state_lock(state_path):
        if state_path.exists():
            raise StateError(f"Refusing to overwrite existing state: {state_path}")
        timestamp = now_utc()
        if provenance:
            adopted_counts, adopted_row_count, adopted_digest, _ = read_structured_ledger(
                Path(provenance["issue_ledger_path"]),
                expected_version=version,
                expected_manuscript_sha256=provenance["manuscript_sha256"],
            )
            if adopted_digest != provenance["issue_ledger_sha256"]:
                raise StateError("Adopted issue-ledger digest changed during initialization")
            initial_issues: dict[str, Any] = {
                "assessed": True,
                **adopted_counts,
                "ledger": provenance["issue_ledger_path"],
                "ledger_sha256": provenance["issue_ledger_sha256"],
                "manuscript_version": version,
                "manuscript_sha256": provenance["manuscript_sha256"],
                "row_count": adopted_row_count,
                "updated_at": timestamp,
            }
        else:
            initial_issues = {
                "assessed": False,
                "P0": None,
                "P1": None,
                "P2": None,
                "P3": None,
                "ledger": None,
                "ledger_sha256": None,
                "manuscript_version": None,
                "manuscript_sha256": None,
                "row_count": None,
                "updated_at": timestamp,
            }
        state: dict[str, Any] = {
            "schema_version": SCHEMA_VERSION,
            "pipeline": PIPELINE_NAME,
            "state_revision": 0,
            "stage_epoch": 0,
            "stage_visit_id": f"{entry_stage}-0",
            "project_id": args.project_id,
            "mode": args.mode,
            "intensity": args.intensity,
            "publication_track": args.publication_track,
            "run_status": "waiting_author" if entry_stage != "L0" else "active",
            "target_journal": args.target_journal or "TARGET_JOURNAL_PENDING",
            "created_at": timestamp,
            "updated_at": timestamp,
            "current_stage": entry_stage,
            "manuscript_version": version,
            "revision_round": 0,
            "late_entry": entry_stage != "L0",
            "provenance_manifest": provenance,
            "gates": {},
            "checkpoints": {},
            "open_issues": initial_issues,
            "blockers": [],
            "dispatches": imported_dispatches,
            "artifacts": [],
            "history": [],
        }
        source_kind = "source_manuscript" if entry_stage == "L0" else ("latex_project" if source.is_dir() else "manuscript")
        add_artifact(
            state,
            artifact_record(
                source,
                kind=source_kind,
                version=version,
                stage=entry_stage,
                stage_visit_id=f"{entry_stage}-0",
                frozen=True,
                producer="author/imported",
                dispatch_id="INIT",
            ),
        )
        for imported in imported_artifacts:
            if imported["kind"] in MANUSCRIPT_KINDS:
                continue
            add_artifact(state, imported)
        if provenance:
            state["checkpoints"]["LATE_ENTRY_PROVENANCE"] = {
                "decision": "PENDING",
                "record_path": provenance["path"],
                "record_sha256": provenance["sha256"],
                "actor": "unconfirmed",
                "stage": entry_stage,
                "stage_visit_id": f"{entry_stage}-0",
                "manuscript_version": version,
                "input_path": str(source),
                "input_sha256": provenance["manuscript_sha256"],
                "recorded_at": timestamp,
            }
        append_event(state, "initialized" if entry_stage == "L0" else "late_entry_initialized", actor="orchestrator")
        write_state(state_path, state, increment_revision=False)
    print(f"Initialized {state_path} at {entry_stage}/{version}")


def cmd_validate(args: argparse.Namespace) -> None:
    path = canonical_path(args.state)
    state = read_state(path)
    print(f"VALID: {path} (revision={state['state_revision']}, {state['current_stage']}, {state['manuscript_version']})")


def cmd_status(args: argparse.Namespace) -> None:
    state = read_state(canonical_path(args.state))
    if args.json:
        print(json.dumps(state, ensure_ascii=False, indent=2))
        return
    issues = state["open_issues"]
    issue_text = "UNASSESSED" if not issues["assessed"] else " ".join(f"{level}={issues[level]}" for level in ISSUE_LEVELS)
    print(f"Project: {state['project_id']}")
    print(f"Mode/intensity/status: {state['mode']} / {state['intensity']} / {state['run_status']}")
    print(f"Publication track: {state.get('publication_track', 'sci-english')}" )
    print(f"Stage: {state['current_stage']} ({state['stage_visit_id']}) - {STAGES[state['current_stage']]}")
    print(f"Manuscript version: {state['manuscript_version']}")
    print(f"Issues: {issue_text}")
    print(f"Open blockers: {len(unresolved_blockers(state))}")
    print(f"Registered dispatches/artifacts: {len(state['dispatches'])} / {len(state['artifacts'])}")
    print(f"Target journal: {state['target_journal']}")


_SELECTED_DEPENDENCY_CACHE: dict[str, tuple[Path, str, str | None]] | None = None


def selected_dependency_identity(expected_name: str) -> tuple[Path, str, str | None]:
    """Return the deterministic installed dependency selected by the checker.

    Dispatches may not nominate an arbitrary SKILL.md that merely copies a
    trusted frontmatter name. The same resolution policy used by the dependency
    preflight is applied here and the exact selected target/hash is enforced.
    """

    global _SELECTED_DEPENDENCY_CACHE
    allowed = {
        name
        for profile in DEPENDENCY_PROFILES.values()
        for name in profile
        if not name.startswith("@")
    }
    if expected_name not in allowed:
        raise StateError(f"Skill is not an approved pipeline dependency: {expected_name}")
    if _SELECTED_DEPENDENCY_CACHE is None:
        roots = []
        for root in dependency_roots():
            resolved = root.resolve()
            if resolved not in roots:
                roots.append(resolved)
        index, _, _ = scan_dependency_roots(roots)
        selected: dict[str, tuple[Path, str, str | None]] = {}
        for name, candidates in index.items():
            candidate = sorted(candidates, key=lambda item: item.score)[0]
            selected[name] = (candidate.path.resolve(), candidate.sha256, candidate.version)
        _SELECTED_DEPENDENCY_CACHE = selected
    selected_identity = _SELECTED_DEPENDENCY_CACHE.get(expected_name)
    if selected_identity is None:
        raise StateError(
            f"Approved dependency is missing or invalid: {expected_name}; run check_skill_dependencies.py"
        )
    return selected_identity


def read_skill_identity(path: Path, expected_name: str) -> tuple[str, str | None]:
    if not path.is_file() or path.name != "SKILL.md":
        raise StateError(f"Skill path is not a SKILL.md file: {path}")
    try:
        text = path.read_text(encoding="utf-8", errors="strict")
    except (OSError, UnicodeError) as exc:
        raise StateError(f"Cannot read Skill as strict UTF-8: {exc}") from exc
    frontmatter = re.match(r"\A---\s*\r?\n(.*?)\r?\n---", text, flags=re.DOTALL)
    if not frontmatter:
        raise StateError(f"Skill has invalid frontmatter: {path}")
    name_match = re.search(r"(?m)^name\s*:\s*(.+?)\s*$", frontmatter.group(1))
    if not name_match:
        raise StateError(f"Skill name is missing: {path}")
    actual_name = name_match.group(1).strip().strip("\"'")
    if actual_name != expected_name:
        raise StateError(f"Skill name mismatch: expected {expected_name}, found {actual_name}")
    version_match = re.search(r"(?m)^version\s*:\s*[\"']?([^\"'\r\n]+)", frontmatter.group(1))
    if not version_match:
        version_match = re.search(
            r"(?ms)^metadata\s*:\s*\r?\n(?:^[ \t]+.*\r?\n)*?^[ \t]+version\s*:\s*[\"']?([^\"'\r\n]+)",
            frontmatter.group(1),
        )
    digest = hash_file(path)
    version = version_match.group(1).strip() if version_match else None
    selected_path, selected_digest, selected_version = selected_dependency_identity(expected_name)
    if path.resolve() != selected_path:
        raise StateError(
            f"Skill path is not the deterministic installed selection for {expected_name}: {path}"
        )
    if digest != selected_digest or version != selected_version:
        raise StateError(f"Selected dependency changed after resolution: {expected_name} -> {path}")
    return digest, version


def verify_dispatches(
    state: dict[str, Any],
    *,
    verified_provenance: dict[str, Any] | None = None,
) -> None:
    seen_instances: set[str] = set()
    for dispatch_id, dispatch in state.get("dispatches", {}).items():
        instance = str(dispatch.get("instance_id", ""))
        if not instance or instance in seen_instances:
            raise StateError(f"Dispatch instance ID is missing or duplicated: {instance!r}")
        seen_instances.add(instance)
        input_path = Path(str(dispatch.get("input_path", "")))
        if not input_path.exists():
            raise StateError(f"Dispatch input is missing: {dispatch_id} -> {input_path}")
        _, input_digest, _ = hash_path(input_path)
        if input_digest != dispatch.get("input_sha256"):
            raise StateError(f"Dispatch input changed: {dispatch_id} -> {input_path}")
        ensure_stage_skill_role(str(dispatch.get("stage")), str(dispatch.get("skill")), str(dispatch.get("role")))
        if dispatch.get("role") != "author":
            skill_path = Path(str(dispatch.get("skill_path", "")))
            digest, version = read_skill_identity(skill_path, str(dispatch.get("skill", "")))
            if digest != dispatch.get("skill_sha256") or version != dispatch.get("skill_version"):
                raise StateError(f"Dispatch Skill identity changed: {dispatch_id} -> {skill_path}")
        for output in dispatch.get("output_paths", []):
            output_path = canonical_path(output)
            is_adopted_candidate_output = bool(
                verified_provenance
                and dispatch_id == verified_provenance.get("candidate_dispatch_id")
                and dispatch.get("role") == "producer"
                and dispatch.get("stage") == "L9"
                and dispatch.get("skill")
                in REQUIRED_ARTIFACT_SKILLS[("L9_CANDIDATE_FREEZE", "@current_manuscript")]
                and str(output_path) == verified_provenance.get("manuscript_path")
            )
            if is_adopted_candidate_output:
                continue
            ensure_outside_frozen_source(state, output_path, label=f"Dispatch {dispatch_id} output")


def ensure_stage_skill_role(stage: str, skill: str, role: str) -> None:
    if role == "author":
        if skill != "author":
            raise StateError("Author dispatch must use Skill identity 'author'")
        return
    allowed_roles = STAGE_SKILL_ROLES.get(stage, {}).get(skill, set())
    if role not in allowed_roles:
        raise StateError(f"Dispatch {skill}/{role} is not authorized at {stage}")


def cmd_dispatch(args: argparse.Namespace) -> None:
    state_path = canonical_path(args.state)
    with state_lock(state_path):
        state = read_state(state_path)
        ensure_mode_allows_mutation(state, "dispatch")
        ensure_late_entry_confirmed(state)
        if state["run_status"] == "complete" or state["current_stage"] == "L12":
            raise StateError("Completed L12 state cannot create dispatches")
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:-]{2,127}", args.id):
            raise StateError("Dispatch ID must be 3-128 safe identifier characters")
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:-]{2,127}", args.instance_id):
            raise StateError("Dispatch instance ID must be 3-128 safe identifier characters")
        if args.id in state["dispatches"]:
            raise StateError(f"Dispatch ID already exists: {args.id}")
        if any(item.get("instance_id") == args.instance_id for item in state["dispatches"].values()):
            raise StateError(f"Dispatch instance ID already exists: {args.instance_id}")
        ensure_stage_skill_role(state["current_stage"], args.skill, args.role)
        if not isinstance(args.task_mode, str) or not args.task_mode.strip():
            raise StateError("Dispatch requires a non-empty --task-mode")
        if not args.acceptance_check or not all(item.strip() for item in args.acceptance_check):
            raise StateError("Dispatch requires at least one non-empty --acceptance-check")
        if not args.stop_condition or not all(item.strip() for item in args.stop_condition):
            raise StateError("Dispatch requires at least one non-empty --stop-condition")
        if unresolved_blockers(state) and args.role != "author":
            if args.role not in {"reviewer", "gate"} or args.task_mode not in BLOCKER_SAFE_TASK_MODES:
                raise StateError(
                    "Open blocker(s) permit only author actions or explicitly read-only/plan-only audit dispatches"
                )
        if state["mode"] == "audit-only" and args.role in {"producer", "renderer"}:
            raise StateError("audit-only mode cannot create producer/renderer dispatches")
        if state["current_stage"] == "L11" and args.role == "producer":
            raise StateError("L11 is read-only; return to a producer stage")
        if args.role == "renderer" and state["current_stage"] != "L11":
            raise StateError("renderer dispatches are reserved for immutable L11 submission rendering")
        manuscript = current_manuscript(state)
        verify_frozen_artifacts(state)
        output_paths: list[str] = []
        existing_outputs = {
            value
            for item in state["dispatches"].values()
            for value in item.get("output_paths", [])
        }
        for value in args.output:
            output = canonical_path(value)
            ensure_outside_frozen_source(state, output, label="Dispatch output")
            if output == state_path or (
                output.parent == state_path.parent
                and (output.name == state_path.name + ".lock" or output.name.startswith(state_path.name + "."))
            ):
                raise StateError("Dispatch output cannot target the state, lock, or transaction-temp namespace")
            if output.exists():
                raise StateError(f"Dispatch refuses to overwrite existing output: {output}")
            if str(output) in existing_outputs:
                raise StateError(f"Dispatch output was already reserved by another dispatch: {output}")
            if str(output) in output_paths:
                raise StateError(f"Duplicate dispatch output: {output}")
            output_paths.append(str(output))
        write_scope = [str(canonical_path(value)) for value in args.write_scope]
        if set(write_scope) != set(output_paths) or len(write_scope) != len(set(write_scope)):
            raise StateError("Dispatch --write-scope values must exactly equal the pre-registered --output paths")
        if args.role == "author":
            if args.skill != "author" or args.skill_path:
                raise StateError("Author dispatch must use --skill author and no --skill-path")
            skill_path = None
            skill_sha256 = None
            skill_version = None
        else:
            if not args.skill_path:
                raise StateError("Non-author dispatch requires --skill-path")
            resolved_skill = canonical_path(args.skill_path)
            skill_sha256, skill_version = read_skill_identity(resolved_skill, args.skill)
            skill_path = str(resolved_skill)
        state["dispatches"][args.id] = {
            "dispatch_id": args.id,
            "role": args.role,
            "skill": args.skill,
            "skill_path": skill_path,
            "skill_sha256": skill_sha256,
            "skill_version": skill_version,
            "instance_id": args.instance_id,
            "stage": state["current_stage"],
            "stage_visit_id": state["stage_visit_id"],
            "manuscript_version": state["manuscript_version"],
            "input_path": manuscript["path"],
            "input_sha256": manuscript["sha256"],
            "output_paths": output_paths,
            "task_mode": args.task_mode,
            "write_scope": write_scope,
            "acceptance_checks": list(args.acceptance_check),
            "stop_conditions": list(args.stop_condition),
            "created_at": now_utc(),
        }
        append_event(state, "dispatch_registered", dispatch_id=args.id, skill=args.skill, instance_id=args.instance_id)
        write_state(state_path, state)
    print(f"Registered dispatch {args.id}: {args.skill} / {args.instance_id}")


def validate_dispatch_current(state: dict[str, Any], dispatch_id: str) -> dict[str, Any]:
    dispatch = state["dispatches"].get(dispatch_id)
    if not dispatch:
        raise StateError(f"Unknown dispatch ID: {dispatch_id}")
    manuscript = current_manuscript(state)
    if (
        dispatch.get("stage") != state["current_stage"]
        or dispatch.get("stage_visit_id") != state["stage_visit_id"]
        or dispatch.get("manuscript_version") != state["manuscript_version"]
        or dispatch.get("input_path") != manuscript["path"]
        or dispatch.get("input_sha256") != manuscript["sha256"]
    ):
        raise StateError(f"Dispatch {dispatch_id} is stale for the current stage visit/manuscript")
    if dispatch.get("skill_path"):
        skill_path = Path(dispatch["skill_path"])
        digest, _ = read_skill_identity(skill_path, dispatch["skill"])
        if digest != dispatch.get("skill_sha256"):
            raise StateError(f"Dispatch Skill content changed: {skill_path}")
    return dispatch


def validate_gate_independence(state: dict[str, Any], gate_id: str, dispatch: dict[str, Any]) -> None:
    if gate_id == "G2_AUTHOR_SCOPE":
        if dispatch.get("role") != "author" or dispatch.get("skill") != "author" or dispatch.get("instance_id") != "author":
            raise StateError("G2_AUTHOR_SCOPE requires the registered author dispatch/instance")
        return
    if dispatch.get("role") != "gate":
        raise StateError(f"Gate {gate_id} requires a dispatch with role=gate")
    expected_skills = EXPECTED_GATE_SKILLS.get(gate_id)
    if expected_skills and dispatch.get("skill") not in expected_skills:
        raise StateError(f"Gate {gate_id} requires checker Skill: {', '.join(sorted(expected_skills))}")
    if gate_id not in INDEPENDENT_CHECKER_GATES:
        return
    checker = str(dispatch.get("instance_id", ""))
    manuscript = current_manuscript(state)
    if not checker or checker.lower() == "orchestrator" or checker == manuscript.get("producer"):
        raise StateError(f"Gate {gate_id} requires a fresh checker independent of the manuscript producer")
    if gate_id == "L7_FIGURE_QA":
        figure_producers = {
            item.get("producer")
            for item in find_artifacts(state, kind="figure_export", version=state["manuscript_version"])
            if item.get("stage_visit_id") == state["stage_visit_id"]
        }
        if checker in figure_producers:
            raise StateError("Figure producer cannot approve L7_FIGURE_QA")
    if gate_id == "G4_REREVIEW":
        route_dispatches = {
            item.get("dispatch_id")
            for item in find_artifacts(state, kind="re_review_report", version=state["manuscript_version"])
            if item.get("stage_visit_id") == state["stage_visit_id"]
        }
        if dispatch.get("dispatch_id") in route_dispatches:
            raise StateError("G4 requires a fresh editorial synthesis dispatch, not one of the re-review routes")
    if gate_id == "G5_CONTENT":
        l10_instances = {
            item.get("instance_id")
            for item in state["dispatches"].values()
            if item.get("stage") == "L10" and item.get("manuscript_version") == state["manuscript_version"]
        }
        if checker in l10_instances:
            raise StateError("G5_CONTENT requires a fresh L11 paper-audit instance")
    if gate_id == "G5_PAGE":
        delivery_producers = {
            item.get("producer")
            for item in find_artifacts(state, kind="submission_pdf", version=state["manuscript_version"])
            if item.get("stage_visit_id") == state["stage_visit_id"]
        }
        if checker in delivery_producers:
            raise StateError("G5_PAGE checker must be independent of the submission-PDF producer")


def validate_gate_report(
    state: dict[str, Any],
    *,
    gate_id: str,
    decision: str,
    report: Path,
    dispatch: dict[str, Any],
) -> tuple[dict[str, Any], str]:
    if not report.is_file():
        raise StateError(f"Gate report is not a file: {report}")
    ensure_outside_frozen_source(state, report, label="Gate report")
    if str(report) not in dispatch.get("output_paths", []):
        raise StateError(f"Gate report path was not pre-registered in dispatch {dispatch['dispatch_id']}")
    root, report_digest = read_json_snapshot(report, label=f"{gate_id} gate report")
    if not isinstance(root, dict):
        raise StateError("Gate report root must be an object")
    required = {
        "schema_version",
        "pipeline",
        "gate_id",
        "decision",
        "stage",
        "stage_visit_id",
        "manuscript",
        "issue_ledger",
        "checker",
        "evidence",
        "scope",
        "rationale",
    }
    missing = required - set(root)
    if missing:
        raise StateError("Gate report missing: " + ", ".join(sorted(missing)))
    expected_scalars = {
        "schema_version": GATE_REPORT_SCHEMA_VERSION,
        "pipeline": PIPELINE_NAME,
        "gate_id": gate_id,
        "decision": decision,
        "stage": state["current_stage"],
        "stage_visit_id": state["stage_visit_id"],
    }
    for key, expected in expected_scalars.items():
        if root.get(key) != expected:
            raise StateError(f"Gate report {key} must equal {expected!r}")
    if not isinstance(root.get("rationale"), str) or not root["rationale"].strip():
        raise StateError("Gate report rationale must be non-empty")

    manuscript = current_manuscript(state)
    expected_manuscript = {
        "version": state["manuscript_version"],
        "path": manuscript["path"],
        "sha256": manuscript["sha256"],
    }
    if root.get("manuscript") != expected_manuscript:
        raise StateError("Gate report manuscript binding does not match the current frozen candidate")
    expected_checker = {
        "skill": dispatch.get("skill"),
        "skill_path": dispatch.get("skill_path"),
        "skill_sha256": dispatch.get("skill_sha256"),
        "instance_id": dispatch.get("instance_id"),
        "dispatch_id": dispatch.get("dispatch_id"),
    }
    if root.get("checker") != expected_checker:
        raise StateError("Gate report checker identity does not match the registered dispatch")

    if gate_id in LEDGER_REQUIRED_GATES:
        verify_issue_ledger(state)
        expected_ledger: dict[str, Any] | None = {
            "path": state["open_issues"]["ledger"],
            "sha256": state["open_issues"]["ledger_sha256"],
            "manuscript_version": state["manuscript_version"],
            "manuscript_sha256": manuscript["sha256"],
        }
    elif state["open_issues"].get("assessed"):
        verify_issue_ledger(state)
        expected_ledger = {
            "path": state["open_issues"]["ledger"],
            "sha256": state["open_issues"]["ledger_sha256"],
            "manuscript_version": state["manuscript_version"],
            "manuscript_sha256": manuscript["sha256"],
        }
    else:
        expected_ledger = None
    if root.get("issue_ledger") != expected_ledger:
        raise StateError("Gate report issue-ledger binding is missing, stale, or inconsistent")

    scope = root.get("scope")
    if (
        not isinstance(scope, dict)
        or not isinstance(scope.get("checked"), list)
        or not scope.get("checked")
        or not all(isinstance(item, str) and item.strip() for item in scope["checked"])
        or not isinstance(scope.get("boundaries"), list)
        or not all(isinstance(item, str) and item.strip() for item in scope["boundaries"])
    ):
        raise StateError("Gate report scope requires non-empty checked[] and a boundaries[] list")

    evidence = root.get("evidence")
    if not isinstance(evidence, list) or not evidence:
        raise StateError("Gate report evidence must be a non-empty array")
    evidence_paths: set[str] = set()
    for index, item in enumerate(evidence):
        if not isinstance(item, dict) or set(item) != {"path", "sha256"}:
            raise StateError(f"Gate report evidence {index + 1} must contain only path and sha256")
        evidence_path = canonical_path(str(item.get("path", "")))
        if str(evidence_path) != item.get("path") or not evidence_path.exists():
            raise StateError(f"Gate report evidence path is not an existing canonical absolute path: {item.get('path')}")
        _, evidence_digest, _ = hash_path(evidence_path)
        if evidence_digest != item.get("sha256"):
            raise StateError(f"Gate report evidence hash mismatch: {evidence_path}")
        records = [
            record
            for record in state["artifacts"]
            if record.get("path") == str(evidence_path)
            and record.get("sha256") == evidence_digest
            and record.get("version") == state["manuscript_version"]
            and record.get("frozen") is True
        ]
        if not records:
            raise StateError(f"Gate report evidence is not a frozen current-version artifact: {evidence_path}")
        verify_record(records[-1])
        evidence_paths.add(str(evidence_path))

    required_paths: set[str] = set()
    for kind in CURRENT_VISIT_REQUIRED_ARTIFACTS.get(gate_id, ()):
        if kind == "@current_manuscript":
            required_paths.add(manuscript["path"])
        else:
            candidates = [
                item
                for item in find_artifacts(state, kind=kind, version=state["manuscript_version"])
                if item.get("stage_visit_id") == state["stage_visit_id"] and item.get("frozen") is True
            ]
            if kind == "master_issue_ledger" and state["open_issues"].get("assessed"):
                required_paths.add(str(state["open_issues"]["ledger"]))
            elif kind in ALL_GATE_EVIDENCE_KINDS:
                required_paths.update(item["path"] for item in candidates)
            elif candidates:
                required_paths.add(candidates[-1]["path"])
    omitted = sorted(required_paths - evidence_paths)
    if omitted:
        raise StateError("Gate report omits required evidence artifact(s): " + ", ".join(omitted))
    return root, report_digest


def cmd_gate(args: argparse.Namespace) -> None:
    state_path = canonical_path(args.state)
    report = canonical_path(args.report)
    with state_lock(state_path):
        state = read_state(state_path)
        ensure_mode_allows_mutation(state, "gate")
        gate_id = args.id
        expected_stage = GATE_STAGE[gate_id]
        if state["current_stage"] != expected_stage:
            raise StateError(f"Gate {gate_id} may only be recorded at {expected_stage}")
        ensure_late_entry_confirmed(state)
        manuscript = current_manuscript(state)
        verify_frozen_artifacts(state)
        dispatch = validate_dispatch_current(state, args.dispatch_id)
        validate_gate_independence(state, gate_id, dispatch)

        if args.decision == "PASS":
            required_artifact_check(state, gate_id)
            if gate_id in ISSUE_GATE_LEVELS:
                counts = issue_counts(state)
                nonzero = [level for level in ISSUE_GATE_LEVELS[gate_id] if counts[level] != 0]
                if nonzero:
                    raise StateError(f"Gate {gate_id} cannot PASS with open: {', '.join(nonzero)}")

        _, report_digest = validate_gate_report(
            state,
            gate_id=gate_id,
            decision=args.decision,
            report=report,
            dispatch=dispatch,
        )
        gate_record: dict[str, Any] = {
            "decision": args.decision,
            "report_path": str(report),
            "report_sha256": report_digest,
            "checker": dispatch["instance_id"],
            "checker_skill": dispatch["skill"],
            "checker_skill_path": dispatch["skill_path"],
            "checker_skill_sha256": dispatch["skill_sha256"],
            "dispatch_id": dispatch["dispatch_id"],
            "input_path": manuscript["path"],
            "input_sha256": manuscript["sha256"],
            "stage": state["current_stage"],
            "stage_visit_id": state["stage_visit_id"],
            "manuscript_version": state["manuscript_version"],
            "recorded_at": now_utc(),
        }
        if state["open_issues"].get("assessed"):
            gate_record["ledger_path"] = state["open_issues"]["ledger"]
            gate_record["ledger_sha256"] = state["open_issues"]["ledger_sha256"]
        state["gates"][gate_id] = gate_record
        add_artifact(
            state,
            artifact_record(
                report,
                kind="gate_report",
                version=state["manuscript_version"],
                stage=state["current_stage"],
                stage_visit_id=state["stage_visit_id"],
                frozen=True,
                producer=dispatch["instance_id"],
                dispatch_id=dispatch["dispatch_id"],
            ),
        )
        append_event(
            state,
            "gate_recorded",
            gate=gate_id,
            decision=args.decision,
            checker=dispatch["instance_id"],
            dispatch_id=dispatch["dispatch_id"],
        )
        write_state(state_path, state)
    print(f"Recorded {gate_id}={args.decision}")


def cmd_checkpoint(args: argparse.Namespace) -> None:
    state_path = canonical_path(args.state)
    record_path = canonical_path(args.record)
    if not record_path.is_file():
        raise StateError(f"Checkpoint record is not a file: {record_path}")
    with state_lock(state_path):
        state = read_state(state_path)
        ensure_mode_allows_mutation(state, "checkpoint")
        if state["current_stage"] not in CHECKPOINT_STAGE[args.id]:
            raise StateError(f"Checkpoint {args.id} is not allowed at {state['current_stage']}")
        ensure_outside_frozen_source(state, record_path, label="Checkpoint record")
        if args.decision == "CONFIRMED" and args.actor != "author":
            raise StateError("Confirmed checkpoints must be signed by actor 'author'")
        if args.id == "LATE_ENTRY_PROVENANCE":
            provenance = state.get("provenance_manifest") or {}
            if str(record_path) != provenance.get("path") or hash_file(record_path) != provenance.get("sha256"):
                raise StateError("Late-entry confirmation must use the original provenance manifest")
        manuscript = current_manuscript(state)
        if args.id == "LATE_ENTRY_PROVENANCE" and args.decision == "CONFIRMED":
            verify_frozen_artifacts(state)
        else:
            verify_record(manuscript)
        state["checkpoints"][args.id] = {
            "decision": args.decision,
            "record_path": str(record_path),
            "record_sha256": hash_file(record_path),
            "actor": args.actor,
            "stage": state["current_stage"],
            "stage_visit_id": state["stage_visit_id"],
            "manuscript_version": state["manuscript_version"],
            "input_path": manuscript["path"],
            "input_sha256": manuscript["sha256"],
            "recorded_at": now_utc(),
        }
        if args.id == "LATE_ENTRY_PROVENANCE" and args.decision == "CONFIRMED":
            state["late_entry"] = False
        if args.decision == "CONFIRMED" and not unresolved_blockers(state):
            state["run_status"] = "active"
        append_event(state, "checkpoint_recorded", checkpoint=args.id, decision=args.decision, actor=args.actor)
        write_state(state_path, state)
    print(f"Recorded {args.id}={args.decision}")


def cmd_issues(args: argparse.Namespace) -> None:
    state_path = canonical_path(args.state)
    ledger = canonical_path(args.ledger)
    if not ledger.is_file():
        raise StateError(f"Issue ledger is not a file: {ledger}")
    with state_lock(state_path):
        state = read_state(state_path)
        ensure_mode_allows_mutation(state, "issues")
        manuscript = current_manuscript(state)
        verify_record(manuscript)
        ledger_artifacts = [
            item
            for item in find_artifacts(state, kind="master_issue_ledger", version=state["manuscript_version"])
            if item.get("path") == str(ledger) and item.get("frozen") is True
        ]
        if not ledger_artifacts:
            raise StateError("Issue ledger must first be registered as a frozen current-version master_issue_ledger artifact")
        verify_record(ledger_artifacts[-1])
        counts, row_count, ledger_digest, evidence_paths = read_structured_ledger(
            ledger,
            expected_version=state["manuscript_version"],
            expected_manuscript_sha256=manuscript["sha256"],
        )
        if ledger_digest != ledger_artifacts[-1]["sha256"]:
            raise StateError("Issue ledger digest differs from its frozen artifact record")
        ensure_ledger_evidence_registered(state, evidence_paths)
        timestamp = now_utc()
        state["open_issues"] = {
            "assessed": True,
            **counts,
            "ledger": str(ledger),
            "ledger_sha256": ledger_digest,
            "manuscript_version": state["manuscript_version"],
            "manuscript_sha256": manuscript["sha256"],
            "row_count": row_count,
            "updated_at": timestamp,
        }
        append_event(state, "issue_counts_computed", **counts, ledger=str(ledger), row_count=row_count)
        write_state(state_path, state)
    print("Computed open issue counts: " + " ".join(f"{level}={counts[level]}" for level in ISSUE_LEVELS))


def cmd_blocker(args: argparse.Namespace) -> None:
    state_path = canonical_path(args.state)
    with state_lock(state_path):
        state = read_state(state_path)
        ensure_mode_allows_mutation(state, "blocker")
        if args.action == "add":
            if not args.kind or not args.description or not args.required_action:
                raise StateError("blocker add requires --kind, --description, and --required-action")
            if any(item.get("blocker_id") == args.id and item.get("status") == "open" for item in state["blockers"]):
                raise StateError(f"Open blocker already exists: {args.id}")
            state["blockers"].append(
                {
                    "blocker_id": args.id,
                    "kind": args.kind,
                    "description": args.description,
                    "required_action": args.required_action,
                    "owner": args.owner,
                    "status": "open",
                    "created_at": now_utc(),
                    "resolved_at": None,
                    "resolution_evidence": None,
                }
            )
            state["run_status"] = args.run_status
            append_event(state, "blocker_added", blocker_id=args.id, kind=args.kind)
        else:
            if not args.evidence:
                raise StateError("blocker resolve requires --evidence")
            evidence = canonical_path(args.evidence)
            if not evidence.is_file():
                raise StateError(f"Blocker resolution evidence is not a file: {evidence}")
            target = next((item for item in reversed(state["blockers"]) if item.get("blocker_id") == args.id and item.get("status") == "open"), None)
            if target is None:
                raise StateError(f"No open blocker found: {args.id}")
            target["status"] = "resolved"
            target["resolved_at"] = now_utc()
            target["resolution_evidence"] = {"path": str(evidence), "sha256": hash_file(evidence)}
            if not unresolved_blockers(state):
                state["run_status"] = "active"
            append_event(state, "blocker_resolved", blocker_id=args.id, evidence=str(evidence))
        write_state(state_path, state)
    print(f"Blocker {args.action}: {args.id}")


def validate_figure_package_validation_artifact(
    state: dict[str, Any], path: Path, dispatch: dict[str, Any]
) -> None:
    if dispatch.get("skill") != "scientific-visualization" or dispatch.get("role") not in {"reviewer", "gate"}:
        raise StateError(
            "figure_package_validation must come from a scientific-visualization reviewer/gate dispatch"
        )
    root, _ = read_json_snapshot(path, label="figure package validation report")
    if not isinstance(root, dict):
        raise StateError("figure_package_validation root must be a JSON object")
    if root.get("schema_version") != "1.0" or root.get("validator") != "figure_package_validate.py":
        raise StateError("figure_package_validation has an unsupported schema or validator identity")
    if root.get("decision") != "PASS" or root.get("l7_eligible") is not True:
        raise StateError("figure_package_validation must report PASS and l7_eligible=true")
    if root.get("errors") != []:
        raise StateError("figure_package_validation PASS must contain an empty errors array")
    manifest = root.get("manifest")
    if not isinstance(manifest, dict):
        raise StateError("figure_package_validation must bind a manifest path and SHA-256")
    manifest_path = str(canonical_path(str(manifest.get("path", ""))))
    manifest_sha256 = str(manifest.get("sha256", ""))
    candidates = [
        item
        for item in find_artifacts(
            state, kind="figure_build_manifest", version=state["manuscript_version"]
        )
        if item.get("stage_visit_id") == state["stage_visit_id"]
        and item.get("path") == manifest_path
        and item.get("sha256") == manifest_sha256
        and item.get("frozen") is True
    ]
    if not candidates:
        raise StateError(
            "figure_package_validation must bind a registered frozen current-visit figure_build_manifest"
        )
    verify_record(candidates[-1])


def cmd_artifact(args: argparse.Namespace) -> None:
    state_path = canonical_path(args.state)
    path = canonical_path(args.path)
    if not path.exists():
        raise StateError(f"Artifact path does not exist: {path}")
    with state_lock(state_path):
        state = read_state(state_path)
        ensure_mode_allows_mutation(state, "artifact", artifact_kind=args.kind)
        dispatch = validate_dispatch_current(state, args.dispatch_id)
        if args.kind == "gate_report":
            raise StateError("Register gate_report only through the gate command")
        if args.kind in MANUSCRIPT_KINDS and dispatch.get("role") != "producer":
            raise StateError("Only a producer dispatch may register a manuscript artifact")
        if dispatch.get("role") == "renderer" and args.kind not in {"submission_pdf", "submission_manifest"}:
            raise StateError("An L11 renderer dispatch may register only submission_pdf/submission_manifest")
        if state["current_stage"] == "L11" and args.kind not in L11_ALLOWED_ARTIFACT_KINDS:
            raise StateError(f"L11 is read-only and cannot register artifact kind: {args.kind}")
        ensure_outside_frozen_source(state, path, label="Artifact")
        if str(path) not in dispatch["output_paths"]:
            raise StateError(f"Artifact path was not pre-registered in dispatch {args.dispatch_id}")
        version = args.version or state["manuscript_version"]
        if not re.fullmatch(r"M\d{2,}", version):
            raise StateError("Artifact version must look like M00, M01, ...")
        if not args.frozen:
            raise StateError("Workflow artifacts must be registered with --frozen")
        if args.stage and args.stage != state["current_stage"]:
            raise StateError("Artifact stage must equal the current stage visit")
        if args.kind not in MANUSCRIPT_KINDS and version != state["manuscript_version"]:
            if (
                dispatch.get("role") != "producer"
                or state["current_stage"] not in {"L2", "L5", "L8", "L9"}
                or int(version[1:]) <= int(state["manuscript_version"][1:])
            ):
                raise StateError("Only a producer-stage dispatch may pre-register artifacts for a newer candidate version")
        if args.kind == "figure_package_validation":
            validate_figure_package_validation_artifact(state, path, dispatch)
        record = artifact_record(
            path,
            kind=args.kind,
            version=version,
            stage=state["current_stage"],
            stage_visit_id=state["stage_visit_id"],
            frozen=bool(args.frozen),
            producer=dispatch["instance_id"],
            dispatch_id=args.dispatch_id,
        )
        add_artifact(state, record)
        append_event(state, "artifact_registered", kind=args.kind, path=str(path), version=version, producer=dispatch["instance_id"], dispatch_id=args.dispatch_id)
        write_state(state_path, state)
    print(f"Registered {args.kind}: {path}")


def cmd_verify_artifacts(args: argparse.Namespace) -> None:
    state = read_state(canonical_path(args.state))
    count = verify_frozen_artifacts(state)
    if state["open_issues"].get("assessed"):
        verify_issue_ledger(state)
    print(f"VERIFIED: {count} frozen artifact(s) and current issue ledger")


def cmd_set_version(args: argparse.Namespace) -> None:
    state_path = canonical_path(args.state)
    artifact_path = canonical_path(args.artifact)
    with state_lock(state_path):
        state = read_state(state_path)
        ensure_mode_allows_mutation(state, "set-version")
        if state["mode"] == "audit-only":
            raise StateError("audit-only mode cannot change manuscript version")
        if state["current_stage"] in {"L11", "L12"}:
            raise StateError("L11/L12 are read-only; return to a producer stage before creating a new version")
        if not re.fullmatch(r"M\d{2,}", args.version):
            raise StateError("Version must look like M00, M01, ...")
        current_number = int(state["manuscript_version"][1:])
        target_number = int(args.version[1:])
        if target_number <= current_number:
            raise StateError("New manuscript version must increase monotonically")
        candidates = [
            item
            for item in state["artifacts"]
            if item.get("kind") in {"manuscript", "latex_project"}
            and item.get("version") == args.version
            and item.get("path") == str(artifact_path)
            and item.get("frozen") is True
            and item.get("stage") == state["current_stage"]
            and item.get("stage_visit_id") == state["stage_visit_id"]
        ]
        if not candidates:
            raise StateError("set-version requires a pre-registered frozen manuscript/latex_project artifact for the target version")
        verify_frozen_artifacts(state)
        previous = state["manuscript_version"]
        state["manuscript_version"] = args.version
        state["open_issues"] = {
            "assessed": False,
            "P0": None,
            "P1": None,
            "P2": None,
            "P3": None,
            "ledger": None,
            "ledger_sha256": None,
            "manuscript_version": None,
            "manuscript_sha256": None,
            "row_count": None,
            "updated_at": now_utc(),
        }
        state["run_status"] = "active"
        append_event(state, "version_changed", previous=previous, current=args.version, artifact=str(artifact_path), reason=args.reason)
        write_state(state_path, state)
    print(f"Version changed: {previous} -> {args.version}")


def require_transition_prerequisites(state: dict[str, Any], source: str, target: str) -> None:
    for requirement in FORWARD_REQUIREMENTS.get((source, target), ()):
        if requirement.startswith("gate:"):
            gate_id = requirement.split(":", 1)[1]
            if not gate_valid(state, gate_id):
                raise StateError(f"Transition requires current valid {gate_id}=PASS")
        elif requirement.startswith("checkpoint:"):
            checkpoint_id = requirement.split(":", 1)[1]
            if not checkpoint_valid(state, checkpoint_id):
                raise StateError(f"Transition requires current author-confirmed {checkpoint_id}")
        elif requirement.startswith("issues:"):
            levels = requirement.split(":", 1)[1].split(",")
            counts = issue_counts(state)
            nonzero = [level for level in levels if counts[level] != 0]
            if nonzero:
                raise StateError("Transition blocked by open issue level(s): " + ", ".join(nonzero))


def ensure_publication_track_transition(state: dict[str, Any], source: str, target: str) -> None:
    """Prevent a language-track bypass at the L7 branch.

    Legacy v1.3 state files did not record publication_track and therefore retain
    the historical sci-english behavior until the author reviews the state.
    """

    track = state.get("publication_track", "sci-english")
    if source != "L7":
        return
    if track == "chinese" and target == "L8":
        raise StateError("publication_track=chinese must skip SCI-English L8 and transition L7 -> L9")
    if track in {"sci-english", "bilingual"} and target == "L9":
        raise StateError(f"publication_track={track} must complete L8 and ENGLISH_STRUCTURE before L9")


def cmd_transition(args: argparse.Namespace) -> None:
    state_path = canonical_path(args.state)
    with state_lock(state_path):
        state = read_state(state_path)
        ensure_mode_allows_mutation(state, "transition")
        source = state["current_stage"]
        target = args.to
        if target not in ALLOWED_TRANSITIONS[source]:
            allowed = ", ".join(sorted(ALLOWED_TRANSITIONS[source])) or "none"
            raise StateError(f"Illegal transition {source} -> {target}; allowed: {allowed}")
        ensure_publication_track_transition(state, source, target)
        if state["mode"] == "audit-only" and int(target[1:]) > 4:
            raise StateError("audit-only mode stops at L4")
        if state["mode"] == "audit-only" and source == "L1" and target == "L2":
            raise StateError("audit-only mode stops at the failed L1 audit; it does not enter evidence repair")
        ensure_late_entry_confirmed(state)
        verify_frozen_artifacts(state)
        if unresolved_blockers(state) and (source, target) not in RECOVERY_TRANSITIONS:
            raise StateError("Open blocker(s) prevent non-recovery transition")
        require_transition_prerequisites(state, source, target)
        if args.dry_run:
            print(f"ALLOWED: {source} -> {target}")
            return
        next_round = int(state.get("revision_round", 0))
        if (source, target) in {("L4", "L5"), ("L10", "L5")}:
            next_round += 1
            if next_round > 2 and not checkpoint_valid(state, "EXTRA_REVISION_ROUND"):
                raise StateError("More than two complete revision rounds require author-confirmed EXTRA_REVISION_ROUND")
        state["current_stage"] = target
        state["stage_epoch"] = int(state.get("stage_epoch", 0)) + 1
        state["stage_visit_id"] = f"{target}-{state['stage_epoch']}"
        state["revision_round"] = next_round
        if target == "L12":
            state["run_status"] = "complete"
        elif unresolved_blockers(state):
            if state.get("run_status") not in {"blocked", "waiting_author"}:
                state["run_status"] = "blocked"
        else:
            state["run_status"] = "active"
        append_event(state, "stage_transition", source=source, target=target, reason=args.reason, actor=args.actor)
        write_state(state_path, state)
    print(f"Transitioned: {source} -> {target}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    init = sub.add_parser("init", help="Create state; supports guarded late-stage adoption and refuses overwrite")
    init.add_argument("--state", required=True)
    init.add_argument("--project-id", required=True)
    init.add_argument("--source", required=True, help="Manuscript file or complete LaTeX source directory")
    init.add_argument("--mode", choices=sorted(MODES), default="execute")
    init.add_argument("--intensity", choices=sorted(INTENSITIES), default="standard")
    init.add_argument("--publication-track", choices=sorted(PUBLICATION_TRACKS), default="sci-english")
    init.add_argument("--target-journal")
    init.add_argument("--entry-stage", choices=sorted(STAGES), default="L0")
    init.add_argument("--manuscript-version", default="M00")
    init.add_argument("--provenance-manifest", help="Required for any entry stage later than L0")
    init.set_defaults(func=cmd_init)

    validate = sub.add_parser("validate", help="Validate state and nested records")
    validate.add_argument("--state", required=True)
    validate.set_defaults(func=cmd_validate)

    status = sub.add_parser("status", help="Show current pipeline status")
    status.add_argument("--state", required=True)
    status.add_argument("--json", action="store_true")
    status.set_defaults(func=cmd_status)

    dispatch = sub.add_parser("dispatch", help="Register a stage/version/Skill-hash-bound downstream dispatch")
    dispatch.add_argument("--state", required=True)
    dispatch.add_argument("--id", required=True, help="Unique dispatch ID")
    dispatch.add_argument("--role", required=True, choices=sorted(DISPATCH_ROLES))
    dispatch.add_argument("--skill", required=True, help="Exact downstream Skill frontmatter name, or author")
    dispatch.add_argument("--skill-path", help="Absolute path to the selected SKILL.md; omit only for author")
    dispatch.add_argument("--instance-id", required=True, help="Fresh unique producer/reviewer/checker instance ID")
    dispatch.add_argument("--task-mode", required=True, help="Exact downstream Skill mode locked for this dispatch")
    dispatch.add_argument("--output", action="append", required=True, help="Pre-registered absolute output path; repeat as needed")
    dispatch.add_argument("--write-scope", action="append", required=True, help="Allowed write path; must exactly match --output")
    dispatch.add_argument("--acceptance-check", action="append", required=True, help="Observable output acceptance check; repeat as needed")
    dispatch.add_argument("--stop-condition", action="append", required=True, help="Condition requiring the downstream call to stop; repeat as needed")
    dispatch.set_defaults(func=cmd_dispatch)

    gate = sub.add_parser("gate", help="Record a stage/version/hash-bound gate decision")
    gate.add_argument("--state", required=True)
    gate.add_argument("--id", required=True, choices=sorted(GATE_STAGE))
    gate.add_argument("--decision", required=True, choices=("PASS", "FAIL", "PENDING"))
    gate.add_argument("--report", required=True, help="Existing structured JSON gate report")
    gate.add_argument("--dispatch-id", required=True, help="Current pre-registered gate/author dispatch")
    gate.set_defaults(func=cmd_gate)

    checkpoint = sub.add_parser("checkpoint", help="Record a version-bound author checkpoint")
    checkpoint.add_argument("--state", required=True)
    checkpoint.add_argument("--id", required=True, choices=sorted(CHECKPOINT_STAGE))
    checkpoint.add_argument("--decision", required=True, choices=("CONFIRMED", "REJECTED", "PENDING"))
    checkpoint.add_argument("--record", required=True, help="Existing author decision/provenance record")
    checkpoint.add_argument("--actor", default="author")
    checkpoint.set_defaults(func=cmd_checkpoint)

    issues = sub.add_parser("issues", help="Compute open counts from authoritative JSON/CSV ledger")
    issues.add_argument("--state", required=True)
    issues.add_argument("--ledger", required=True)
    issues.set_defaults(func=cmd_issues)

    blocker = sub.add_parser("blocker", help="Add or resolve a normalized blocker")
    blocker.add_argument("--state", required=True)
    blocker.add_argument("--action", required=True, choices=("add", "resolve"))
    blocker.add_argument("--id", required=True)
    blocker.add_argument("--kind", choices=("missing_evidence", "authorization", "dependency", "external_state", "integrity"))
    blocker.add_argument("--description")
    blocker.add_argument("--required-action")
    blocker.add_argument("--owner", default="author")
    blocker.add_argument("--run-status", choices=("blocked", "waiting_author"), default="blocked")
    blocker.add_argument("--evidence")
    blocker.set_defaults(func=cmd_blocker)

    artifact = sub.add_parser("artifact", help="Register and hash a file or full directory artifact")
    artifact.add_argument("--state", required=True)
    artifact.add_argument("--kind", required=True)
    artifact.add_argument("--path", required=True)
    artifact.add_argument("--version")
    artifact.add_argument("--stage", choices=sorted(STAGES))
    artifact.add_argument("--dispatch-id", required=True)
    artifact.add_argument("--frozen", action="store_true")
    artifact.set_defaults(func=cmd_artifact)

    verify = sub.add_parser("verify-artifacts", help="Verify all frozen artifacts and current issue ledger")
    verify.add_argument("--state", required=True)
    verify.set_defaults(func=cmd_verify_artifacts)

    version = sub.add_parser("set-version", help="Activate a pre-registered frozen manuscript version")
    version.add_argument("--state", required=True)
    version.add_argument("--version", required=True)
    version.add_argument("--artifact", required=True)
    version.add_argument("--reason", required=True)
    version.set_defaults(func=cmd_set_version)

    transition = sub.add_parser("transition", help="Apply a legal, current-version gated transition")
    transition.add_argument("--state", required=True)
    transition.add_argument("--to", required=True, choices=sorted(STAGES))
    transition.add_argument("--reason", required=True)
    transition.add_argument("--actor", default="orchestrator")
    transition.add_argument("--dry-run", action="store_true")
    transition.set_defaults(func=cmd_transition)
    return parser


def main() -> int:
    args = build_parser().parse_args()
    try:
        args.func(args)
    except StateError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
