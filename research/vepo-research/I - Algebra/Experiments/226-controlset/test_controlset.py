from unittest import TestCase

from consider import contains
from controlset import impose, minimum


class ControlTests(TestCase):
    def test_proxy(self):
        base = [1, 2, 7, 8, 24, 40]
        q = [1, 2, 7, 8, 25, 42]
        z = minimum(base, [q])
        self.assertEqual((z.word, z.direct), ((2, 3), 4))
        self.assertTrue(contains(impose(base, z.word), q))

    def test_joint(self):
        base = [1, 2, 4]
        q = [1, 3, 7]
        self.assertEqual(minimum(base, [q]).word, (0, 1, 2))
        self.assertFalse(minimum(base, [q], 0).exact)

    def test_bad(self):
        self.assertRaises(ValueError, impose, [1, 3], (1, 0))
        self.assertRaises(ValueError, minimum, [1], [])
