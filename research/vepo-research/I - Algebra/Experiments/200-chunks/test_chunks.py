import unittest

from chunks import Recognizer, plan, summary


class Chunks(unittest.TestCase):
    def test_merge_failure(self):
        d = (1, 2, 7)
        self.assertEqual(summary(d, 3, 1), summary(d, 3, 2))
        self.assertNotEqual(summary(d, 3, 1), summary(d, 3, 3))
        z = Recognizer(d, ((0, 1), 2))
        self.assertEqual(z.sizes, [2, 2, 2, 2, 1])
        self.assertFalse(z.accepts(5))
        self.assertTrue(z.accepts(7))

    def test_isolated(self):
        z = Recognizer((1, 2, 4), plan(range(3)))
        self.assertEqual(z.sizes, [1]*5)
        self.assertTrue(all(z.accepts(i) for i in range(8)))

    def test_invalid(self):
        self.assertRaises(ValueError, Recognizer, (1, 3), (0, 0))
        self.assertRaises(ValueError, Recognizer, (1, 3), 0)
        self.assertRaises(OverflowError, Recognizer, (1, 3), (1, 0), 2)
