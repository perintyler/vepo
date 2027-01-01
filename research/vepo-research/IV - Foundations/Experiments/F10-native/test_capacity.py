"""Planner and receipt controls. No native calls or store required."""
import copy
import unittest
from unittest.mock import patch
from subprocess import CompletedProcess

from capacity import choose, diagnose, plans
from portfolio import Refused, Session, decode, named_cover


class PlannerTest(unittest.TestCase):
    def test_deadline(self):
        legal = [m for m in range(64) if not (m & 7 and m & 56)]
        self.assertEqual(named_cover(legal, 63), (7, 56))
        self.assertNotIn(63, plans(legal, (3,)))
        self.assertNotIn(63, plans(legal, (1, 1)))
        for widths in [(4,), (1, 1, 1)]:
            pool, score, waves = choose(plans(legal, widths), list(range(1, 7)))
            self.assertEqual((pool, score), (63, 21))
            for bad in [0, 1, 2, 4, 8, 16, 32]:
                def observe(tests):
                    self.assertTrue(set(tests) <= set(legal))
                    return [int(bool(m & bad)) for m in tests]
                self.assertEqual(diagnose(waves, observe), bad)

    def test_reject(self):
        with self.assertRaises(ValueError):
            plans([0, 3], [1])
        for tape in ([], [None], [2], [False], [1, 0]):
            with self.assertRaises(ValueError):
                diagnose(((1,),), lambda _: tape)
        with self.assertRaises(ValueError):
            diagnose(((3,),), lambda _: [1])


class ReceiptTest(unittest.TestCase):
    def setUp(self):
        self.delta = "a" * 64
        self.expected = {"a.py": ("x=1", False), "b.py": ("y=2", False)}
        self.doc = {"tool": "tree-sitter", "results": [{
            "delta_id": self.delta, "draft": None, "status": "clean",
            "files": [{"path": p, "issue": None, "executable": False,
                       "digest": "f" * 64, "language": "Python"} for p in self.expected]
        }]}

    def test_receipt(self):
        self.assertEqual(decode(self.doc, 0, self.delta, self.expected), {"a.py": 0, "b.py": 0})
        for mutate in [
            lambda r: r.update(delta_id="b" * 64),
            lambda r: r.update(draft="local"),
            lambda r: r.update(status="unavailable"),
            lambda r: r["files"].pop(),
            lambda r: r["files"][1].update(path="a.py"),
            lambda r: r["files"][0].update(executable=True),
            lambda r: r["files"][0].update(issue={}),
            lambda r: r["files"][0].update(language="Rust"),
            lambda r: r["files"][0].pop("digest"),
        ]:
            doc = copy.deepcopy(self.doc)
            mutate(doc["results"][0])
            with self.assertRaises(Refused):
                decode(doc, 0, self.delta, self.expected)
        with self.assertRaises(Refused):
            decode(self.doc, 1, self.delta, self.expected)

    def test_dispatch(self):
        # The current directory exists. No real store or native calls.
        with patch("portfolio.Path.is_dir", return_value=True), patch.object(
                Session, "_read", return_value=("x=1", False)) as read:
            session = Session(".", [(self.delta, "a.py")], [0, 1])
            read.return_value = ("x=1", True)
            with self.assertRaisesRegex(Refused, "changed"):
                session.named(1)
            read.return_value = ("x=1", False)
            for raw in (b"", b"{", b"null", b"[]"):
                with patch("portfolio.subprocess.run", return_value=CompletedProcess([], 0, raw)):
                    with self.assertRaises(Refused):
                        session.named(1)
            self.assertEqual(session.counts["file_requests"], 4)
            self.assertEqual(session.counts["bound_targets"], 0)
            self.assertEqual(session.trace, [])


if __name__ == "__main__":
    unittest.main()
