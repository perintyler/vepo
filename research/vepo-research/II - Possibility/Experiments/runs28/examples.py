from floors import Budget, frontier, at_least
edges = [(-i, j) for i in (1, 2, 3) for j in (4, 5)]
work = Budget()
profile = frontier([0, 0, 0, -1, -1], edges, budget=work)
assert [m.guaranteed for m in profile] == [0, -1, -2, -2]
assert at_least(profile, -1).optional.bit_count() == 1
assert at_least(profile, 1) is None
from line_edits import compile_family
from menus import count_snapshots
family = compile_family({"a.rs": b"fn a() {}\n"},
                        {"a.rs": b"fn a() {}\n", "b.rs": b"fn b() { a(); }\n"})
table = frontier(family.gains, family.clauses)
chosen = at_least(table, 0)
assert count_snapshots(family, chosen) == 2
assert chosen.select(chosen.optional) == chosen.high
