#!/usr/bin/env python3
"""Module discovery, scoped loading plans, and request/result contract validation.

Uses only the standard library. Validation is read-only and never signs a
manuscript gate. Explicit output paths must be new files outside frozen inputs.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent.parent
REGISTRY = ROOT / "references/module-registry.json"
SCOPES = {"full_pipeline", "section_task", "figure_task", "reference_task", "audit_task", "plan", "status"}
OPERATIONS = {"plan", "audit", "produce", "revise", "status"}
HEX64 = re.compile(r"[a-f0-9]{64}")


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def request_digest(payload):
    """Bind the complete JSON request, independent of whitespace/key order."""
    return hashlib.sha256(json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")).hexdigest()


def registry():
    return read_json(REGISTRY)


def check_registry(data=None):
    data = registry() if data is None else data
    errors = []
    if not isinstance(data, dict) or data.get("schema_version") != "1.0":
        return ["registry schema_version must be 1.0"]
    modules = data.get("modules", {})
    if not isinstance(modules, dict) or not modules:
        return ["registry modules must be a non-empty object"]
    required = {"version", "purpose", "contract", "stages", "scopes", "inputs", "outputs", "producer_options", "checker_options", "references", "invalidates", "acceptance", "evaluation_cases"}
    for name, item in modules.items():
        if not re.fullmatch(r"[a-z][a-z0-9-]*", name) or not isinstance(item, dict):
            errors.append(f"invalid module: {name}")
            continue
        errors.extend(f"{name}: missing {key}" for key in required - item.keys())
        for key in ("stages", "scopes", "inputs", "outputs", "producer_options", "checker_options", "references", "invalidates", "acceptance", "evaluation_cases"):
            if not strings(item.get(key)):
                errors.append(f"{name}.{key} must be a string list")
        if not required <= item.keys() or any(not strings(item.get(k)) for k in required - {"purpose", "version", "contract"}):
            continue
        if not all(nonempty(item[k]) for k in ("purpose", "version", "contract")):
            errors.append(f"{name}: purpose/version/contract must be non-empty strings")
            continue
        if not re.fullmatch(r"\d+\.\d+\.\d+", item["version"]):
            errors.append(f"{name}: version must use major.minor.patch")
        for key in ("scopes", "inputs", "outputs", "acceptance", "evaluation_cases"):
            if not item[key] or len(item[key]) != len(set(item[key])):
                errors.append(f"{name}.{key} must be non-empty and unique")
        if not set(item["scopes"]) <= SCOPES:
            errors.append(f"{name}: unknown scope")
        if not set(item["invalidates"]) <= set(modules):
            errors.append(f"{name}: unknown affected module")
        if any(not re.fullmatch(r"L(?:[0-9]|1[0-2])", s) for s in item["stages"]):
            errors.append(f"{name}: unknown stage")
        for value in [item["contract"], *item["references"]]:
            p = ROOT / value
            if not p.resolve().is_relative_to(ROOT) or not p.is_file():
                errors.append(f"{name}: missing/outside reference {value}")
    sections = data.get("sections")
    if not isinstance(sections, dict) or not sections:
        errors.append("sections must be a non-empty object")
    else:
        for name, value in sections.items():
            if not nonempty(value) or not (ROOT / value).resolve().is_relative_to(ROOT) or not (ROOT / value).is_file():
                errors.append(f"section {name}: missing/outside contract")
    return errors


def loading_plan(modules, scope, sections=()):
    data = registry()
    selected = data["modules"]
    unknown = set(modules) - set(selected)
    if unknown or scope not in SCOPES:
        raise ValueError(f"Unknown modules/scope: {sorted(unknown)} / {scope}")
    refs = ["references/routing.md", "references/module-interface.md"]
    if scope == "full_pipeline":
        refs += ["references/workflow.md", "references/state-schema.md"]
    rows = {}
    for name in dict.fromkeys(modules):
        item = selected[name]
        if scope not in item["scopes"]:
            raise ValueError(f"{name} does not support scope={scope}")
        refs += [item["contract"], *item["references"]]
        rows[name] = {k: item[k] for k in ("version", "inputs", "outputs", "producer_options", "checker_options", "acceptance", "invalidates")}
    for section in sections:
        if section not in data["sections"]:
            raise ValueError(f"Unknown section: {section}")
        refs.append(data["sections"][section])
    refs = list(dict.fromkeys(refs))
    return {"schema_version": "1.0", "scope": scope, "uses_manuscript_state": scope == "full_pipeline",
            "modules": rows, "references": refs,
            "reference_characters": sum(len((ROOT / p).read_text(encoding="utf-8")) for p in refs),
            "boundary": "Select applicable producer/checker options; do not load every option. This plan grants no manuscript gate."}


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def strings(value):
    return isinstance(value, list) and all(nonempty(x) for x in value)


def file_ref(value, label, errors):
    if not isinstance(value, dict):
        errors.append(f"{label}: expected path/sha256 object")
        return None
    raw = value.get("path")
    if not nonempty(raw) or not Path(raw).is_absolute():
        errors.append(f"{label}: path must be absolute")
        return None
    p = Path(raw).resolve()
    if not p.is_file() or not isinstance(value.get("sha256"), str) or not HEX64.fullmatch(value["sha256"]):
        errors.append(f"{label}: missing file or invalid sha256")
    elif sha(p) != value["sha256"]:
        errors.append(f"{label}: hash changed")
    return p


def validate_request(payload, *, completed=False):
    errors = []
    if not isinstance(payload, dict):
        return ["request must be an object"]
    if payload.get("schema_version") != "1.0":
        errors.append("request schema_version must be 1.0")
    for key in ("request_id", "objective", "source_language", "target_language"):
        if not nonempty(payload.get(key)):
            errors.append(f"{key} is required")
    module = registry()["modules"].get(payload.get("module"))
    if not module:
        errors.append("unknown module")
        return errors
    scope, operation = payload.get("scope"), payload.get("operation")
    if scope not in module["scopes"]:
        errors.append("unsupported scope for module")
    if operation not in OPERATIONS:
        errors.append("unknown operation")
    if scope in {"plan", "status"} and operation != scope:
        errors.append("plan/status scope cannot mutate manuscript")
    if scope == "audit_task" and operation != "audit":
        errors.append("audit_task requires audit operation")
    if scope != "full_pipeline" and payload.get("stage") is not None:
        errors.append("standalone request must not invent a manuscript stage")
    if scope == "full_pipeline" and payload.get("stage") not in module["stages"]:
        errors.append("stage not owned by this module")
    for key in ("protected_facts", "acceptance_checks", "stop_conditions", "sections", "forbidden_inputs"):
        if not strings(payload.get(key)):
            errors.append(f"{key} must be a string list")
    if not payload.get("acceptance_checks"):
        errors.append("acceptance_checks cannot be empty")
    if not set(payload.get("sections", []) if strings(payload.get("sections")) else []) <= set(registry()["sections"]):
        errors.append("unknown section")
    inputs = payload.get("inputs")
    if not isinstance(inputs, list):
        errors.append("inputs must be a list")
        inputs = []
    if operation not in {"plan", "status"} and not inputs:
        errors.append("production/audit requires frozen input files")
    source_paths = [file_ref(x, f"inputs[{i}]", errors) for i, x in enumerate(inputs)]
    bindings = payload.get("instruction_bindings")
    if not isinstance(bindings, list) or not bindings:
        errors.append("instruction_bindings must freeze registry, module contract and actually used instruction files")
        bindings = []
    bound = {file_ref(x, f"instruction_bindings[{i}]", errors) for i, x in enumerate(bindings)}
    for required in (REGISTRY, ROOT / module["contract"]):
        if required.resolve() not in bound:
            errors.append(f"missing instruction binding: {required}")
    authorization = payload.get("authorization")
    if not isinstance(authorization, dict) or not all(nonempty(authorization.get(k)) for k in ("scope_id", "user_instruction")):
        errors.append("authorization requires scope_id and actual user_instruction")
    elif not strings(authorization.get("allowed_operations")) or operation not in authorization["allowed_operations"]:
        errors.append("operation is not in authorization scope")
    outputs = payload.get("outputs")
    if not isinstance(outputs, list) or not outputs:
        errors.append("outputs must be a non-empty list")
        outputs = []
    seen = set()
    for out in outputs:
        if not isinstance(out, dict) or out.get("kind") not in module["outputs"] or not nonempty(out.get("path")):
            errors.append("output needs a module-owned kind and path")
            continue
        p = Path(out["path"]).resolve()
        if not Path(out["path"]).is_absolute() or p in seen or p in source_paths or p in bound:
            errors.append("output must be unique, absolute and separate from input/instructions")
        if p.exists() and not completed:
            errors.append(f"output already exists: {p}")
        if operation in {"plan", "audit", "status"} and out["kind"] in {"manuscript", "figure_export", "formatted_source", "translation"}:
            errors.append("read-only operation cannot produce a revised source")
        seen.add(p)
    return errors


def validate_result(payload, request):
    errors = validate_request(request, completed=True)
    if errors:
        return errors
    if not isinstance(payload, dict):
        return errors + ["result must be an object"]
    if payload.get("schema_version") != "1.0" or payload.get("request_id") != request.get("request_id") or payload.get("module") != request.get("module"):
        errors.append("result must bind request_id/module/schema")
    if payload.get("request_sha256") != request_digest(request):
        errors.append("result must bind the canonical digest of the complete request")
    status = payload.get("status")
    if status not in {"complete", "partial", "blocked", "not_applicable"}:
        errors.append("invalid result status")
    for key in ("limitations", "changes", "unresolved_items", "affected_modules"):
        if not strings(payload.get(key)):
            errors.append(f"result.{key} must be a string list")
    if not set(payload.get("affected_modules", []) if strings(payload.get("affected_modules")) else []) <= set(registry()["modules"]):
        errors.append("unknown affected module")
    checks = payload.get("checks")
    if not isinstance(checks, list) or any(not isinstance(x, dict) or not nonempty(x.get("name")) or x.get("status") not in {"pass", "fail", "not_applicable"} or not nonempty(x.get("evidence")) for x in checks):
        errors.append("checks require name/status/evidence")
        checks = []
    names = [x["name"] for x in checks]
    if len(names) != len(set(names)):
        errors.append("duplicate check names")
    if status == "complete" and (set(names) != set(request.get("acceptance_checks", [])) or any(x["status"] == "fail" for x in checks) or payload.get("unresolved_items")):
        errors.append("complete requires every requested check and no failed/unresolved item")
    artifacts = payload.get("artifacts", [])
    if not isinstance(artifacts, list):
        errors.append("artifacts must be a list")
        artifacts = []
    declared = {(x["kind"], str(Path(x["path"]).resolve())) for x in request.get("outputs", []) if isinstance(x, dict) and nonempty(x.get("path")) and nonempty(x.get("kind"))}
    actual = set()
    for i, record in enumerate(artifacts):
        p = file_ref(record, f"artifacts[{i}]", errors)
        key = (record.get("kind"), str(p)) if isinstance(record, dict) else (None, str(p))
        if key in actual or key not in declared:
            errors.append("duplicate or undeclared result artifact")
        actual.add(key)
    if status == "complete" and actual != declared:
        errors.append("complete result is missing declared outputs")
    if request.get("scope") != "full_pipeline" and payload.get("manuscript_gates", []):
        errors.append("standalone completion cannot grant manuscript gates")
    if not strings(payload.get("manuscript_gates")):
        errors.append("manuscript_gates must be a string list")
    if status in {"partial", "blocked"} and not payload.get("unresolved_items"):
        errors.append("partial/blocked requires explicit unresolved_items")
    if status == "not_applicable" and not payload.get("limitations"):
        errors.append("not_applicable requires an explicit reason in limitations")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("list")
    sub.add_parser("validate-registry")
    show = sub.add_parser("show"); show.add_argument("module")
    plan = sub.add_parser("plan"); plan.add_argument("--module", action="append", required=True)
    plan.add_argument("--scope", choices=sorted(SCOPES), required=True)
    plan.add_argument("--section", action="append", default=[])
    validate = sub.add_parser("validate-request"); validate.add_argument("path")
    digest = sub.add_parser("digest-request"); digest.add_argument("path")
    result = sub.add_parser("validate-result"); result.add_argument("path"); result.add_argument("--request", required=True)
    args = parser.parse_args()
    try:
        if args.command == "list":
            output = {k: {"purpose": v["purpose"], "version": v["version"], "contract": v["contract"]} for k, v in registry()["modules"].items()}
        elif args.command == "show":
            output = registry()["modules"][args.module]
        elif args.command == "plan":
            output = loading_plan(args.module, args.scope, args.section)
        elif args.command == "digest-request":
            output = {"request_sha256": request_digest(read_json(args.path))}
        else:
            errors = check_registry() if args.command == "validate-registry" else validate_request(read_json(args.path)) if args.command == "validate-request" else validate_result(read_json(args.path), read_json(args.request))
            output = {"structure_pass": not errors, "errors": errors, "boundary": "Contract checks do not establish scientific validity, real authorization, context isolation or manuscript gate PASS."}
            print(json.dumps(output, ensure_ascii=False, indent=2))
            return int(bool(errors))
        print(json.dumps(output, ensure_ascii=False, indent=2))
        return 0
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(json.dumps({"structure_pass": False, "errors": [str(exc)]}, ensure_ascii=False))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
