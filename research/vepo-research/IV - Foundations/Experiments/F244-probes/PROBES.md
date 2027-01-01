# Auditing destructive tests on independent copies

A test visits the listed positions in order until it finds a zero, returning that position. It returns `None` if the list runs out. Suppose each test uses a fresh independent copy of the same unknown state. For example, a simulated admission experiment might stop revealing history as soon as it admits a directory. A zero then represents the first allocation permitting admission. This offline library does not create or snapshot native views.

```python
from probes import Study

rows = ((0, 1, 2, 3, 4, 5), (3, 2, 1, 0, 4, 5), (4, 5, 1, 0, 2, 3))
assert Study(6, 3, 3).collision(rows) is None
loose = Study(6, 0, 3)
a, b = loose.collision(rows)
answers = tuple(next((i for i in row if i in a), None) for row in rows)
assert answers == tuple(next((i for i in row if i in b), None) for row in rows)
assert loose.interpret(rows, answers).completions >= 2

work, copies, depth = Study(10, 5, 5).worst()
assert (work.inspections, copies.copies, len(depth.batches)) == (10, 5, 3)
```

Use `Study(n, low, high)` for an inclusive interval on zero count, with 1–256 positions numbered from zero. A batch is a tuple of tuples, each listing distinct positions. Different rows may overlap. For observations across several rounds concatenate the rows and their answer tuples. Each hit fixes its own bit and clears its predecessors. A miss clears the whole row. Unvisited positions are reported as `unknown`, even if the prior fixes their values. The completion count includes every subset of those positions of admissible size. Invalid or contradictory reports raise `ValueError`. Consistency cannot verify an external response model.

## Finding a collision before running tests

For exact count z, two candidates that agree on the reports can be connected by swapping unknown positions. For a nontrivial interval, ambiguity implies two admissible neighbors differing in one position. Indeed the possible sizes of the unknown subset form an interval, which can collapse to a single interior size only under an exact prior.

Try each changed pair or single position. For each affected list a common zero must occur strictly before the earliest change. This is also sufficient. Find a smallest set meeting all these prefixes by retaining a shortest witness per mask of covered rows while processing positions. If it has at most high−1 items, pad with any unchanged positions up to high−1. Padding preserves equality of answers. A swap now gives two sets of size high. A single change gives sizes high−1 and high. The function returns both, or `None` if every state is identifiable. For nontrivial priors the budget allows at most 16 rows and 8 million candidate changes times positions times masks. Oversized searches fail explicitly.

## Comparing schedules

`simulate(zeros)` accepts a tuple of zero positions. It scans both ends of the unvisited interval in parallel, switching to one scan when at most one zero remains. With `blocks=k` for positive k up to n it first scans k disjoint lists by index modulo k, then resolves the remaining positions in one batch. These orders sort local indices by bitwise XOR with preference masks. A greedy cover realizes all preferred bits on any set of up to high minus known hits minus one coordinates. For each remaining zero, favor it at the first coordinate differing from each competitor. At least one order then returns that zero.

`worst(blocks=k)` enumerates admissible states and returns separate maximizing trials for inspections, copies and rounds. Each trial records full batches and replies. Enumeration is limited to 10 million states times n squared. The costs exclude setup and scheduling, and include every visit to a repeated position across lists. The schedules are constructive examples. No optimality search is performed.

See [Cascaded Group Testing](https://arxiv.org/abs/2405.17917) for the ordered observation model with an upper bound on defective count.
