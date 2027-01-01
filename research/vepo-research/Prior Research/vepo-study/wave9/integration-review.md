# Wave 9 integration review

The assembled planner matched the exhaustive oracles in all checks. I found one coverage gap in the automatic-order regression test.

## Automatic-order regression fixture

In `final/test_planner.py`, `test_automatic_order_tie_uses_original_mask` says greedy ordering puts bit 2 first. The automatic path discards the two neutral rows during signal coalescing and uses layout `(0, 2, 1)`, which preserves the relative order of tied bits 0 and 2. The explicit `(2, 0, 1)` assertion exercises the reversal.

A fixture that exercises the automatic reversal uses three choices, no rules, budget 2, and these signals.

```python
signals = [((0, 1), 1, 5), ((0, 2), 1, 1), ((1,), 1, 1)]
```

The automatic layout is `(1, 0, 2)`. The original order opens two signals at its first cut and the selected layout opens at most one. Original masks 1 and 2 both yield cost 2 and value 6. The planner returns `((0, 0, 0), (1, 1, 4), (2, 6, 1))`. As a negative check, running the same compiled graph through `frontier` with default coordinates and restoring each result afterward returns `((0, 0, 0), (1, 1, 4), (2, 6, 2))`.

## Independent checks

- `python3.13 -B -m unittest discover -v` in `final` passed all 16 tests.
- A disposable checker with seed 804361 generated 600 instances with 0–7 choices. An oracle evaluated original signal rows and rule table entries directly for every subset, then computed the budgeted frontier and chose original numeric masks. The planner matched in 101,160 calls across six budgets, automatic ordering, all permutations through five choices, and 40 sampled permutations per instance at six and seven choices. The generated instances included 134 layouts different from identity, duplicate scopes in different orders, empty scopes, signed values, and integers up to `10**80`.
- The same checker verified the compiler's exact state equivalence in both directions, closing-edge emissions, and graph structure on all 600 instances. It matched the greedy ordering against an independent score function and explanation against direct recomputation for all 11,430 instance/mask pairs. Signal and rule inputs remained unchanged.
- A separate generator verified 2,880 frontier results over 360 valid graphs with shuffled edges and sparse state IDs, in original and explicitly permuted coordinates. Its oracle walked every choice sequence directly.

Signal coalescing preserves each path's costs and values because rows with the same member set are active on exactly the same masks. Dropping a coalesced row with zero total cost and value preserves its contribution. At a fixed cut and destination state, two tied prefixes can take the same suffixes. Every such suffix adds bits disjoint from the prefix bits in original coordinates, so adding it preserves the numeric order of the two prefix masks. The implementation therefore keeps the correct representative before any downstream merge.
