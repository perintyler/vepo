# Turning proposal conflicts into prefix checks

Use `Obligations` to build synthetic interleaving examples. Proposals are numbered from zero. A clause lists groups of proposals. A selection violates the clause if it includes a member of every group. A single proposal can hit several groups. The selection must avoid violating any clause.

```python
from obligations import Obligations

# A proposal from the first group conflicts with either member of the second.
model = Obligations(4, (((0, 1), (2, 3)),))
ok = model.solve((0, 1))
assert model.accepts((0, 1), ok.word)
bad = model.solve((0, 3))
assert bad.word is None and bad.conflict == (0, 3)
assert not model.accepts((0, 3), ok.word)
```

`solve` returns an order when one exists. On failure it returns an inclusion-minimal set of selected proposals that still violates a clause. Removing any one member restores compatibility. Other incompatible subsets may be smaller. To give reproducible results, removal proceeds from higher to lower proposal indices.

## Reading the generated instance

Each character in a word takes the next action of the indicated chain. The count coordinates follow `ABCMDFG` in that order. Every 14 consecutive actions must touch all seven chains.

* `lengths` gives the required total counts.
* `fixed` lists mandatory passing prefix vectors. Add the vectors in `requests[i]` for every selected proposal.
* `failures` lists pairs of a proposed vector and a reply `(x, y)`. The vector must omit action x and include action y. The order must place x between one and fourteen positions before y. Each action is a pair of its chain letter and one-based occurrence number.
* `accepts(selected, word)` checks the order against these expanded requirements without evaluating the input clauses. It can also check an independently constructed order.

## Why this works

Each clause has a segment with a sequence of variable prefix checks. A group hit by the selection requests its check. A segment with one group uses an additional fixed check. Each proposal also gets a private segment with one unused check, so even isolated proposals have distinct requests. Fixed segment boundaries let a compatible selection concatenate its witnesses.

Inside a segment, blocks of twelve actions have one of each letter in their first seven slots and a second copy of each of C, M, D, F, G in the remaining five. For first occurrences the diagnostic bounds and the window condition put next A, B and C at most two slots later than the earlier of current A and B, comparing local slot numbers. They also put next M, D and F at most two slots later than current C, M and D respectively.

When every requested check in a clause is present, F is always seventh. Thus M cannot be earlier than third when two more blocks follow. The first block starts with A. Inductively, either A or B is first, or C is first with the earlier of A and B second. In the first case next A, B and C occupy slots 1 through 3. In the other case they occupy slots 1, 2 and 4 because next M must be third. The forced penultimate block has C fourth and M fifth, contradicting both possibilities from its predecessor. A missing check allows F to move first once. The four intervening permutations in `_word` give an explicit transition between the prescribed ends. The checker validates the resulting order across all segment boundaries.

Arguments are tuples. Each group and the selection must contain distinct indices. Clauses and groups must be nonempty, but the full list of clauses can be empty. Limits are 1–128 proposals, 256 clauses, 512 groups, and 4096 index occurrences in groups. Malformed requests raise ValueError. This is a generator for testing verification algorithms. Applying it to real changes requires supplying their conflict rules.
