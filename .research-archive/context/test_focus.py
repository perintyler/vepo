import unittest

from focus import focus


class FocusTests(unittest.TestCase):
    def test_transitive_redeclarations_and_decorators(self):
        source = (
            "import pkg.sub; from other import key as alias\n"
            "x = 1\n"
            "x += y\n"
            "y = x\n"
            "@pkg.decorate(alias)\n"
            "async def root(arg: x):\n"
            "    def nested():\n"
            "        x += 1\n"
            "        return unknown\n"
            "    return nested\n"
            "unused = 0\n"
        )
        self.assertEqual(
            focus(source, ["root"]),
            ((1, 1), (1, 1), (2, 2), (3, 3), (4, 4), (5, 10)),
        )

    def test_augmented_load_in_nested_scope(self):
        self.assertEqual(focus("x = 0\ndef f():\n    x += 1\n", ["f"]), ((1, 1), (2, 3)))

    def test_target_shapes_and_undefined_root(self):
        source = "a, [b, *c] = values\nobj.d = 1\n"
        self.assertEqual(focus(source, ["a", "c"]), ((1, 1),))
        self.assertEqual(focus(source, []), ())
        with self.assertRaises(ValueError):
            focus(source, ["d"])

    def test_deep_dependency_chain(self):
        source = "x0 = 0\n" + "".join(f"x{i} = x{i - 1}\n" for i in range(1, 1500))
        self.assertEqual(focus(source, ["x1499"]), tuple((i, i) for i in range(1, 1501)))
