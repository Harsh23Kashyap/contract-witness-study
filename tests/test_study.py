import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from contracts import TASKS, expression
from run_study import checks
from validate import evaluate


class ContractTests(unittest.TestCase):
    def test_shared_domain_check_cannot_certify_narrowed_input(self):
        task = next(t for t in TASKS if t.id == "maximum")
        state, probes = checks(task, "x == 0", task.post)
        self.assertEqual(state, "changed")
        self.assertEqual(probes["domain_loss"]["status"], "sat")
        self.assertEqual(probes["extra_behavior"]["status"], "unsat")
        self.assertEqual(probes["missing_behavior"]["status"], "unsat")

    def test_false_postcondition_is_not_a_faithful_contract(self):
        task = TASKS[0]
        state, probes = checks(task, task.pre, "False")
        self.assertEqual(state, "changed")
        self.assertEqual(probes["outputless_input"]["status"], "sat")

    def test_equivalent_syntax_is_not_a_semantic_change(self):
        task = TASKS[0]
        state, _ = checks(task, "True", f"not(not({task.post})) and True")
        self.assertEqual(state, "equivalent")

    def test_unbounded_solver_finds_outside_small_enumeration(self):
        task = next(t for t in TASKS if t.id == "sum-difference")
        state, probes = checks(task, task.pre, task.post + " and x <= 1000")
        self.assertEqual(state, "changed")
        self.assertGreater(probes["missing_behavior"]["witness"]["x"], 1000)

    def test_negative_remainder_matches_integer_semantics(self):
        self.assertEqual(evaluate("x % 3", {"x": -1}), 2)
        self.assertEqual(expression("x % 3", {"x": -1}), 2)

    def test_expression_language_rejects_calls_and_attributes(self):
        for source in ["f(x)", "x.y", "[x for x in y]"]:
            with self.assertRaises(ValueError):
                expression(source, {"x": 1})


if __name__ == "__main__":
    unittest.main()
