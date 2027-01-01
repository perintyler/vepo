# Uniform sampling of peak-optimal file orders

With the same local parser dependencies and pinned Vepo inputs as MIGRATION.md, run from the Slot root

    python3.13 -B research/possibility/sample_orders.py --pair 021 --seed 12901
    python3.13 -B research/possibility/sample_orders.py --all --plans research/possibility/migration_plans.json
    python3.13 -B research/possibility/sample_orders.py --pair 021 --rank 0

Use --refs OLD NEW for trusted full revision IDs. A saved plan file must be keyed by pair name (custom for --refs). Without --plans the program computes the certificate first. With --plans it verifies the given order, masks and packing proof against the two source projections. The lower and upper peak must coincide. An accepted result contains a replacement order, all prefix costs and the same lower proof. It can itself serve as a plan file, including for migration.py --check.

The score counts roots whose transitive spelling observation differs from both endpoint caches. The observation includes per-file function bytes and parser recovery. It makes no guarantee of type correctness, compilation or behavior. See MIGRATION.md for endpoint read masks, pinning and limits.

## Index contract

The integer rank is zero-based in a proposal space. Keep the same projections, certificate, implementation and --threshold for replay. A rank lookup reports accepted=false and omits the plan when the proposed order exceeds the certified peak. The reported proposals count is an upper bound on the number of optimal orders. Sampling draws independent global indices until success, with --trials default 64 and maximum 512. Exhaustion is an error. With ideal uniform draws, every optimal order has the same probability conditional on success. The Python seed is for deterministic experiments. Orders are drawn with replacement.

## Why the sampler works

Partition permutations by the last digit b of the certified nonempty core. Consider the subset X immediately before b. If direct and paired charges exceed the peak, that case is impossible. At equality all uncharged roots must hit. For each such root every old digit implies every new digit in X. In a charged pair i,j linked by z, selecting z forces j to miss, hence all new digits of i must be selected. Excluding z forces i to miss, hence all old digits of j must be absent. Propagate those implications from the mandatory core predecessors and back from b. Keeping only the resulting forced selections and exclusions preserves every optimum. An empty core uses one block with no distinguished digit.

On either side, for up to --threshold digits (default and maximum 17), compute all legal chain counts by partitioning each subset on its last digit. Subset sums of reward masks give every vertex cost. Reverse time and exchange endpoints on the suffix. Larger sides use all permutations. Multiply left and right counts for each possible X. If both are large, group by predecessor cardinality, multiplying by a binomial coefficient for optional digits. Select a block, optional subset and both side orders by integer division. Every permitted order occurs exactly once because the distinguished digit, X and both permutations are recoverable.

For the final check each root contributes from its first old digit through the step before its last new digit. Equal positions cancel. Draw a fresh global index after rejection to avoid bias between unequal blocks. The CLI verifies accepted orders independently at every prefix and by concrete spelling closure at one peak.

## Limits and controls

Construction has a 40 million operation guard, at most 512 file digits and 200000 stored blocks. The CLI accounts for proposal setup and final prefix scoring in space_work, with synthesis and final witness checks in certificate_work. Unranking, proposal event scans and interpreter overhead are outside these counters. Memory and acceptance may be poor even when a certificate is available. Tables may add cost without improving acceptance. Try --threshold 0 to omit nonempty tables.

In bounded local experiments on the five pinned pairs, exact acceptance was 68.7% to 91.3% with and without tables. A separate first-failure calculation gave around 1.54 × 10^237 optimal 151-file schedules. This implies acceptance around 1.78 × 10^−28 for uniform permutations of all files. The sampler requires no such prior count. On two earlier histories, tables raised acceptance from about 1% to 100%. These are ratios of order counts. No runtime comparison is implied.

Run tests with

    python3.13 -B -m unittest discover -s research/possibility -p test_order_space.py -v
