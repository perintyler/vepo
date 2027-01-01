# Certifying a discrepancy pattern

`certify` checks whether exactly one file per row and per column disagrees
with its expected Vepo syntax fault flag. With no extra information it checks
every file. A result with `columns=None` rejects the pattern. Invalid inputs
and failed observations raise exceptions. Acceptance always requires observing
the proposed discrepancies. Compare [recovery from fully trusted counts](PERMUTATION.md),
where inferred hits may remain unread.

## Example

The observer here represents clean files. Two planted expectations disagree
with those flags. A third row is missing its discrepancy.

```python
from certify import certify
from reads import Source
from witness import Probe

panel = tuple(tuple(Probe(Source("c" * 64, f"p{i}_{j}.py"), i == j < 2)
                    for j in range(3)) for i in range(3))
clean = lambda delta, names: dict.fromkeys(names, False)
assert certify(panel, inspect=clean).sources == 9
result = certify(panel, total_cap=True, inspect=clean)
assert result.columns is None and result.sources <= result.limit == 6
```

In a Vepo Slot, use distinct saved (full revision ID, ordinary nonexecutable
Python path) pairs and omit the observer. Supply a square tuple of tuples
with side n from 1 to 128. Batch positions and returned columns use zero-based
original indices. Commands inspect up to 64 files at one revision at a time.
The batches record logical feedback boundaries.

## Optional evidence

Only use caps established independently for these exact inputs and expectations.
Passing a false cap can hide extra discrepancies and cause false acceptance.
Choose one of the following modes.

* `total_cap=True` promises at most n discrepancies across the entire board.
  At most n(n+1)/2 files will be inspected.
* `row_caps` and `column_caps` are tuples naming rows and columns with at
  most one discrepancy each. Both default to empty. For a named rows and
  b named columns put r = max(0, n − a − b). The worst-case number of reads
  is n(n+1)/2 + r(r−1)/2.

For named caps, inspect every cell outside the capped rows and columns.
Any unobserved one there could invalidate the certificate. Remove the endpoints
of h observed hits and order the remaining zero rectangle at lower left.
Reject if the hits cannot extend to a permutation. On the remaining board
apply the same compatible cuts as in permutation recovery, then explicitly
check each remaining candidate hit. Seeing n hits in permutation position
exhausts the total cap, or exhausts every named line cap while all other cells
are known. This is the reason the final acceptance test works.

Writing x = n − a and y = n − b, the initial rectangle costs xy observations.
The remaining side is n − h and the known rectangle saves (x − h)(y − h)
observations from the lower triangle. Confirmations cost at most n − h.
Summing gives the stated limit since h ≥ r on every extendible branch.
The observer work excludes obtaining the caps. No speedup is claimed for
executing the logical batches sequentially.
