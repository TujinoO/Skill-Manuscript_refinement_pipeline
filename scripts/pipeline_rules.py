"""Canonical full-pipeline stage, role, artifact and gate rules. No I/O."""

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
        "matlab": {"producer"},
        "scientific-visualization": {"reviewer", "gate"},
        "paper-audit": {"reviewer", "gate"},
    },
    "L8": {
        "nature-writing": {"producer"},
        "paper-audit": {"reviewer", "gate"},
        "nature-reviewer": {"reviewer"},
        "academic-pipeline": {"gate"},
    },
    "L9": {
        "academic-paper": {"producer"},
        "nature-polishing": {"producer"},
        "nature-writing": {"producer"},
        "anti-defensive-writing": {"producer"},
        "no-ai-slop": {"producer"},
        "latex-paper-en": {"producer"},
        "documents": {"producer"},
        "nature-data": {"producer", "reviewer"},
        "paper-audit": {"reviewer", "gate"},
    },
    "L10": {
        "academic-paper-reviewer": {"reviewer", "gate"},
        "nature-reviewer": {"reviewer", "gate"},
        "paper-audit": {"reviewer", "gate"},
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
    ("L7_FIGURE_QA", "figure_contract"): {"research-figure-design", "nature-figure", "matlab"},
    ("L7_FIGURE_QA", "figure_build_manifest"): {"research-figure-design", "nature-figure", "matlab"},
    ("L7_FIGURE_QA", "figure_export"): {"research-figure-design", "nature-figure", "matlab"},
    ("L7_FIGURE_QA", "figure_package_validation"): {"scientific-visualization"},
    ("L7_FIGURE_QA", "figure_qa"): {"scientific-visualization"},
    ("L9_CANDIDATE_FREEZE", "@current_manuscript"): {"nature-polishing", "latex-paper-en", "documents", "nature-writing", "academic-paper"},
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

# The local coordinator replaces nested academic-pipeline orchestration for new
# runs. Keep legacy identities valid for existing state files and evidence.
COORDINATOR_SKILL = "manuscript-refinement-pipeline"
for _stage_roles in STAGE_SKILL_ROLES.values():
    if "academic-pipeline" in _stage_roles:
        _stage_roles[COORDINATOR_SKILL] = set(_stage_roles["academic-pipeline"])
for _artifact_skills in REQUIRED_ARTIFACT_SKILLS.values():
    if "academic-pipeline" in _artifact_skills:
        _artifact_skills.add(COORDINATOR_SKILL)

# Presentation-only recovery returns to L7, then follows the ordinary downstream
# gates. Scientific changes still return to L2/L5 and earn a new G3.
for _source in ("L9", "L10", "L11"):
    ALLOWED_TRANSITIONS[_source].add("L7")
    RECOVERY_TRANSITIONS.add((_source, "L7"))
ALLOWED_TRANSITIONS["L7"].add("L4")
RECOVERY_TRANSITIONS.add(("L7", "L4"))


