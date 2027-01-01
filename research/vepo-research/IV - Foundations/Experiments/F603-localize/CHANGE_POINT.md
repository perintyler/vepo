# Localizing one observation change

Supply a tuple of distinct, ordered, full Delta IDs. The observation must
be constant on each side of one change, with different values on the two
sides. An example is a test file introduced once and never removed.
The caller is responsible for the order and this promise.

A wave budgets the number of comparisons, the number of distinct endpoint
snapshots used within that wave, and the maximum distance in the supplied
order between two endpoints. A snapshot counts anew in each wave. This
model fits a service that releases only a difference flag per comparison.
The number of transitions is one less than the number of snapshots.

```python
from change_point import Wave, audit, capacity, locate

# Stand-in IDs and a deterministic observation for a self-contained example.
history = tuple(f"{i:064x}" for i in range(12))
present = set(history[7:])
limits = Wave(4, 6, 3), Wave(1, 2, 1)

def different(request):
    return tuple((i in present) != (j in present) for i, j in request)

assert capacity(limits) == 11
trace = locate(history, limits, different)
assert trace.index == 6
assert audit(history, limits, trace) == (history[6], history[7])
```

For real inputs use immutable revision reads. Propagate read failures.
A missing path and an unavailable snapshot have different meanings.
The callback receives a tuple of ID pairs per nonempty batch and returns
one boolean per pair in order. A skipped wave records an empty batch.
A trace records endpoint indices and answers. Index i means the change
is between snapshots i and i+1. Infeasible budgets fail before any query.

## How the plan works

Compute capacities backwards from one transition. For a suffix resolving
c transitions, let b be the smaller of the current comparison allowance
and the endpoint allowance minus one. Place b private blocks of size
min(c, span). Overlap consecutive comparisons by inserting a shared block
between their private blocks. Give each odd edge in order up to c positions
from the remaining span, then do the same on even edges with the leftover
span. Spend at most one overlap per endpoint beyond b+1. Finish with an
uncovered block of size c. Every block has a unique answer and is small
enough for the suffix. Truncate the layout on the right to the actual
candidate count, retaining any comparison that still meets it.

The independent auditor counts violations at each transition. A true
answer requires the change in [i,j), a false answer excludes that range.
It checks all wave budgets and demands exactly one compatible location.
It accepts any evidence meeting these conditions. It cannot authenticate
observations or prove the single-change promise. A temporary reversal may
be invisible between sampled snapshots, and even valid-looking flags may
give a misleading location on a history with multiple changes.
