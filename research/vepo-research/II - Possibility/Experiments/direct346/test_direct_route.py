import unittest

from direct_route import library, mask_table, packed, project, splice, verify_route
from order_blocks import Work
from splice_proof import discover, files


class TestDirect(unittest.TestCase):
    def test_critical_interval(self):
        variables = set(range(1, 11))
        labels = {i: {i} for i in variables}
        # If bit 1 stays on, the other nine bits must move simultaneously.
        clauses = [(-i, -1, (i-1) % 9 + 2) for i in range(2, 11)]
        with self.assertRaisesRegex(ValueError, "certify"):
            discover(labels, clauses, Work())
        changed, rows = project(set(), variables, clauses)
        self.assertIsNone(packed(changed, rows, labels))
        verify_route(changed, rows, [{i} for i in range(2, 11)] + [{1}], labels)

    def test_simultaneous_steps(self):
        labels = {v: {v} for v in range(1, 13)}
        clauses = [(-i, i+1) for i in range(1, 13, 2)]
        clauses += [(-i-1, i) for i in range(1, 13, 2)]
        tests = discover(labels, clauses, Work())
        self.assertTrue(tests)
        table = library(labels, labels, tests)
        masks = mask_table(labels, table)
        models = [{i for i in labels if m >> ((i-1)//2) & 1} for m in range(64)]
        for start in models:
            for end in models:
                changed, active = project(start, end, clauses)
                path = splice(changed, active, labels, table, masks, Work())
                verify_route(changed, active, path, labels)
                current = start
                for batch in path:
                    self.assertLessEqual(files(batch, labels), 8)
                    current = current ^ batch
                    self.assertIn(current, models)
                self.assertEqual(current, end)

    def test_route_mutations(self):
        labels = {1: {1, 2}, 2: {2}}
        changed, active = project({1}, {2}, [(1, 2)])
        verify_route(changed, active, [{1, 2}], labels)
        verify_route(changed, active, [{2}, {1}], labels)
        for steps in ([{1}, {2}], [{2}], [{2}, {1, 2}], [set(), {2}, {1}]):
            with self.assertRaises(ValueError):
                verify_route(changed, active, steps, labels)
        labels[1] = set(range(10))
        with self.assertRaises(ValueError):
            verify_route(changed, active, [{1, 2}], labels)


if __name__ == "__main__":
    unittest.main()
