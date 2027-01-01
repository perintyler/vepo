"""Independent tiny checks of the product proof and its failure modes."""

from itertools import product
import unittest

from attached_rules import TRUE
from call_inventory import implications
from order_blocks import Work
from retention_proof import Certificate, check_product, conflict_groups, cost, objective


def toy():
    chunks = [("src", 0, TRUE, 1, 2, 1), ("src", 1, TRUE, 2, 5, 2)]
    doc = dict(reference="0x0", requests=[0, 1],
               blocks=[[[0, 0, 0, [1]]], [[1, 0, 0, [2]]]],
               conflicts=[[[0], [0]], [[1], [1]]])
    return chunks, doc


def verify(doc, clauses=()):
    return Certificate(doc, {1, 2}, list(clauses), toy()[0], 10, Work())


class CallerTests(unittest.TestCase):
    def test_all_subsets(self):
        chunks, doc = toy()
        index = verify(doc)
        for pair in product((False, True), repeat=2):
            selected = {i for i, take in enumerate(pair) if take}
            models = [{1: a, 2: b} for a, b in product((False, True), repeat=2)]
            exact = min(cost(chunks, 10, m) for m in models if all(m[j+1] for j in selected))
            score, x = index.model(selected)
            self.assertEqual(score, exact)
            self.assertEqual((x[1], x[2]), pair)
        with self.assertRaises(ValueError):
            index.query([2])

    def test_cross_block_clause(self):
        with self.assertRaises(ValueError):
            verify(toy()[1], [(-1, -2)])

    def test_shared_penalty(self):
        chunks, doc = toy()
        prefs = objective(chunks, 10)[1]
        demands = {0: [(1,)], 1: [(2,)]}
        with self.assertRaises(ValueError):
            conflict_groups([[[0], [0]], [[1], [0]]], [(-2, 1)], prefs,
                            demands, [{0}, {1}], Work())

    def test_joint_cost(self):
        with self.assertRaises(ValueError):
            check_product({1: False, 2: False}, [{0, 2}, {0, 4}], [], {},
                          [{0}, {1}], [("p", 0, 1, 2, 1, 3)], 10)

    def test_tampering(self):
        for name, value in [
            ("reference", "0x4"), ("conflicts", [[[0], [1]], [[1], [1]]]),
            ("conflicts", [[[1], [1]]]), ("conflicts", [[[], [-1]]]),
            ("blocks", [[[0, 0, 1, [1]]], [[1, 0, 0, [2]]]]),
            ("blocks", [[[0, 0, 0, []]], [[1, 0, 0, [2]]]]),
            ("blocks", [[[0, 0, 0, [1]]], [[0, 0, 0, [2]]]]),
        ]:
            with self.subTest(name=name, value=value), self.assertRaises(ValueError):
                verify(toy()[1] | {name: value})

    def test_ignored_request_must_hold(self):
        doc = toy()[1]
        doc["blocks"].pop()
        doc["conflicts"].pop()
        with self.assertRaises(ValueError):
            verify(doc)

    def test_common_provider_reach(self):
        chunks = [("a", 0, TRUE, 1), ("b", 0, 2, 3), ("b", 1, 2, 4)]
        self.assertEqual(list(implications(chunks, 0, [1, 2])), [(-1, 2), (-1, 3, 4)])
        chunks[2] = ("b", 1, 5, 4)
        with self.assertRaises(ValueError):
            list(implications(chunks, 0, [1, 2]))


if __name__ == "__main__":
    unittest.main()
