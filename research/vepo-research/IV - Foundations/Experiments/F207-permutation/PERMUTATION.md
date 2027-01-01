# Recovering a permutation of discrepancies

Use this research adapter only when an external source has already established
exactly one disagreement per row and per column. A disagreement means that
Vepo's syntax fault flag for the saved file differs from the probe's expectation.
For example, an owner by component matrix might retain both sets of counts
after losing the individual labels.

`recover` requires `trusted_permutation=True`. This is a trust decision.
The adapter rejects visible contradictions, but it cannot certify the premise.
A clean two by two board with all expectations clean can return the diagonal
even though there are zero disagreements. A one by one panel needs no reads.

## Example

Run with this directory on the Python import path. This example uses a
deterministic stand-in for clean files and plants four differing expectations.

```python
from permutation import recover
from reads import Source
from witness import Probe

expected = (2, 3, 0, 1)
panel = tuple(tuple(Probe(Source("a" * 64, f"p{i}_{j}.py"), j == target)
                    for j in range(4)) for i, target in enumerate(expected))
result = recover(panel, trusted_permutation=True,
                 inspect=lambda delta, names: dict.fromkeys(names, False))
assert result.columns == expected
assert result.sources == 5
```

For saved ordinary nonexecutable Python files in the active Vepo repository,
use full immutable IDs and omit `inspect`. Supply a square tuple of tuples,
side 1 through 128, with distinct (ID, path) pairs. The returned columns and
batch coordinates use zero-based positions in the original panel. The default
observer groups each batch by revision and checks up to 64 paths per command.
Logical batches describe feedback boundaries. These calls run sequentially.

## Work and depth

Keep the active rows and columns in their original relative orders. A row
has a prefix of known zeros. Its length never decreases down the board.
A cut after the first c positions asks all still available cells with a row
below that boundary and a column to its left. Choose cuts so no available
cell spans two of them. A dynamic program maximizes the size of this batch.
For cut c the last compatible earlier cut is at most the excluded prefix
length of the first row below c. A larger earlier cut shares an available
cell in that row. Excluding c leaves the preceding optimum unchanged.

Remove every observed disagreement and both its endpoints, then compress
the prefixes. Let H count currently available cells strictly below the
diagonal. Asking q cells reduces H by q plus one for each pair of hits at
the same cut. Indeed each hit removes one row and column whose available
suffixes after the queries total the current side length. Two hits share
one removed suffix cell exactly when they span different cuts. Subtracting
the size of the new upper triangle including its diagonal gives the claim.
At H zero only the ordered assignment remains.

To see that each batch asks at least H/5 cells, greedily partition consecutive
indices into the longest blocks with all internal lower cells available.
An available cell can span at most one block boundary. Consider all boundaries
together, or the internal midpoints in alternating blocks of either parity.
Each choice is compatible. The midpoints together cover at least half the
internal entries, and boundaries cover all others. The best of the three
covers at least a fifth of H.

Thus at most n(n−1)/2 files are inspected in logarithmically many batches.
The identity attains this work bound. The dynamic program maximizes immediate
coverage. No minimal depth guarantee is claimed. The bound counts file
observations and excludes the cost of obtaining the margins.
