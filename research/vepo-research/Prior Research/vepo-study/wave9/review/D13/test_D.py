import unittest
from D import explain


class DTests(unittest.TestCase):
    def test_repairs_and_failing_transition(self):
        # At mask 11, scope (0, 1) indexes 3 (F); removing either bit is U.
        self.assertEqual(explain(2, [((0,), 3, -2), ((0, 1), 5, 7)],
                                 [((0, 1), "PUUF")], 3),
                         ("F", 8, 5, (("U", 3, -2), ("U", 5, 7))))

    def test_empty_scopes_duplicates_and_unselected(self):
        self.assertEqual(explain(3, [((), 9, 4), ((0, 1), 2, -3), ((0, 1), 2, -3)],
                                 [((), "U"), ((2,), "P")], 1),
                         ("U", 4, -6, (("U", 4, -6), None, None)))


if __name__ == "__main__":
    unittest.main()
