import unittest

from bundles import collect, compile_plan, fixed_plan


class BundleTests(unittest.TestCase):
    def test_domain_and_receipts(self):
        for worlds in ([set()], [{"a"}], [set(), {"a"}, {"a", "b"}],
                       [set(), {"a", "b"}, {"a", "c"}, {"b", "c"}]):
            plan = compile_plan(iter(worlds))
            schedule = fixed_plan(iter(worlds))
            self.assertLessEqual(plan.depth, len(schedule))
            for live in worlds:
                def probe(paths):
                    return {p: p.upper() for p in paths} if paths <= live else None

                self.assertEqual(collect(plan, probe), {p: p.upper() for p in live})
                got = set().union(*(q for q in schedule if q <= live))
                self.assertEqual(got, live)

    def test_adaptive_gap(self):
        worlds = [set("a"), set("b"), set("abc")]
        self.assertEqual(compile_plan(worlds).depth, 2)
        self.assertEqual(len(fixed_plan(worlds)), 3)
        self.assertEqual(len(fixed_plan(worlds * 2)), 3)

    def test_guards(self):
        full = set(range(6))
        guarded = [full, set(), full - {0, 2}, full - {1, 2},
                   full - {3, 5}, full - {4, 5}]
        for moves, want in (([], (3, 4)), ([full - {0, 1}], (4, 5))):
            worlds = guarded + moves
            self.assertEqual((compile_plan(worlds).depth, len(fixed_plan(worlds))), want)

    def test_invalid_and_stop(self):
        def stop():
            raise RuntimeError("budget")

        for compiler in (fixed_plan, compile_plan):
            with self.assertRaises(ValueError):
                compiler([])
            with self.assertRaises(RuntimeError):
                compiler([{"a"}, {"b"}], charge=stop)
        for answer in (None, {}, {"b": 2}):
            with self.assertRaises(ValueError):
                collect(compile_plan([{"a"}]), lambda _: answer)
