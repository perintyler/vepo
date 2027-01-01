import unittest
from A import focus


class FocusTests(unittest.TestCase):
    def test_transitive_loads_and_order(self):
        source = 'base = 1\nother = 2\n\ndef f():\n    return base\n\nresult = f()\n'
        self.assertEqual(focus(source, ['result']), ((1, 1), (5, 6), (8, 8)))

    def test_redeclarations_and_same_line(self):
        self.assertEqual(focus('x = 1; x = 2\n', ['x']), ((1, 1), (1, 1)))

    def test_decorator_extent_and_augmented_read(self):
        source = 'value = 0\n@decorate(value)\ndef f():\n    pass\nvalue += 1\n'
        self.assertEqual(focus(source, ['f']), ((1, 1), (2, 4), (5, 5)))

    def test_undefined_root(self):
        with self.assertRaises(ValueError):
            focus('x = 1\n', ['missing'])


if __name__ == '__main__':
    unittest.main()
