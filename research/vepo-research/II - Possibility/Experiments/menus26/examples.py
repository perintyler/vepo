from line_edits import compile_family
from menus import menu, count_snapshots

old = {"f.rs": b"fn f() {}\n"}
new = {"f.rs": old["f.rs"], "g.rs": b"fn g() { f(); }\n"}
family = compile_family(old, new)
choice = menu(family.gains, family.clauses, credit=2)
assert choice.optional == 1
assert count_snapshots(family, choice) == 2
assert family.materialize(choice.select(0)) == old
assert family.materialize(choice.select(1)) == new
rules = [(-1, 2), (-1, 3)]
assert menu([3, 0, 0], rules, 2).reward == 4
assert menu([3, 0, 0], rules, 2, anchor=7).reward == 3
