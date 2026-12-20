#!/usr/bin/env python3
"""Behavioral interface/regression tests. Synthetic files are retained, never deleted."""
from __future__ import annotations
import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import check_skill_dependencies as deps
import figure_package_validate as fv
import manuscript_integrity_scan as scan
import module_contracts as mc
import pipeline_state as ps
import writing_contracts as wc
import self_test as legacy

RUN = Path(tempfile.mkdtemp(prefix="manuscript-modules-selftest-"))


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False) if not isinstance(value, str) else value, encoding="utf-8")
    return path


def ref(path):
    return {"path": str(path.resolve()), "sha256": mc.sha(path)}


class Modules(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix="case-", dir=RUN))
        self.source = write(self.root / "source.md", "# Results\nAccuracy was 91.8% in this evaluation.\n")
        self.output = self.root / "abstract.md"
        self.request = {"schema_version": "1.0", "request_id": "language-1", "module": "language", "scope": "section_task",
                        "operation": "revise", "stage": None, "objective": "Polish only supplied text", "sections": ["title-abstract"],
                        "source_language": "en", "target_language": "en", "inputs": [ref(self.source)],
                        "instruction_bindings": [ref(mc.REGISTRY), ref(mc.ROOT / "references/modules/language.md")],
                        "authorization": {"scope_id": "wording", "user_instruction": "Polish only this text", "allowed_operations": ["revise"]},
                        "protected_facts": ["91.8%, evaluation scope"], "forbidden_inputs": [],
                        "outputs": [{"kind": "manuscript", "path": str(self.output)}],
                        "acceptance_checks": ["facts preserved"], "stop_conditions": ["Ambiguous scientific meaning"]}

    def test_registry_and_scenarios_are_complete(self):
        self.assertEqual(mc.check_registry(), [])
        r = mc.registry()
        cases = mc.read_json(mc.ROOT / "evals/module-scenarios.json")["cases"]
        ids = {c["id"] for c in cases}
        self.assertEqual(len(ids), len(cases))
        for name, card in r["modules"].items():
            self.assertTrue(set(card["evaluation_cases"]) <= ids)
            self.assertIn(card["version"], (mc.ROOT / card["contract"]).read_text(encoding="utf-8"))
        self.assertEqual(len(r["modules"]), 11)

    def test_small_task_does_not_load_full_pipeline(self):
        p = mc.loading_plan(["language"], "section_task", ["title-abstract"])
        self.assertFalse(p["uses_manuscript_state"])
        self.assertNotIn("references/workflow.md", p["references"])
        self.assertNotIn("references/figure-information-density.md", p["references"])
        with self.assertRaises(ValueError):
            mc.loading_plan(["unknown"], "plan")

    def test_every_required_stage_artifact_has_a_module_interface(self):
        modules = mc.registry()["modules"]
        for gate, kinds in ps.CURRENT_VISIT_REQUIRED_ARTIFACTS.items():
            stage = ps.GATE_STAGE[gate]
            for kind in kinds:
                expected = "manuscript" if kind == "@current_manuscript" else kind
                owners = [m for m in modules.values() if stage in m["stages"] and expected in m["outputs"]]
                self.assertTrue(owners, f"{stage}/{gate}/{kind} has no compatible module interface")
                allowed = ps.REQUIRED_ARTIFACT_SKILLS.get((gate, kind), set(ps.STAGE_SKILL_ROLES[stage]))
                candidates = {skill for m in owners for skill in m["producer_options"] + m["checker_options"]}
                self.assertTrue(allowed & candidates, f"{stage}/{kind} has no allowed specialist adapter")

    def test_request_accepts_scoped_work(self):
        self.assertEqual(mc.validate_request(self.request), [])

    def test_matlab_production_keeps_independent_gate(self):
        skill_path, digest, _ = ps.selected_dependency_identity("matlab")
        self.assertEqual(ps.read_skill_identity(skill_path, "matlab")[0], digest)
        ps.ensure_stage_skill_role("L7", "matlab", "producer")
        for role in ("reviewer", "gate"):
            with self.assertRaises(ps.StateError):
                ps.ensure_stage_skill_role("L7", "matlab", role)
        for kind in ("figure_contract", "figure_build_manifest", "figure_export"):
            self.assertIn("matlab", ps.REQUIRED_ARTIFACT_SKILLS[("L7_FIGURE_QA", kind)])
        for kind in ("figure_package_validation", "figure_qa"):
            self.assertNotIn("matlab", ps.REQUIRED_ARTIFACT_SKILLS[("L7_FIGURE_QA", kind)])
        self.assertNotIn("matlab", deps.STANDARD)

    def test_matlab_manifest_preserves_provenance_and_evidence_checks(self):
        skill = write(self.root / "matlab" / "SKILL.md", "---\nname: matlab\ndescription: Synthetic test skill\n---\nTest only.\n")
        contract = write(self.root / "contract.json", {"boundary": "Synthetic validator fixture only"})
        data = write(self.root / "data.csv", "x,y\n1,2\n")
        export = write(self.root / "plot.svg", '<svg xmlns="http://www.w3.org/2000/svg"></svg>')
        manifest = {
            "schema_version": "1.0", "pipeline": "manuscript-refinement-pipeline",
            "figure_id": "F-test", "figure_kind": "quantitative", "submission_status": "formal_candidate",
            "manuscript": {"version": "M00", **ref(self.source)},
            "producer": {"skill": "matlab", "skill_path": str(skill), "skill_sha256": mc.sha(skill)},
            "contract": ref(contract),
            "sources": [{"id": "test", **ref(data), "source_mode": "measured", "scientific_role": "Test-only synthetic fixture",
                         "claim_ids": ["test"], "counts_toward_density": True, "replacement_required": False, "transformation": "none"}],
            "outputs": [{**ref(export), "format": "svg", "role": "vector_export"}],
            "comparison_geometry": {"applicable": True, "locked_fields": ["axes", "limits"]},
            "pptx_qa": {"applicable": False},
        }
        path = self.root / "manifest.json"
        def check(value):
            write(path, value)
            return fv.validate_manifest(path)
        self.assertEqual(check(manifest)["decision"], "PASS")
        bad = copy.deepcopy(manifest)
        bad["sources"][0]["source_mode"] = "simulated"
        self.assertFalse(check(bad)["l7_eligible"])
        bad = copy.deepcopy(manifest)
        bad["producer"]["skill"] = "nature-figure"
        self.assertEqual(check(bad)["decision"], "FAIL")
        write(export, "Changed after binding")
        self.assertEqual(check(manifest)["decision"], "FAIL")

    def test_no_fake_stage_or_readonly_mutation(self):
        self.request["stage"] = "L9"
        self.assertTrue(mc.validate_request(self.request))
        self.request["stage"] = None
        self.request["scope"] = "plan"
        self.assertTrue(mc.validate_request(self.request))
        self.request["scope"] = "section_task"
        self.request["authorization"]["allowed_operations"] = ["audit"]
        self.assertTrue(mc.validate_request(self.request))

    def test_output_may_not_overwrite_input_or_existing_file(self):
        self.request["outputs"][0]["path"] = str(self.source)
        self.assertTrue(mc.validate_request(self.request))
        self.request["outputs"][0]["path"] = str(write(self.output, "Existing user text"))
        self.assertTrue(mc.validate_request(self.request))

    def test_source_and_used_instruction_drift_rejected(self):
        instruction = write(self.root / "rule.md", "Retain denominator")
        self.request["instruction_bindings"].append(ref(instruction))
        self.assertEqual(mc.validate_request(self.request), [])
        write(instruction, "Changed instruction")
        self.assertTrue(mc.validate_request(self.request))
        self.request["instruction_bindings"].pop()
        write(self.source, "Accuracy was changed")
        self.assertTrue(mc.validate_request(self.request))

    def test_complete_result_requires_outputs_and_acceptance(self):
        write(self.output, "Accuracy was 91.8% in this evaluation.")
        result = {"schema_version": "1.0", "request_id": "language-1", "request_sha256": mc.request_digest(self.request), "module": "language", "status": "complete",
                  "artifacts": [{"kind": "manuscript", **ref(self.output)}],
                  "checks": [{"name": "facts preserved", "status": "pass", "evidence": "91.8% and evaluation condition unchanged in both files"}],
                  "changes": ["Expression only"], "affected_modules": ["integrity"], "unresolved_items": [], "limitations": [], "manuscript_gates": []}
        self.assertEqual(mc.validate_result(result, self.request), [])
        altered = copy.deepcopy(self.request)
        altered["objective"] = "Rewrite the whole paper"
        self.assertTrue(mc.validate_result(result, altered))
        self.assertEqual(mc.request_digest(self.request), mc.request_digest(dict(reversed(list(self.request.items())))))
        result["artifacts"] = []
        self.assertTrue(mc.validate_result(result, self.request))
        result["artifacts"] = [{"kind": "manuscript", **ref(self.output)}]
        result["manuscript_gates"] = ["G3"]
        self.assertTrue(mc.validate_result(result, self.request))
        result["manuscript_gates"] = []
        result["checks"][0]["status"] = "fail"
        self.assertTrue(mc.validate_result(result, self.request))
        write(self.root / "request.json", self.request)

    def test_malformed_registry_and_result_are_rejected(self):
        data = mc.registry()
        data["modules"]["language"]["scopes"] = [{}]
        data["sections"] = {"title-abstract": None}
        self.assertTrue(mc.check_registry(data))
        self.assertTrue(mc.validate_result({}, []))

    def test_typst_has_source_only_boundary(self):
        p = write(self.root / "typst" / "main.typ", "= Results\nAccuracy is 91.8%\n")
        units, meta = scan.read_source(str(p))
        self.assertTrue(units)
        self.assertIn("typst", meta["extraction_method"])
        self.assertTrue(any("not" in x.lower() or "source-only" in x for x in meta["boundaries"]))
        units, meta = scan.read_source(str(p.parent))
        self.assertEqual(meta["format"], "typst-or-mixed-directory")

    def test_real_simulation_requires_provenance(self):
        source = {"id": "sim", **ref(self.source), "source_mode": "numerical-simulation", "counts_toward_density": True,
                  "replacement_required": False, "scientific_role": "Simulation study", "claim_ids": ["C1"]}
        errors = []
        fv.validate_sources([source], formal=True, figure_kind="quantitative", errors=errors, warnings=[])
        self.assertTrue(errors)
        source["simulation"] = {"code": ref(write(self.root / "simulate.py", "# synthetic fixture")), "configuration": ref(write(self.root / "config.json", {"seed": 42})),
                                "seed_policy": "42", "assumptions": "Synthetic contract fixture", "validation": "Test-only example",
                                "claim_boundary": "Simulation conditions only", "disclosure_location": "caption"}
        errors = []
        fv.validate_sources([source], formal=True, figure_kind="quantitative", errors=errors, warnings=[])
        self.assertEqual(errors, [])
        source["source_mode"] = "simulated"
        errors = []
        fv.validate_sources([source], formal=True, figure_kind="quantitative", errors=errors, warnings=[])
        self.assertTrue(errors)

    def test_typed_scoring_does_not_require_invented_quantities(self):
        p = {k: "Test-only contract" for k in wc.FIGURE_REQUIRED}
        p["panel_map"] = {"a": {k: "Synthetic conceptual content" for k in ("question", "evidence", "unique_contribution", "source", "transformation")}}
        p["scoring_profile"] = "logic"
        p["score_not_applicable"] = {"quantitative_verifiability": "No numerical claim", "cross_panel_linkage": "Single conceptual panel"}
        p["information_density_scores"] = {k: None if k in p["score_not_applicable"] else 3 for k in wc.SCORE_KEYS}
        p["vetoes"] = []
        self.assertEqual(wc.validate_figure(p)["decision"], "PASS")
        p["scoring_profile"] = "quantitative"
        self.assertEqual(wc.validate_figure(p)["decision"], "FAIL")

    def basic_state(self, stage="L7"):
        return {"project_id": "fixture", "manuscript_version": "M00", "current_stage": stage, "stage_visit_id": stage + "-1", "intensity": "quick",
                "artifacts": [{"kind": "source_manuscript", **ref(self.source), "path_type": "file", "file_count": 1, "version": "M00", "stage": "L0", "stage_visit_id": "L0-0", "producer": "author", "frozen": True}],
                "dispatches": {}, "gates": {}, "checkpoints": {}}

    def test_no_figures_requires_independent_current_inventory(self):
        s = self.basic_state()
        with self.assertRaises(ps.StateError):
            ps.required_artifact_check(s, "L7_FIGURE_QA")
        qa = write(self.root / "no-figures.json", {"applicability": "not_applicable", "figure_inventory": [], "reason": "This fixture has no figures",
                  "manuscript": {"version": "M00", **ref(self.source)}})
        s["artifacts"].append({"kind": "figure_qa", **ref(qa), "path_type": "file", "file_count": 1, "version": "M00", "stage": "L7", "stage_visit_id": "L7-1", "producer": "reviewer", "dispatch_id": "qa", "frozen": True})
        s["dispatches"]["qa"] = {"role": "reviewer", "skill": "paper-audit", "input_sha256": mc.sha(self.source), "instance_id": "reviewer"}
        self.assertTrue(ps.no_figures_applicable(s))
        ps.required_artifact_check(s, "L7_FIGURE_QA")
        ps.validate_gate_independence(s, "L7_FIGURE_QA", {"role": "gate", "skill": "paper-audit", "instance_id": "fresh-gate"})
        s["artifacts"].append({"kind": "figure_export", "version": "M00", "stage_visit_id": "L7-1"})
        self.assertFalse(ps.no_figures_applicable(s))

    def test_quick_gate_is_independent_and_dependency_complete(self):
        s = self.basic_state("L10")
        s["artifacts"].append({"kind": "re_review_report", "version": "M00", "stage_visit_id": "L10-1", "dispatch_id": "review"})
        s["dispatches"]["review"] = {"instance_id": "route", "skill": "paper-audit", "role": "reviewer"}
        gate = {"dispatch_id": "synthesis", "role": "gate", "skill": "paper-audit", "instance_id": "fresh"}
        ps.validate_gate_independence(s, "G4_REREVIEW", gate)
        gate["instance_id"] = "route"
        with self.assertRaises(ps.StateError):
            ps.validate_gate_independence(s, "G4_REREVIEW", gate)
        self.assertIn("nature-data", deps.QUICK)
        ps.ensure_stage_skill_role("L10", "paper-audit", "gate")

    def test_no_figure_and_quick_g4_cli_roundtrip(self):
        # These synthetic stage fixtures test the public dispatch/artifact/gate/
        # transition integration. They are not real upstream scientific evidence.
        paper = legacy.installed_skill("paper-audit")
        for stage, gate_id, kind, destination in [("L7", "L7_FIGURE_QA", "figure_qa", "L9"), ("L10", "G4_REREVIEW", "re_review_report", "L11")]:
            with self.subTest(stage=stage):
                state_path = self.root / (stage + "-state.json")
                legacy.run(["init", "--state", str(state_path), "--project-id", "synthetic-only", "--source", str(self.source), "--intensity", "quick", "--publication-track", "chinese"], expect_ok=True)
                state = mc.read_json(state_path)
                state.update(current_stage=stage, stage_visit_id=stage + "-1", stage_epoch=1)
                write(state_path, state)
                report = self.root / (stage + "-review.json")
                ledger = self.root / (stage + "-issues.json")
                gate = self.root / (stage + "-gate.json")
                legacy.dispatch(state_path, dispatch_id="review-fixture", role="reviewer", skill="paper-audit", skill_path=paper, instance="review-instance", outputs=[report, ledger])
                body = {"applicability": "not_applicable", "figure_inventory": [], "reason": "Synthetic no-figure fixture", "manuscript": {"version": "M00", **ref(self.source)}} if stage == "L7" else {"scope": "Synthetic quick re-review"}
                write(report, body)
                write(ledger, {"manuscript_version": "M00", "manuscript_sha256": mc.sha(self.source), "issues": []})
                legacy.register_artifact(state_path, "review-fixture", kind, report)
                legacy.register_artifact(state_path, "review-fixture", "master_issue_ledger", ledger)
                legacy.run(["issues", "--state", str(state_path), "--ledger", str(ledger)], expect_ok=True)
                legacy.dispatch(state_path, dispatch_id="gate-fixture", role="gate", skill="paper-audit", skill_path=paper, instance="fresh-gate-instance", outputs=[gate])
                write(gate, legacy.gate_report(state_path, gate_id=gate_id, decision="PASS", dispatch_id="gate-fixture", evidence=[report, ledger]))
                legacy.run(["gate", "--state", str(state_path), "--id", gate_id, "--decision", "PASS", "--report", str(gate), "--dispatch-id", "gate-fixture"], expect_ok=True)
                legacy.run(["transition", "--state", str(state_path), "--to", destination, "--reason", "Synthetic scoped integration test"], expect_ok=True)
                self.assertEqual(mc.read_json(state_path)["current_stage"], destination)

    def test_scope_authorization_survives_only_its_declared_scope(self):
        s = self.basic_state("L5")
        record = write(self.root / "author.txt", "User explicitly approved moving section 2")
        scope = write(self.root / "scope.json", {"project_id": "fixture", "scope_id": "move-section-2", "checkpoint": "STRUCTURAL_REWRITE",
                      "user_instruction": "Move section 2", "allowed_changes": ["Move section 2"], "valid_stages": ["L4", "L5"]})
        s["checkpoints"]["STRUCTURAL_REWRITE"] = {"decision": "CONFIRMED", "actor": "author", "record_path": str(record), "record_sha256": mc.sha(record),
                        "stage": "L4", "stage_visit_id": "L4-1", "manuscript_version": "M00", "authorization_scope": ref(scope)}
        self.assertTrue(ps.checkpoint_valid(s, "STRUCTURAL_REWRITE"))
        s["manuscript_version"] = "M02"
        self.assertTrue(ps.checkpoint_valid(s, "STRUCTURAL_REWRITE"))
        s["current_stage"] = "L11"
        self.assertFalse(ps.checkpoint_valid(s, "STRUCTURAL_REWRITE"))
        s["current_stage"] = "L5"
        write(scope, {"project_id": "other"})
        self.assertFalse(ps.checkpoint_valid(s, "STRUCTURAL_REWRITE"))

    def test_presentation_recovery_cannot_skip_scientific_evidence(self):
        self.assertIn("L7", ps.ALLOWED_TRANSITIONS["L11"])
        with self.assertRaises(ps.StateError):
            ps.validate_figure_recovery(self.basic_state("L11"), None)
        with self.assertRaises(ps.StateError):
            ps.validate_figure_recovery(self.basic_state("L11"), str(write(self.root / "unregistered.json", {})))
        self.assertIn("L4", ps.ALLOWED_TRANSITIONS["L7"])

    def test_presentation_recovery_cli_accepts_bound_evidence_and_rejects_drift(self):
        # Synthetic historical G3 fixture; tests recovery wiring, not scientific approval.
        state_path = self.root / "recovery-state.json"
        legacy.run(["init", "--state", str(state_path), "--project-id", "synthetic-only", "--source", str(self.source)], expect_ok=True)
        state = mc.read_json(state_path)
        freeze = self.root / "prior-g3.json"
        state.update(current_stage="L6", stage_visit_id="L6-1", stage_epoch=1)
        write(state_path, state)
        legacy.dispatch(state_path, dispatch_id="prior-g3", role="gate", skill="paper-audit", skill_path=legacy.installed_skill("paper-audit"),
                        instance="prior-g3-checker", outputs=[freeze])
        write(freeze, {"decision": "PASS", "boundary": "Synthetic historical fixture"})
        state = mc.read_json(state_path)
        d = state["dispatches"]["prior-g3"]
        state["gates"]["G3_SCIENCE_FREEZE"] = {"decision": "PASS", "report_path": str(freeze), "report_sha256": mc.sha(freeze),
            "checker": d["instance_id"], "checker_skill": d["skill"], "checker_skill_path": d["skill_path"], "checker_skill_sha256": d["skill_sha256"],
            "dispatch_id": "prior-g3", "input_path": str(self.source), "input_sha256": mc.sha(self.source),
            "stage": "L6", "stage_visit_id": "L6-1", "manuscript_version": "M00", "recorded_at": d["created_at"]}
        state.update(current_stage="L11", stage_visit_id="L11-2", stage_epoch=2)
        write(state_path, state)
        report, ledger = self.root / "recovery.json", self.root / "issues.json"
        legacy.dispatch(state_path, dispatch_id="recovery-review", role="reviewer", skill="paper-audit", skill_path=legacy.installed_skill("paper-audit"),
                        instance="independent-recovery", outputs=[report, ledger])
        body = {"kind": "figure_presentation_recovery", "manuscript": {"version": "M00", **ref(self.source)},
                "science_freeze": ref(freeze), "data_unchanged": True, "statistics_unchanged": True, "claims_unchanged": True}
        write(report, body)
        write(ledger, {"manuscript_version": "M00", "manuscript_sha256": mc.sha(self.source), "issues": []})
        legacy.register_artifact(state_path, "recovery-review", "audit_report", report)
        legacy.register_artifact(state_path, "recovery-review", "master_issue_ledger", ledger)
        legacy.run(["issues", "--state", str(state_path), "--ledger", str(ledger)], expect_ok=True)
        command = ["transition", "--state", str(state_path), "--to", "L7", "--reason", "Synthetic presentation-only recovery", "--recovery-record", str(report), "--dry-run"]
        legacy.run(command, expect_ok=True)
        loaded = ps.read_state(state_path)
        body["claims_unchanged"] = False
        write(report, body)
        for artifact in loaded["artifacts"]:
            if artifact["path"] == str(report):
                artifact["sha256"] = mc.sha(report)
        with self.assertRaises(ps.StateError):
            ps.validate_figure_recovery(loaded, str(report))
        write(report, {**body, "claims_unchanged": True})
        write(freeze, {"decision": "PASS", "boundary": "Changed historical evidence"})
        legacy.run(command, expect_ok=False)

    def test_local_coordinator_and_persistent_roots(self):
        ps.ensure_stage_skill_role("L0", "manuscript-refinement-pipeline", "producer")
        path, _, _ = ps.selected_dependency_identity("manuscript-refinement-pipeline")
        self.assertEqual(path, mc.ROOT / "SKILL.md")
        state = self.root / "state.json"
        extra = self.root / "extra-skills"
        command = [sys.executable, "-B", str(mc.ROOT / "scripts/pipeline_state.py"), "init", "--state", str(state), "--project-id", "test", "--source", str(self.source),
                   "--dependency-root", str(extra), "--source-language", "en", "--target-language", "en"]
        completed = subprocess.run(command, capture_output=True, text=True)
        self.assertEqual(completed.returncode, 0, completed.stderr)
        loaded = ps.read_state(state)
        self.assertEqual(loaded["dependency_roots"], [str(extra)])
        self.assertEqual(loaded["source_language"], "en")
        new_output = self.root / "inventory.json"
        legacy.dispatch(state, dispatch_id="local-intake", role="producer", skill="manuscript-refinement-pipeline", skill_path=path,
                        instance="coordinator-intake", outputs=[new_output])
        write(new_output, {"scope": "Synthetic intake only"})
        legacy.register_artifact(state, "local-intake", "project_manifest", new_output)
        with patch.dict("os.environ", {"CODEX_HOME": str(self.root / "custom-codex")}):
            self.assertEqual(deps.default_roots()[0], self.root / "custom-codex" / "skills")
        ps.configure_dependency_roots([])

    def test_full_dispatch_supporting_file_binding(self):
        p = write(self.root / "used-rule.md", "Original")
        dispatch = {"instruction_bindings": [ref(p)]}
        ps.verify_instruction_bindings(dispatch)
        write(p, "Changed")
        with self.assertRaises(ps.StateError):
            ps.verify_instruction_bindings(dispatch)


if __name__ == "__main__":
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(Modules)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    print(f"Synthetic evidence intentionally retained: {RUN}")
    raise SystemExit(0 if result.wasSuccessful() else 1)
