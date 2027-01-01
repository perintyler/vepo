# Choosing named chains to inspect early

Use complete flag masks from earlier tasks with the same chain IDs. Bit h
means chain h had A4 marked. Under the [two-wave model](TEAM_INSPECTION.md)
every chain has B0 marked and all other positions clear except those flags.
With m chains the modeled mean reads per chain are 5 plus the reported cost.
The tree only guides the search. The same empirical guarantee covers
disconnected flag sets and arbitrary dependence between chains.

```python
from team_inspection import inspect
from tree_fit import fit

plan = fit((0, 0, 1, 1), (0, 3, 2, 6, 10), cap=2, max_work=32)
assert plan.lower <= plan.cost
assert plan.regret_bound <= 1/4

def probe(batch):
    marked = {(h, "B", 0) for h in range(4)} | {(1, "A", 4)}
    return tuple(site in marked for site in batch)

receipt = inspect(4, plan.early, probe, budget=44)
assert receipt.witness == (1, 4, 0)
```

Pass a nonempty tuple of parents, with root 0 pointing to itself and all
other parents preceding their children. Pass a nonempty tuple of masks,
one per task. Repetitions carry weight. The guarantee concerns this
sample alone. Correct execution still needs a consistent immutable probe.

Cut vertices whose remaining subtree exceeds cap, bottom up. Each pays
for at least cap + 1 distinct sites. Make each cut vertex a singleton
block and keep each residual component as a block. For a block of size c
the table charge is (c + 1) times 2^c. The sum is work. The planner
checks it against max_work before allocating tables. Set this limit for
available memory. The charge counts subset scores, subset additions and
per-site minimum updates. Input scans, sorting and integer widths are extra.

Each block minimizes the selection fraction plus five times the empirical
frequency of missed nonempty rows confined to the block. Subset sums at
the complement of a selection give its missed count. Local ties favor the
smaller integer mask. Compare the union of local choices, that union with
all cut vertices, every site and no sites. Minimize actual cost, then size
and finally the sorted ID tuple.

Empty rows contribute an unavoidable constant. The sum of that constant
and the local minima is a lower bound. For each row spanning blocks,
either it is missed or one block pays at least the cheapest increase in
local cost needed to select one of its sites. Add the smaller charge for
a greedy packing of such rows on disjoint blocks. Group duplicates and
consider fewer blocks first, breaking ties by mask. The crossing count
includes repetitions and rows touching cuts.

The reported cost minus this lower bound certifies empirical regret.
For connected rows, adding every cut vertex hits every crossing row,
so the bound is at most the cut fraction. With cap at least m the answer
is exact if the table fits. With arbitrary rows the certificate can be
loose. Compare several affordable trees using their best cost and largest
lower bound on the same rows.
