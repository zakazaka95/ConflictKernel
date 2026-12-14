"""Focused controlled-output tests; no native GenVM, network or model benchmark."""
import copy
import importlib.util
import json
from pathlib import Path
import sys
import types
import unittest


class UserError(Exception): pass
class Return:
    def __init__(self, calldata): self.calldata = calldata


def load():
    runtime = types.SimpleNamespace(output=None, second=None, mutate=None, phase=0, prompts=[])
    gl = types.ModuleType("genlayer")
    gl.contract = types.SimpleNamespace(Contract=object)
    gl.storage = types.SimpleNamespace(TreeMap=dict)
    gl.public = types.SimpleNamespace(write=lambda f: f, view=lambda f: f)
    gl.message = types.SimpleNamespace(sender_address="0x" + "1" * 40)
    def prompt(value, response_format):
        assert response_format == "json"
        runtime.prompts.append(value)
        return copy.deepcopy(runtime.second if runtime.phase and runtime.second is not None else runtime.output)
    def run(leader, validator):
        runtime.phase = 0
        value = leader()
        if runtime.mutate:
            value = runtime.mutate(copy.deepcopy(value))
        runtime.phase = 1
        if not validator(Return(value)):
            raise AssertionError("Independent receipt disagreement")
        return value
    gl.nondet = types.SimpleNamespace(exec_prompt=prompt)
    gl.vm = types.SimpleNamespace(UserError=UserError, Return=Return, run_nondet_default=run)
    ty = types.ModuleType("genlayer.types"); ty.u64 = int; ty.__all__ = ["u64"]
    previous = {k: sys.modules.get(k) for k in ["genlayer", "genlayer.types"]}
    sys.modules.update({"genlayer": gl, "genlayer.types": ty})
    try:
        spec = importlib.util.spec_from_file_location("ConflictKernel", Path(__file__).with_name("ConflictKernel.py"))
        module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
    finally:
        for k, v in previous.items():
            if v is None: sys.modules.pop(k, None)
            else: sys.modules[k] = v
    contract = module.ConflictKernel(); contract.cases = {}; contract.attempts = {}
    return module, contract, runtime, gl


class ConflictKernelTests(unittest.TestCase):
    def setUp(self):
        self.m, self.c, self.r, self.gl = load()
        self.requirements = [{"name": "AB", "text": "A must precede B."},
                             {"name": "BC", "text": "B must precede C."},
                             {"name": "CA", "text": "C must precede A."}]
        self.r.output = {"scope": "COMPLETE", "labels": ["SAT"] * 7 + ["UNSAT"]}

    def open(self, requirements=None, context="A, B and C are technical stages with strict integer start orders."):
        return self.c.open_case("Synthetic scheduler repair", context, json.dumps(requirements or self.requirements, ensure_ascii=False))

    def assess(self, case_id=0):
        return self.c.assess(case_id, self.c.get_case(case_id)["case_hash"])

    def test_higher_order_conflict_and_selected_repair(self):
        self.open(); result = self.assess()
        self.assertEqual(result["decision"], "CERTIFIED")
        self.assertEqual(result["analysis"]["minimal_unsat_masks"], [7])
        self.assertEqual(result["analysis"]["optimal_removal_masks"], [1, 2, 4])
        item = self.c.get_case(0)
        selected = self.c.select_repair(0, item["receipt_hash"], 4)
        resolution = self.c.get_resolution(0)
        self.assertEqual(resolution["certificate_hash"], selected)
        self.assertEqual(resolution["certificate"]["retained_mask"], 3)
        self.assertEqual([r["name"] for r in resolution["certificate"]["retained_requirements"]], ["AB", "BC"])
        self.assertEqual(self.c.get_case(0)["status"], "RESOLVED")
        self.assertEqual(len(self.r.prompts), 2)

    def test_kernels_and_repairs_match_proper_subset_reference(self):
        labels = ["UNSAT" if mask & 3 == 3 or mask & 12 == 12 else "SAT" for mask in range(16)]
        actual = self.m.analyze(labels, 4)
        reference = [mask for mask in range(1, 16) if labels[mask] == "UNSAT" and not any(
            smaller != mask and smaller & mask == smaller and labels[smaller] == "UNSAT" for smaller in range(16))]
        self.assertEqual(actual["minimal_unsat_masks"], reference)
        self.assertEqual(reference, [3, 12])
        self.assertEqual(actual["minimum_removed"], 2)
        self.assertEqual(actual["optimal_removal_masks"], [5, 6, 9, 10])
        clean = self.m.analyze(["SAT"] * 8, 3)
        self.assertEqual(clean["minimal_unsat_masks"], [])
        self.assertEqual(clean["optimal_removal_masks"], [0])

    def test_incoherent_table_cannot_resolve(self):
        self.open(); self.r.output["labels"] = ["SAT", "UNSAT", "SAT", "SAT", "SAT", "SAT", "SAT", "SAT"]
        result = self.assess()
        self.assertEqual(result["decision"], "INCOHERENT")
        self.assertEqual(result["analysis"]["witness"], {"kind": "UNSAT_NOT_UPWARD_CLOSED", "subset": 1, "superset": 3})
        with self.assertRaises(UserError): self.c.select_repair(0, self.c.get_case(0)["receipt_hash"], 0)

    def test_unknown_and_malformed_declines_are_bounded(self):
        self.open(); self.r.output = {"scope": "UNCERTAIN", "labels": ["SAT"] * 8}
        self.assertEqual(self.assess()["decision"], "UNRESOLVED")
        self.r.output = {"scope": "COMPLETE", "labels": ["SAT"]}
        self.assess(); item = self.c.get_case(0)
        self.assertEqual(item["status"], "UNRESOLVED_FINAL")
        self.assertIsNone(self.c.get_attempt(0, 1)["table"])
        with self.assertRaises(UserError): self.assess()
        with self.assertRaises(UserError): self.c.select_repair(0, item["receipt_hash"], 0)

    def test_owner_hash_and_nonoptimal_removal_guards(self):
        self.open(); self.gl.message.sender_address = "0x" + "2" * 40
        with self.assertRaises(UserError): self.assess()
        with self.assertRaises(UserError): self.c.cancel(0)
        self.gl.message.sender_address = "0x" + "1" * 40
        with self.assertRaises(UserError): self.c.assess(0, "0" * 64)
        self.assess(); item = self.c.get_case(0)
        with self.assertRaises(UserError): self.c.select_repair(0, "f" * 64, 1)
        with self.assertRaises(UserError): self.c.select_repair(0, item["receipt_hash"], 7)
        with self.assertRaises(UserError): self.c.select_repair(0, item["receipt_hash"], True)

    def test_full_receipt_and_semantic_disagreement_write_nothing(self):
        self.open()
        self.r.mutate = lambda value: {**value, "analysis": {**value["analysis"], "optimal_removal_masks": [0]}}
        with self.assertRaises(AssertionError): self.assess()
        self.assertEqual(self.c.get_case(0)["attempts"], 0)
        self.r.mutate = None; self.r.second = {"scope": "COMPLETE", "labels": ["SAT"] * 8}
        with self.assertRaises(AssertionError): self.assess()
        self.assertEqual(self.c.get_case(0)["attempts"], 0)

    def test_once_cancellation_and_cross_case_receipt_binding(self):
        self.open(); self.assess(); first = self.c.get_case(0)
        self.c.select_repair(0, first["receipt_hash"], 1)
        with self.assertRaises(UserError): self.c.select_repair(0, first["receipt_hash"], 2)
        self.open()
        with self.assertRaises(UserError): self.c.assess(1, first["case_hash"])
        self.assess(1)
        with self.assertRaises(UserError): self.c.select_repair(1, first["receipt_hash"], 1)
        self.c.cancel(1)
        with self.assertRaises(UserError): self.c.select_repair(1, self.c.get_case(1)["receipt_hash"], 1)

    def test_maximum_inputs_are_fully_inspected(self):
        requirements = [{"name": str(i) + "n" * 59, "text": "🌐" * 688 + "END-SOURCE-" + str(i)} for i in range(5)]
        self.assertTrue(all(len(v["text"]) == 700 for v in requirements))
        self.open(requirements, "🌐" * 1000)
        self.r.output = {"scope": "COMPLETE", "labels": ["SAT"] * 32}
        result = self.assess(); prompt = self.r.prompts[0]
        for i in range(5): self.assertIn("END-SOURCE-" + str(i), prompt)
        self.assertEqual(result["inspected_bytes"], len(prompt.encode("utf-8")))
        self.assertEqual(result["prompt_hash"], self.m.digest(prompt))
        self.assertLessEqual(result["inspected_bytes"], self.m.MAX_PROMPT_BYTES)
        self.assertFalse(result["truncated"])


if __name__ == "__main__": unittest.main()
