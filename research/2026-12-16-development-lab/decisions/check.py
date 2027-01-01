"""Small functional checks, including constructed edits to the decision."""
import json
import unittest
from preview import CASES, HERE, gate, preview


class Replay(unittest.TestCase):
    def setUp(self):
        self.policy = json.loads((HERE / "decision.json").read_text())
        self.rules = self.policy["edit"]

    def test_scope_against_source_examples(self):
        report = dict(preview(self.policy))
        readme = report["Any staged changes stop release"]
        self.assertEqual(readme["replace"], ["rename"])
        self.assertIn("ignored", readme["keep"])
        self.assertEqual(report["Refuse after git mv"]["replace"], ["rename"])
        self.assertEqual(report["Protect partial staging"]["keep"], ["partial", "partial-off"])
        self.assertEqual(report["Block on index lock"]["keep"], ["locked"])
        self.assertEqual(gate(self.rules, CASES["locked-explicit"]), "block")
        self.assertEqual(report["Refuse or quarantine loss of staged-only bytes"]["ask"], ["explicit"])

    def test_unchanged_rule(self):
        self.policy["edit"] = self.policy["old"]
        for _, groups in preview(self.policy):
            self.assertFalse(groups["replace"] or groups["ask"])

    def test_missing_and_conflicting_coverage(self):
        verified = self.rules.pop()
        for additions in ([], [verified, dict(verified, gate="block")]):
            self.rules.extend(additions)
            report = dict(preview(self.policy))
            self.assertEqual(report["Any staged changes stop release"]["ask"], ["rename"])
            self.assertEqual(report["Refuse after git mv"]["ask"], ["rename"])

    def test_counterexample_disk_match_alone(self):
        # Weaken the edit. Its false prediction contradicts slot_index.rs:363-368.
        for rule in self.rules:
            if rule["when"].get("capture") == "omitted":
                rule["gate"] = "pass"
        self.assertIn("ignored", dict(preview(self.policy))["Any staged changes stop release"]["replace"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
