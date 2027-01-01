import unittest

from guards import Leaf
from work import Work, account


class Accounting(unittest.TestCase):
    def test_birth_death(self):
        p, a = b'd/a', Leaf(0o100644, b'a')
        z = account([[(p, None, a)], [(p, a, None)]])
        self.assertEqual(z.base, Work(1, 0, 2, 0, 0))
        self.assertEqual(z.price([0, 1]), Work(2, 1, 2, 2, 4))
        self.assertIsNone(z.price([1, 0]))

    def test_recreate(self):
        p, a = b'x', Leaf(0o100755, b'r')
        z = account([[(p, None, a)], [(p, a, None)], [(p, None, a)]])
        self.assertEqual(z.splits[0, 2], Work(0, 0, 0, -2, -2))
        self.assertEqual(z.price([1, 1, 2]), Work(2, 0, 2, 1, 1))

    def test_domains(self):
        a = Leaf(0o120000, b'x')
        for job in [[(b'x', None, a), (b'x/y', None, a)], [(b'', a, a)],
                    [(b'x', None, None)], [(b'x', a, a)]*2]:
            with self.assertRaises(ValueError):
                account([job])
        self.assertEqual(account([]).price([]), Work())
