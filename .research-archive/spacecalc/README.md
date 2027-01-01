# Exploring contributions with a narrow interaction graph

Which subsets pass, which passing result has the most value, and how few choices would we need to change to repair a failing combination? This experiment answers all three questions and counts how many passing combinations select each contribution.

Run `python3 -B research/spacecalc/test_decisions.py` from the repository. To try a small example, open a Python interpreter in this directory.

```python
from frontier import layers
from decisions import evaluate

# A and B fail together unless C is also selected.
graph = layers(3, [((0, 1, 2), "PPPFPPPP")])
answer = evaluate(graph, weights=[4, 3, -1], origin=3)
assert answer.counts == (7, 0, 1)
assert answer.best == answer.repair == 7
assert answer.selected == (3, 3, 4)
```

## Contract

This is a research model for **known complete local predicates**. The caller supplies valid inputs. Each bit of an integer mask selects a contribution. A factor is a pair of a tuple of distinct bit indices and a string of verdicts. For a scope `(b0, b1, ...)`, use bit `b0` as the low bit of the table index, then `b1`, and so on. A table has exactly two raised to the scope size entries. An empty scope has one entry.

P means pass, U means unknown and F means fail. Failure dominates unknown, which dominates pass. Structural exclusions can be modeled as F for feasibility. Keep their separate cause in the original receipts. The input factor set, order and tables must be derived and authenticated separately. The graph cannot establish that a scope is complete or certify any revision. If an ordered head, base, verifier or input changes, re-establish the tables before compiling. Bind and verify the exact selected candidate before acting on a recommendation.

`layers(n, factors)` returns an immutable graph for one set of factors. Reuse it with different origins and signed integer weights. `evaluate` returns exact counts in P, U, F order, the highest-utility passing mask, the nearest passing mask by Hamming distance and a tuple of per-bit passing counts. Nearest breaks distance ties by highest utility. Both optimizations break remaining ties by smallest integer mask and return None if nothing passes. Per-bit counts are marginal counts, so they can sum to more than the number of solutions.

## Why it works

After each bit, retain just the earlier bits needed by still-open factors. All prefixes with the same retained assignments have exactly the same labeled continuations. Close each factor when its highest numbered bit is set. Paths correspond one-to-one to masks, including when the two choices reach the same destination. Accumulate counts by worst verdict. For each optimization, additive scores and a common suffix preserve ordering, so retain only the best passing prefix per vertex. A selected edge contributes its number of passing prefixes multiplied by its number of passing suffixes.

With maximum frontier width w there are at most n × 2^(w+1) edges. Compilation additionally pays for indexing the closing factors and ordering vertices. Evaluation scans the compiled edges forward and backward using exact integer arithmetic. The graph explicitly stores every edge. A poor bit order or a global check can make this exponential. The code assumes valid bounded input, and does not discover or enforce such a bound.

In the companion eight-axis experiment, structural conflicts account for 64 of 140 F masks. There are 90 passes and 26 unknowns. Sixteen independent copies have 2^128 masks and exactly 90^16 passing masks. This structured family needs 2,336 graph edges. The result depends on locality, and says nothing about the frontier of an arbitrary repository.

## Assigning independent work

Use the same compiled graph for multiple queries. Python 3.11 or later is recommended. Run the following from this directory.

```python
from partition import Cursor, freeze, split, take
from queries import rank, select

# Use actual immutable identities in a real plan.
space = freeze(("target", "verifier", "environment", "A", "B", "C"),
               3, [((0, 1, 2), "PPPFPPPP")])
jobs = split(Cursor(space, 0, space.count), 2)
mask, successor = take(space, jobs[1])
assert mask == 4
assert rank(space.graph, mask) == 3
assert select(space.graph, 3) == mask
# Commit successor only after independently verifying and recording mask.
reassigned = split(successor, 3)
```

A job owns a half-open interval of ranks among passing masks sorted by integer value. Splitting a remaining interval gives disjoint jobs differing by at most one mask in length. Empty jobs are valid. Numeric order starts with the most significant bit. Counts of compatible low-bit prefixes tell the reverse traversal how many masks it skips when choosing a high bit. A jump scans graph edges independently of the number of skipped masks. A frozen space retains read-only prefix counts for subsequent calls to take. Standalone rank and select compute their own counts. Balancing the number of masks does not balance the cost of verifying them.

Use an immutable tuple of target, verifier, environment and ordered contribution identities. A cursor keeps the exact graph and identity binding. Supply a freshly established current space to take. A changed binding or unequal graph raises ValueError. Only trusted in-memory cursors and caller-authenticated complete inputs are supported. This planner provides no storage, leases, crash atomicity or authentication. Concurrently reusing a cursor repeats work. The caller must retire old assignments when splitting, handle retries idempotently and recheck the actual revision before acting. Distinct histories can produce the same observed source. Deduplicate only under an independently established equivalence for the specific observer.

### Additional queries

All functions in queries.py take the compiled graph first. Origins are n-bit nonnegative masks, and weights are n signed integers. Only P paths contribute. Utility ties favor smaller masks.

| Function and remaining arguments | Result |
| --- | --- |
| select(index) | Zero-based passing mask for an integer index, or None for an out-of-range integer |
| rank(origin) | Number of passing masks strictly below origin |
| distances(origin) | Counts by Hamming distance from 0 through n |
| top_five(weights) | Up to five masks in descending utility order |
| opposite(weights, origin) | Best achievable utility when each bit is flipped relative to origin, or None if impossible |
| pairs() | Matrix of passing counts selecting both bits, with individual counts on the diagonal |
| best_at_distance(weights, origin) | Best passing mask at each distance, or None where impossible |
| moments(weights) | Sum of utilities and sum of squared utilities |

Run `python3 -B test_queries.py` and `python3 -B check_partition.py` for examples and independent checks. Pair counts describe associations, and cannot rule out higher-order interactions.
