# Dispatch a recovery pool with a small public message

Pin a stable task list, including the saved Delta and the exact observer
for each task. Share its order, size and bit budget with every worker.
The controller sees which tasks are still pending. Repeats must be safe.
The message selects a uniform distribution on a superset of the pending
indices. Workers can sample independently without materializing that set.

```python
from grid import GridDispatch
from random import Random

controller = GridDispatch(tasks=36, bits=12)
word = controller.encode([0, 15])
worker = GridDispatch(36, 12)
pool = worker.decode(word)
assert word == "000101101100"
assert set(pool) == {0, 3, 12, 15, 24, 27}
rng = Random(39)  # Reproducible single-worker example
assert pool.sample(rng.randrange) in pool
```

Use independent fresh random draws across workers. Count the broadcast
once in logical bits. A call to sample makes one assignment. The code
does not prove attempted work completed successfully. It neither validates
a pinned view nor measures the cost of recording attempts. A shared seed
reset for each worker would correlate their choices.

For k distinct pending tasks the encoder chooses the largest m up to
bits squared for which a grid of m^k points fits in the task list and
m^(k+1) words fit in the layer for k. Use little-endian base-m digits,
cycling through complete grids and then a tail. A modular affine equation
through all pending points selects a pool. Compute an integer normal by
rational elimination on their differences and divide out its common
factor. After reducing modulo m the coefficients jointly generate all
residues. No single coefficient need be invertible. Each complete grid
contributes exactly m^(k-1) eligible tasks. pool.bound includes a worst
case for the tail.

The zero word returns the entire list. It handles no pending tasks, k
above the width, and cases where no grid with m at least two fits.
An empty pending set can still induce redundant work. The caller may
stop separately when the protocol permits it. Positive layers have
equal word budgets. Invalid ranks and nonprimitive equations are rejected.
A valid message can still be wrong for the task list. Authenticate task
metadata and messages separately if needed.

Decoding uses integer arithmetic. Rejection sampling calls a uniform
randrange(tasks) fewer than 2m times in expectation for grid pools.
Iteration scans every task. Encoding uses exact rational elimination
with cubic arithmetic cost in the layer dimension, plus the input scan.
Parameters are trusted. No menu table, native scheduler or latency claim.
