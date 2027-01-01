import random
import unittest

from A import focus


class FocusTests(unittest.TestCase):
    def check_focus(self, source, roots, expected):
        saved = roots[:]
        self.assertEqual(focus(source, roots), expected)
        self.assertEqual(roots, saved)

    def test_scope_blind_loads_and_multiline_decorators(self):
        source = """import package.part
import external.module as ext
from deps import Base as Parent, decorate
from more import annotation
shadow = ext
other = package.member
noise = 0

@(
    decorate
)
@other
async def entry(shadow: annotation = missing_default) -> missing_result:
    async def inner():
        return shadow, Parent
    return await inner()

class Client(Parent):
    def method(self):
        return entry
"""
        self.check_focus(source, ["Client", "Client"], (
            (1, 1), (2, 2), (3, 3), (4, 4), (5, 5), (6, 6),
            (10, 16), (18, 20),
        ))
        self.check_focus(source, [], ())

    def test_all_declarations_cycles_and_duplicate_spans(self):
        source = """value = second; second = value; skipped = 0
value += 1
(value, [middle, *tail]) = (
    provider
)
provider: Hint
Hint = Base
class Base:
    pass
tail: Hint = provider
value = middle; value = tail
def middle():
    return value
"""
        self.check_focus(source, ["value"], (
            (1, 1), (1, 1), (2, 2), (3, 5), (6, 6), (7, 7),
            (8, 9), (10, 10), (11, 11), (11, 11), (12, 13),
        ))
        self.check_focus(source, ["tail"], (
            (3, 5), (6, 6), (7, 7), (8, 9), (10, 10),
        ))

    def test_only_direct_binding_statements_define_names(self):
        source = """if condition:
    hidden = 1
for loop_target in iterator:
    pass
with resource as handle:
    pass
try:
    pass
except Error as exc:
    pass
match subject:
    case captured:
        pass
(named := 1)
object.member = 2
mapping[key] += 3
import real.component as alias
from .source import imported as renamed
def outer():
    def nested():
        return named
    return nested
"""
        self.check_focus(source, ["outer", "renamed", "alias"], (
            (17, 17), (18, 18), (19, 22),
        ))
        for missing in (
            "hidden", "loop_target", "handle", "exc", "captured", "named",
            "object", "member", "mapping", "key", "real", "component",
            "imported", "nested", "source", "Outer", "",
        ):
            with self.subTest(missing=missing):
                roots = ["outer", missing]
                with self.assertRaises(ValueError):
                    focus(source, roots)
                self.assertEqual(roots, ["outer", missing])

    def test_loads_in_assignment_targets_lambdas_and_comprehensions(self):
        source = """object = get_object()
index = get_index()
bound = get_bound()
iterable = get_iterable()
guards = get_guards()
unused = get_unused()
object[index] = output = (lambda bound: [
    f"{bound}" for bound in iterable if guards[bound]
])
"""
        self.check_focus(source, ["output"], (
            (1, 1), (2, 2), (3, 3), (4, 4), (5, 5), (7, 9),
        ))

    def test_generated_graphs_against_fixed_point(self):
        rng = random.Random(411)
        names = ["var_" + str(index) for index in range(12)]
        for case in range(36):
            rows = []
            for index in range(rng.randint(8, 36)):
                name = rng.choice(names)
                uses = rng.sample(names + ["unbound"], rng.randrange(5))
                rows.append((name, uses))
            roots = rng.choices([name for name, _ in rows], k=rng.randrange(6))
            source = "\n".join(
                name + " = (" + ", ".join(uses + ["0"]) + ")"
                for name, uses in rows
            )

            demanded = set(roots)
            while True:
                dependencies = {
                    used
                    for name, uses in rows if name in demanded
                    for used in uses
                }
                if dependencies <= demanded:
                    break
                demanded |= dependencies

            expected = tuple(
                (line, line)
                for line, (name, _) in enumerate(rows, 1)
                if name in demanded
            )
            with self.subTest(case=case):
                self.check_focus(source, roots, expected)

    def test_deep_chain_with_redeclarations_and_decoys(self):
        size = 12000
        source = "\n".join(
            ["n0 = n" + str(size - 1)]
            + [
                f"n{index} = n{index - 1}; decoy_{index} = 0"
                for index in range(1, size)
            ]
            + ["n0 = external; n0 = 0"]
        )
        roots = ["n0"]
        expected = tuple((line, line) for line in range(1, size + 1))
        expected += ((size + 1, size + 1),) * 2
        result = focus(source, roots)
        self.assertTrue(result == expected, "Incorrect selection on the deep dependency chain")
        self.assertEqual(roots, ["n0"])


if __name__ == "__main__":
    unittest.main()
