# Certifying file migration orders

Use two fixed endpoint caches and the Rust spelling observer in MIGRATION.md. Each step imports a single differing file. The goal is to minimize the peak number of cache misses and then the total over all prefixes. Even a certified optimum may pass through sources that fail to build. The model ignores build dependencies, type resolution, execution and actual lookup costs.

With the pinned dependencies of MIGRATION.md, from the Slot

    proof=$(mktemp)
    python3.13 -B research/possibility/optimize_orders.py --pair 126 > "$proof"
    python3.13 -B research/possibility/optimize_orders.py --pair 126 --check "$proof"

Use --all for all sixteen pairs in order_pairs.json or --refs OLD NEW with two trusted full Git or Delta IDs. Checking requires a certified result for each selected pair. The checker verifies both input IDs, the entire order and miss curve, and the lower proofs for peak and total. It also recomputes spelling closure at an attained peak. Observation and work counters are diagnostic. Use the same version for replay. File masks use sorted differing paths starting at the low bit.

A certified record contains method, plan, total and blocks. An unresolved record gives the peak interval, incumbent and diagnostic attempts. A closed interval alone gives no proof of minimum total. Input errors and exhausted construction budgets can stop the command. No code from either endpoint is executed.

## Proofs

Begin with the greedy witness and core test in MIGRATION.md. For a loose interval, start with all files and repeatedly delete the file with fewest directly forced misses if imported last among those remaining. Maintain the counts by removing a contribution when a root loses its final old file other than the proposed last file. Consider the first deletion from any proposed subset. Its forced count in the current superset is at least the minimum over the proposed subset, by monotonicity. Taking the best observed minimum therefore finds a strongest direct core. Try disjoint pairs on that core. This argument concerns only the direct count. Verification uses only the final core and its packing. Use CUMULATIVE.md for the proof of the total.

For a second proof, every order changes a chosen file j after some set X of predecessors. Write f for the miss count. Find the least P admitting both f(X) and f(X plus j) at most P. This is a peak lower bound. Choose j by maximizing the smaller of its singleton and complementary singleton costs. For any other file i with both costs zero, every root with i in its old support must have new support exactly {i}, and conversely. These roots never miss. Removing i from any order weakly decreases total, and putting it first is free.

Compile the two tests together. A root hits if its old support is all zero or its new support is all one. The two events are disjoint for varying roots. Allocate a bit per unit of reward with flags for which side of j can earn it. Assign the remaining files in descending incidence order. Drop contradicted rewards and discharge each surviving reward on the last assigned file in its support. The remaining reward bits and both remaining thresholds determine the completion count at the current depth. Memoize those subproblems and enumerate only successful predecessors. This can still take exponential work.

For verification, rebuild the predecessor set at the claimed P. Every listed edge must have maximum cost P. This excludes every lower peak. Compute unrestricted minimum totals independently on both sides of each edge using the ordered blocks of CUMULATIVE.md. Reversing the suffix exchanges the endpoints. Together the two sums count every interior prefix once. The minimum over edges is a lower bound. Accept only an actual order reaching both claimed optima.

## Development cases

All sixteen pinned pairs certified without supplied orders. Thirteen used cores. The other three used the following pivot proofs.

|Pair|Files|Peak|Total|Predecessors after dropping neutral files|Search keys|Checker keys|
|---|---:|---:|---:|---:|---:|---:|
|126|16|71|428|2|569|304|
|192|22|73|495|8|5260|259|
|222|12|31|108|16|124|45|

On 126 repeated best insertion from backward greedy reached peak 71 and total 443. On 222 it reached 32 and 109. On the five original development pairs repeated insertion from certified peak plans tied all minima. These are retrospective observations.

Pivot limits include 256 files, 65536 varying roots, 20 threshold queries, 250000 memo keys, 64 MB of raw reward key payload and 4096 emitted edges. Separate work and table limits apply as in CUMULATIVE.md. A 16-file star already has 12870 qualifying center edges. For a clique on n vertices the best pivot bound is n−1 while the true peak is floor(n²/4). Even at the right peak the relaxed minimum can be unattainable. See test_portfolio.py for a weighted example.
