import unittest
from fractions import Fraction
from itertools import permutations, product
from unittest.mock import patch

from visibility import execute, schedule, syntax


PANEL = ("a.py", "b.py", "c.py", "d.py")
ID = "a" * 64


class VisibilityTests(unittest.TestCase):
    def test_planner(self):
        sites = tuple("abcd")
        ordered = tuple(permutations(sites, 2))
        for t in range(10):
            edges = {e: w for i, e in enumerate(ordered) if (w := (i*i + t*i + 1) % 7)}
            for cap in range(1, 5):
                plan = schedule(sites, edges, waves=cap)
                self.assertEqual(len(plan.waves), cap)
                idx = {s: j for j, group in enumerate(plan.waves) for s in group}
                self.assertEqual(sorted(idx), list(sites))
                self.assertEqual(set(plan.disclosures), {(a, b) for a, b in edges if idx[a] < idx[b]})
                optimum = 0
                for assignment in product(range(cap), repeat=4):
                    order = dict(zip(sites, assignment))
                    optimum = max(optimum, sum(w for (a, b), w in edges.items()
                                               if order[a] < order[b]))
                self.assertEqual(plan.value, optimum)

    def test_bind_and_reveal(self):
        events = []
        plan = schedule(["a", "b", "c"], {("a", "c"): 5, ("b", "c"): 4,
                                         ("c", "a"): 3}, waves=2)

        def bind(site, masks):
            events.append(site)
            self.assertEqual(masks, {"a": PANEL[1:3], "b": PANEL[1:3]} if site == "c" else {})
            return site * 64

        def draw(m):
            events.append(m)
            return 0

        def inspect(delta, batch):
            events.append(delta[0] + "!")
            return {name: name == "b.py" for name in batch}

        results = execute(plan, PANEL, bind, inspect, error=Fraction(2, 3), draw=draw)
        self.assertEqual(events, [4, "a", "b", 3, 2, "a!", 3, 2, "b!", "c", 3, 2, "c!"])
        for site, (delta, receipt) in results.items():
            self.assertEqual(delta, site * 64)
            self.assertEqual(receipt.unchecked, {"a.py", "d.py"})
            self.assertEqual(receipt.faults, {"b.py"})

    def test_adaptive_doubles(self):
        plan = schedule(["a", "b"], {("a", "b"): 1}, waves=2)
        failed = any_failed = 0
        for draws in product(range(4), range(3), range(2), range(3), range(2)):
            stream = iter(draws)
            states = {}

            def bind(site, prior):
                states[site] = set(prior["a"]) if prior else set(PANEL[:2])
                return site * 64

            def inspect(delta, batch):
                return {path: path in states[delta[0]] for path in batch}

            results = execute(plan, PANEL, bind, inspect, error=1, draw=lambda m: next(stream))
            errors = [receipt.faults != states[s] for s, (_, receipt) in results.items()]
            failed += all(errors)
            any_failed += any(errors)
        self.assertEqual(failed, 64)
        self.assertEqual(any_failed, 128)

    def test_default_and_low_cap(self):
        plan = schedule(["a"], {}, waves=2)
        for options in ({}, {"error": Fraction(1, 2)}):
            result = execute(plan, PANEL, lambda *a: ID, lambda d, b: dict.fromkeys(b, False),
                             draw=lambda m: self.fail("unexpected draw"), **options)
            self.assertEqual(result["a"][1].batches, (PANEL,))
            self.assertFalse(result["a"][1].unchecked)

    def test_refusal(self):
        plan = schedule(["a"], {}, waves=1)
        for edge in (("a", "a"), ("b", "a")):
            with self.assertRaises(ValueError):
                schedule(["a"], {edge: 1}, waves=1)
        for bad in (PANEL[:3], ("a",) * 4):
            with self.assertRaises(ValueError):
                execute(plan, bad, lambda *a: ID)
        with self.assertRaises(ValueError):
            execute(plan, PANEL, lambda *a: "main")
        with self.assertRaises(ValueError):
            execute(plan, PANEL, lambda *a: ID, lambda *a: {})
        with self.assertRaises(ValueError):
            execute(plan, PANEL, lambda *a: ID, draw=lambda m: m, error=1)
        with patch("visibility.subprocess.run") as launch:
            for path in ("../x.py", "--bad.py", "/x.py", "*.py", "a.rs"):
                with self.assertRaises(ValueError):
                    syntax(ID, (path,))
            launch.assert_not_called()
