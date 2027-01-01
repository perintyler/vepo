import unittest

from A import focus


class FocusTests(unittest.TestCase):
    def test_transitive_loads_include_decorators_and_nested_scopes(self):
        source = "\n".join(
            (
                "import package.child",
                "import other.source as alias",
                "from lib import make as build, unused",
                "seed, [*tail] = build(package)",
                "seed += alias",
                "@decorate(seed)",
                "@second",
                "async def entry(value: Ann = tail):",
                "    def closure():",
                "        hidden = 1",
                "        return hidden + cycle",
                "    return closure()",
                "cycle = entry",
                "hidden = 9",
                "Ann = int",
                "decorate = lambda value: value",
                "second = decorate",
                "spare = 0",
            )
        )
        self.assertEqual(
            focus(source, ["entry", "entry"]),
            (
                (1, 1), (2, 2), (3, 3), (4, 4), (5, 5), (6, 12),
                (13, 13), (14, 14), (15, 15), (16, 16), (17, 17),
            ),
        )

    def test_same_line_statements_and_non_defining_targets(self):
        source = (
            "item: Type = object(); item = next_item; next_item = item\n"
            "item.attr = absent\n"
            "if True:\n"
            "    nested = 1\n"
            "class Type:\n"
            "    pass\n"
        )
        self.assertEqual(focus(source, ["item"]), ((1, 1), (1, 1), (1, 1), (5, 6)))
        self.assertEqual(focus(source, []), ())
        with self.assertRaises(ValueError):
            focus(source, ["item", "nested"])

    def test_long_dependency_chain(self):
        source = "name_0 = 0\n" + "\n".join(
            f"name_{index} = name_{index - 1}" for index in range(1, 1200)
        )
        self.assertEqual(
            focus(source, ["name_1199"]),
            tuple((line, line) for line in range(1, 1201)),
        )
