from unittest import TestCase

from roles import design


class RolesTest(TestCase):
    def test_share(self):
        p = [1, 2, 7, 8, 24, 40]
        z, _, exact = design(p, [[1, 2, 7, 8, 25, 42]])
        self.assertEqual((z.support, z.edges), (2, ((2, 3),)))
        self.assertTrue(exact)

    def test_unrelated(self):
        p = [1, 2, 4, 8]
        z, _, exact = design(p, [[1, 3, 4, 12]])
        self.assertTrue(exact)
        self.assertEqual((z.support, z.added), (4, 2))

    def test_capped(self):
        self.assertFalse(design([1, 2], [[1, 3]], 0)[2])
