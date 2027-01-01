# Choosing investigations before generation

The unit of value here is one diagnosed proposal weighted by a nonnegative score. A proposal can produce no usable output. An arbitrary joint scenario assigns the set of candidates who will produce available outputs if recruited. The draw is unaffected by recruitment. Availability is revealed before testing. Faults are different from nonproduction. Assume at most one independently faulty available proposal, no interaction faults and exact OR test results. Pay a fixed number of probe slots to diagnose the chosen outputs. Mergeability, correctness of the entire product, abstentions, parsing costs and the value of the information gained during generation are outside this objective.

Use Python 3.13 from this directory.

```python
from allocation import recruit, sequential, compress
from capacity import diagnose

values = [3, 4, 2, 5, 6, 1]
# At most two proposals may be tested together.
legal = lambda mask: mask.bit_count() <= 2
scenarios = [(2, 0b001111), (1, 0b110011)]
history = recruit(values, 3, legal, scenarios, 5)
recruited = sum(1 << index for index, score in history)
available = 0b110011
blocks = sequential(values, 3, legal, recruited & available)
pool, score, waves = compress(blocks, values, 2)
bad = 1 << 4
assert diagnose(waves, lambda tests: [int(bool(t & bad)) for t in tests]) == (pool & bad)
```

Use the same mask indexing throughout. For a trusted disposable Vepo store, a Session from portfolio.py can run the returned waves with session.binary(waves) under the assumptions in README.md. An explicit mask family is still required for that bridge. Run the planner tests from the root with

    python3.13 -B research/foundations/test_allocation.py -v

## Sequential planning

A legal family must be hereditary and satisfy matroid augmentation for sequential and recruit. For example, allowing one proposal per component per probe is a partition matroid. Requiring every probe to stay inside a single component can violate augmentation. The oracle contract is a premise and is not inferred by this library.

Block i of b sequential slots can introduce up to 2^(b−i) proposals. The diagnosable portfolios thus form a union of truncations of the given matroid. The implementation greedily adds proposals in descending value order. A shortest path in the exchange graph repacks prior blocks without dropping their proposals. No augmenting path means the new proposal cannot be added. This simple implementation uses O(n²(b+n)) independence queries for n proposals, ignoring bit arithmetic.

Weighted rank is a nonnegative combination of ranks on value thresholds. The expected rank after restricting to each scenario remains monotone submodular, even under correlated availability. For a fixed recruitment count, greedy marginal selection therefore achieves at least 1−1/e of optimal expected sequential value. recruit returns index and cumulative value times total scenario mass at each step. It recomputes the oracle for every remaining candidate in every scenario. Use small explicit distributions and finite weights, preferably integers or fractions. Predictions are only as good as the supplied scenarios.

## Fewer feedback rounds

compress accepts any valid sequential partition into disjoint legal blocks, including witnesses supplied without a matroid. It may drop proposals. When only legality within individual blocks is known, its one- and two-wave plans are optimal against this minimal guarantee. With q early slots and r late slots, spend s and t slots respectively on a single block. Each of 2^s−1 nonzero first signatures can name a group of 2^r proposals. The all-clean continuation can cover 2^t−1 additional proposals there. A positive early result devotes all r slots to the identified group. A dynamic program allocates budgets across blocks using sums of the highest values up to each capacity. It considers O(b^6) transitions over all width choices before accounting for witness copying and bit operations. Cross-block legality may improve the true optimum.

With equal positive values, two waves retain at least 5/7 of the sequential count. For arbitrary values, the worst-case loss factor over all hereditary families is of order b for a single wave and max(1, log(b)/(k−1)) for 2≤k≤b waves. For more than two waves the implementation also considers grouping selected sequential probes from halves of dyadic ranges. It makes no exact optimality claim for intermediate wave counts. The weighted guarantee is relative to the supplied sequential witness. The greedy recruitment guarantee concerns the sequential objective. Simultaneous feasible portfolios may fail matroid augmentation.
