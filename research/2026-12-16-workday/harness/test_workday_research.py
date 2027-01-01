"""Small tests for the research harnesses. No resource provisioning."""
import unittest

import interaction_bench as graph
import workday_bench as day


class WorkdayTest(unittest.TestCase):
    def test_same_owner_and_rotation(self):
        prime, visits = day.schedule(16, 32)
        self.assertEqual(prime, list(range(16)))
        self.assertEqual(visits[:8], [0, 1, 0, 1, 2, 3, 2, 3])
        self.assertEqual(set(prime), set(visits))
        self.assertEqual(day.schedule(1, 3), ([0], [0, 0, 0]))
        with self.assertRaises(ValueError):
            day.schedule(3, 3)

    def test_wrong_task(self):
        with self.assertRaises(ValueError):
            day.verify(b"task 1", b"task 2")


class InteractionTest(unittest.TestCase):
    def test_compatible_and_conflicting_same_file(self):
        merged = graph.combine("immutable", "version_only")
        self.assertIn("MappingProxyType", merged["config"])
        self.assertIn("int('1')", merged["config"])
        self.assertEqual(merged, graph.combine("version_only", "immutable"))
        self.assertIsNone(graph.combine("immutable", "alternative"))

    def test_disjoint_files(self):
        base = {"p": "def load(): return 0", "q": "", "r": ""}
        a = graph.change(base, dict(base, p="def load(): return 1"))
        b = graph.change(base, dict(base, q="from p import load as f\nf()"))
        c = graph.change(base, dict(base, r="from p import other\nother()"))
        self.assertEqual(graph.signals(a, b), dict(files=False, names=False, imports=True, bindings=True))
        self.assertFalse(graph.signals(a, c)["bindings"])

    def test_only_stable_combined_failures_count(self):
        ok = dict(status="pass", tests=3)
        fail = dict(status="fail", tests=3)
        unknown = dict(status="unknown", tests=0)
        first = [[ok, ok]] * 3
        self.assertEqual(graph.classify(first + [[fail, fail]]), "interaction")
        for last in ([unknown, unknown], [ok, fail], [dict(fail, tests=1)] * 2):
            self.assertEqual(graph.classify(first + [last]), "unknown")
        self.assertEqual(graph.classify([[fail, fail]] + first), "preexisting")


if __name__ == "__main__":
    unittest.main()
