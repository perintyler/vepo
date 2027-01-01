from itertools import combinations
import unittest

from feedback import Feedback


class FeedbackTest(unittest.TestCase):
    def test_roundtrip(self):
        for args in [(8, 2, 4, 2), (8, 2, 2, 1), (8, 2, 8, 1)]:
            enc, dec = Feedback(*args, max_work=1000), Feedback(*args, max_work=1000)
            for j in range(args[1]+1):
                for missing in combinations(range(args[0]), j):
                    output = dec.decode(enc.encode(missing))
                    self.assertTrue(set(missing) <= output)
                    self.assertLessEqual(len(output), args[2])

    def test_book(self):
        f = Feedback(5, 2, 3, 2)
        for missing in combinations(range(5), 2):
            self.assertTrue(set(missing) <= f.decode(f.encode(missing)))
        self.assertTrue(f.books)

    def test_errors(self):
        with self.assertRaises(ValueError):
            Feedback(4, 3, 2, 1)
        f = Feedback(6, 1, 3, 1)
        for bad in [[1, 2], [-1], [6]]:
            with self.assertRaises(ValueError):
                f.encode(bad)
        word = f.encode([1])
        for bad in [word+"0", word[:-1], "a"]:
            with self.assertRaises(ValueError):
                f.decode(bad)
