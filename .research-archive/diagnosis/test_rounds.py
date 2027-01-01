from unittest import TestCase

from rounds import step


class RoundTests(TestCase):
    def setUp(self):
        self.edges = {"one": ["a", "b"], "two": ["b", "c"], "three": ["b", "d", "e"]}
        self.args = ["a" * 64, "b" * 64, self.edges]
        self.start = step(*self.args, [])

    def record(self, name, result):
        return dict(probe=name, result=result, binding=self.start["binding"])

    def test_hit_retires_only_incident_edges(self):
        self.assertEqual(self.start["next_probe"], "b")
        records = [self.record("a", "hit"), self.record("b", "unknown")]
        for strategy in ("degree", "exact"):
            r = step(*self.args, records, strategy)
            self.assertEqual(r["pending"], {"two": ["c"], "three": ["d", "e"]})
            self.assertEqual(r["witnessed"], {"one": ["a"]})

    def test_no_witness_is_unresolved(self):
        for result in ("miss", "unknown"):
            records = [self.record(k, result) for k in "abcde"]
            r = step(*self.args, records)
            self.assertIsNone(r["next_probe"])
            self.assertEqual(r["unresolved"], ["one", "three", "two"])

    def test_stale_and_duplicate_records(self):
        row = self.record("a", "hit")
        for i, changed in enumerate(("c" * 64, "c" * 64, {"one": ["a"]})):
            args = self.args.copy()
            args[i] = changed
            with self.assertRaises(ValueError):
                step(*args, [row])
        for records in ([row, row], [self.record("f", "miss")], [self.record("a", "yes")]):
            with self.assertRaises(ValueError):
                step(*self.args, records)

    def test_size_guard_and_invalid_edges(self):
        edges = {"large": list("abcdefghijklmnop")}
        with self.assertRaises(ValueError):
            step(*self.args[:2], edges, [], "exact")
        self.assertEqual(step(*self.args[:2], edges, [])["next_probe"], "a")
        for bad in ([], [""], ["a", "a"], [None]):
            with self.assertRaises(ValueError):
                step(*self.args[:2], {"x": bad}, [])
