#!/usr/bin/env python3
"""Validate and deterministically resolve downstream Codex Skill dependencies.

The checker is read-only and uses no network access. It validates UTF-8,
frontmatter name/description, and a non-empty SKILL body. Exact frontmatter names
are required; directory-name fallbacks are intentionally rejected.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
from dataclasses import dataclass
from pathlib import Path


AUDIT = [
    "academic-pipeline",
    "academic-paper-reviewer",
    "nature-reviewer",
    "paper-audit",
    "documents",
    "pdf",
    "@academic-research-shared",
]

QUICK = [
    "academic-pipeline",
    "paper-audit",
    "nature-statistics",
    "nature-ref-verifier",
    "nature-data",
    "academic-paper",
    "nature-writing",
    "nature-polishing",
    "research-figure-design",
    "nature-figure",
    "scientific-visualization",
    "documents",
    "pdf",
    "@academic-research-shared",
]

STANDARD = [
    "academic-pipeline",
    "academic-paper-reviewer",
    "nature-reviewer",
    "paper-audit",
    "nature-statistics",
    "nature-ref-verifier",
    "academic-search",
    "bib-search-citation",
    "academic-paper",
    "nature-writing",
    "nature-polishing",
    "research-figure-design",
    "nature-figure",
    "scientific-visualization",
    "latex-paper-en",
    "nature-data",
    "documents",
    "pdf",
    "@academic-research-shared",
]

WRITING_STACK = [
    "anti-defensive-writing",
    "paper-audit",
    "nature-polishing",
    "no-ai-slop",
]

MATLAB_FIGURES = ["matlab"]  # Optional backend, not a prerequisite for other jobs.

PROFILES = {
    "audit-only": AUDIT,
    "quick": QUICK,
    "standard": STANDARD,
    "strict": STANDARD,
    "writing-stack": WRITING_STACK,
    "matlab-figures": MATLAB_FIGURES,
    "all": sorted(set(AUDIT + QUICK + STANDARD + MATLAB_FIGURES)),
}


@dataclass(frozen=True)
class Candidate:
    name: str
    path: Path
    root: Path
    root_priority: int
    relative_depth: int
    direct_child: bool
    sha256: str
    version: str | None

    @property
    def score(self) -> tuple[int, int, int, str]:
        return (0 if self.direct_child else 1, self.relative_depth, self.root_priority, str(self.path).lower())


def default_roots() -> list[Path]:
    user = Path.home()
    codex_home = Path(os.environ.get("CODEX_HOME", str(user / ".codex"))).expanduser()
    return [
        codex_home / "skills",
        user / ".agents" / "skills",
        codex_home / "plugins" / "cache",
    ]


def hash_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def hash_tree(path: Path) -> str:
    digest = hashlib.sha256()
    for item in sorted((entry for entry in path.rglob("*") if entry.is_file()), key=lambda entry: entry.relative_to(path).as_posix()):
        digest.update(item.relative_to(path).as_posix().encode("utf-8"))
        digest.update(b"\0")
        digest.update(bytes.fromhex(hash_file(item)))
        digest.update(b"\0")
    return digest.hexdigest()


def validate_skill_file(skill_file: Path) -> tuple[str | None, str | None, str | None]:
    try:
        text = skill_file.read_text(encoding="utf-8", errors="strict")
    except (OSError, UnicodeError) as exc:
        return None, None, f"cannot read strict UTF-8: {exc}"
    match = re.match(r"\A---\s*\r?\n(.*?)\r?\n---\s*\r?\n(.*)\Z", text, flags=re.DOTALL)
    if not match:
        return None, None, "missing valid YAML-style frontmatter delimiters"
    header, body = match.groups()
    name_match = re.search(r"(?m)^name\s*:\s*(.+?)\s*$", header)
    description_match = re.search(r"(?m)^description\s*:\s*(.*)$", header)
    if not name_match:
        return None, None, "frontmatter name is missing"
    if not description_match:
        return None, None, "frontmatter description is missing"
    raw_name = name_match.group(1).strip().strip("\"'")
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", raw_name):
        return None, None, f"invalid frontmatter name: {raw_name!r}"
    description_value = description_match.group(1).strip()
    if not description_value and not re.search(r"(?m)^description\s*:\s*[>|-]", header):
        return None, None, "frontmatter description is empty"
    if len(body.strip()) < 40 or re.search(r"\[(?:TO)(?:DO)", body):
        return None, None, "SKILL body is empty, placeholder-only, or incomplete"
    version_match = re.search(r"(?m)^version\s*:\s*[\"']?([^\"'\r\n]+)", header)
    if not version_match:
        version_match = re.search(r"(?ms)^metadata\s*:\s*\r?\n(?:^[ \t]+.*\r?\n)*?^[ \t]+version\s*:\s*[\"']?([^\"'\r\n]+)", header)
    version = version_match.group(1).strip() if version_match else None
    return raw_name, version, None


def scan(roots: list[Path]) -> tuple[dict[str, list[Candidate]], list[dict[str, str]], list[str]]:
    index: dict[str, list[Candidate]] = {}
    invalid: list[dict[str, str]] = []
    warnings: list[str] = []
    seen: set[Path] = set()
    for root_priority, root in enumerate(roots):
        if not root.is_dir():
            warnings.append(f"root not found: {root}")
            continue
        try:
            for skill_file in root.rglob("SKILL.md"):
                lexical = skill_file.absolute()
                resolved_target = skill_file.resolve()
                if resolved_target in seen:
                    continue
                seen.add(resolved_target)
                name, version, error = validate_skill_file(lexical)
                if error or not name:
                    invalid.append({"path": str(lexical), "error": error or "unknown validation error"})
                    continue
                relative = lexical.relative_to(root)
                candidate = Candidate(
                    name=name,
                    path=lexical,
                    root=root,
                    root_priority=root_priority,
                    relative_depth=len(relative.parts),
                    direct_child=len(relative.parts) == 2,
                    sha256=hash_file(lexical),
                    version=version,
                )
                index.setdefault(name, []).append(candidate)
        except (OSError, ValueError) as exc:
            warnings.append(f"scan error at {root}: {exc}")
    return index, invalid, warnings


def shared_bundle_paths(selected: dict[str, Candidate]) -> list[Path]:
    paths: list[Path] = []
    for skill_name in ("academic-pipeline", "academic-paper", "academic-paper-reviewer"):
        candidate = selected.get(skill_name)
        if not candidate:
            continue
        shared = candidate.path.parent.parent / "shared"
        required = [
            shared / "sprint_contract.schema.json",
            shared / "handoff_schemas.md",
            shared / "references" / "intent_clarification_protocol.md",
        ]
        if all(path.is_file() for path in required):
            resolved = shared.resolve()
            if resolved not in paths:
                paths.append(resolved)
    return paths


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", choices=sorted(PROFILES), default="standard")
    parser.add_argument("--root", action="append", default=[], help="Additional skill root to scan after defaults")
    parser.add_argument("--skill", action="append", default=[], help="Check only explicitly selected module adapter skills; repeat")
    parser.add_argument("--json", action="store_true", help="Emit a reproducible selected-path manifest")
    args = parser.parse_args()

    roots = default_roots() + [Path(value).expanduser() for value in args.root]
    normalized_roots: list[Path] = []
    for root in roots:
        resolved = root.resolve()
        if resolved not in normalized_roots:
            normalized_roots.append(resolved)

    index, invalid, warnings = scan(normalized_roots)
    selected: dict[str, Candidate] = {}
    for name, candidates in index.items():
        selected[name] = sorted(candidates, key=lambda item: item.score)[0]
    shared = shared_bundle_paths(selected)

    rows: list[dict[str, object]] = []
    missing: list[str] = []
    for dependency in list(dict.fromkeys(args.skill or PROFILES[args.profile])):
        if dependency == "@academic-research-shared":
            chosen = str(shared[0]) if shared else None
            alternatives = [str(path) for path in shared[1:]]
            selected_name = dependency if chosen else None
            selected_version = None
            selected_sha256 = hash_tree(shared[0]) if shared else None
        else:
            candidate = selected.get(dependency)
            chosen = str(candidate.path) if candidate else None
            selected_name = candidate.name if candidate else None
            selected_version = candidate.version if candidate else None
            selected_sha256 = candidate.sha256 if candidate else None
            alternatives = [
                str(item.path)
                for item in sorted(index.get(dependency, []), key=lambda item: item.score)
                if candidate is None or item.path != candidate.path
            ]
        status = "SELECTED" if chosen else "MISSING"
        if not chosen:
            missing.append(dependency)
        rows.append(
            {
                "dependency": dependency,
                "status": status,
                "selected": chosen,
                "selected_name": selected_name,
                "selected_version": selected_version,
                "selected_sha256": selected_sha256,
                "alternatives": alternatives,
            }
        )

    payload = {
        "profile": args.profile,
        "selection_policy": "direct child, then shallower path, then root priority (.codex, .agents, plugins), then lexical path",
        "roots": [str(root) for root in normalized_roots],
        "dependencies": rows,
        "invalid_skill_files": invalid,
        "warnings": warnings,
        "missing": missing,
    }
    if args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(f"Profile: {args.profile}")
        for row in rows:
            print(f"{row['status']:8} {row['dependency']}")
            if row["selected"]:
                print(f"           {row['selected']}")
            for alternative in row["alternatives"]:
                print(f"ALT        {alternative}")
        for warning in warnings:
            print(f"WARNING {warning}", file=sys.stderr)
        if invalid:
            print(f"NOTE: ignored {len(invalid)} invalid/unreadable SKILL.md file(s)", file=sys.stderr)
        if missing:
            print("Missing: " + ", ".join(missing), file=sys.stderr)
        else:
            print("All required dependencies are valid and deterministically selected.")
    return 1 if missing else 0


if __name__ == "__main__":
    raise SystemExit(main())
