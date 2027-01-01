from unittest import TestCase

from returning import separated
from unseen import Delegate, certify


class Unseen(TestCase):
    def test_separate(self):
        d, a = separated()
        self.assertEqual(certify(d, a, range(6))[0, 3, 5][0], "separate")
        a[4] = 1
        self.assertIsNone(certify(d, a, range(6)))

    def test_local(self):
        d, a = separated()
        a[1] = 3
        z = Delegate(d, a, range(6))
        self.assertEqual(sum(len(z.step(i)) for i in range(6)), 4)

    def test_higher(self):
        d, a = separated()
        d.append(67)
        a.append(3)
        z = Delegate(d, a, range(7))
        for i in range(5):
            z.step(i)
        self.assertTrue(z.permits(5))
        self.assertEqual(z.sent[0, 3], 0)

    def test_unrelated_extension(self):
        d, a = separated()
        self.assertIsNone(certify(d+[64, 192], a+[1, 0], range(8)))
