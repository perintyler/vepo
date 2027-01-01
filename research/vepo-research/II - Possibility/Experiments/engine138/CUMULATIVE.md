# Minimize total misses while keeping the best peak

This private solver imports each differing Rust file under crates exactly once. As in MIGRATION.md, a spelling lookup misses when its observation matches neither cached endpoint. Cumulative cost adds these misses over every prefix. Revisiting the same intermediate observation still counts. Intermediate source may be invalid. The proof covers this observer and these file choices only.

From the Slot with MIGRATION.md dependencies available

    proof=$(mktemp)
    python3.13 -B research/possibility/cumulative.py --all > "$proof"
    python3.13 -B research/possibility/cumulative.py --all --check "$proof"

Use --pair 021 or --refs OLD NEW for one pair of trusted full IDs. Supply --plans research/possibility/migration_plans.json to reuse and verify peak plans. The default synthesizes these first. A plan must prove the peak exactly. Each result includes an attaining file order, the miss count at every prefix and ordered lists of integer block masks. The checker rebuilds the source projections and verifies the certificate without running order discovery. Use the same implementation and input revisions for replay. The deterministic block sequence depends on the boundary traversal and selected supports.

## Results

|Pair|Files|Peak|Total with initial peak plan|Minimum total|
|---|---:|---:|---:|---:|
|402|46|1326|30415|27733|
|513|56|1142|30586|24630|
|604|80|1259|43773|39138|
|615|73|1155|37702|33302|
|021|151|2317|197587|161967|

Repeated best insertion preserving the peak also reached all five minima. This implementation proves them. On 021 synthesis used 4788 local subset table states, 14288384 charged score terms and 6088673 projection terms. Replay used 420 states, 2314260 score terms and 742354 projection terms. Counts exclude interpreter work. Peak checks, initial peak search and graph visits are recorded separately. No runtime comparison is implied.

## Certificate

Use the critical transition from ORDER_SPACE.md. Every peak-optimal permutation has a last core digit and a set of predecessors allowed by the implication bounds. Relax any remaining implications. Enumerate placements of optional digits. A free digit whose singleton and complementary singleton both cost zero has zero marginal everywhere by submodularity. Place it at the beginning without increasing either objective.

For a fixed boundary minimize cumulative cost independently on the predecessor set and the reversed complementary suffix with endpoint masks exchanged. Each side charges its nonempty prefixes. The two sides account for every interior prefix exactly once. Take the minimum sum over all allowed placements as a lower bound. Accept an optimum only when the complete witness reaches this lower bound and the certified peak. A lower bound can fail to be attainable.

### Separating a large common support

For large predecessor domains try the most frequent old mask restricted to possible predecessors. Use its digits C only if all are mandatory. Let O contain all other possible predecessors. Write z for the largest marginal of any outsider in any singleton C context. Prove

    f(O union T) − f(O) ≥ z |T|     for every T contained in C.

Moving the first misplaced outsider b to just before the first C digit cannot increase total. Suppose the crossed run consists of the first r digits of C, forming T. The difference in prefix sums equals the sum of the b marginals after each successive run prefix minus the marginal of adding T after the earlier outsiders and b. Diminishing returns bounds the first sum by rz and the subtracted term below by f(O union T)−f(O). Repeating gives an unconstrained total optimum with outsiders first, for every subset of available outsiders. This preserves a lower bound even if the new order would exceed the peak.

### Proving block order locally

Restrict a segment to its fixed start and optional domain. Discard already triggered old masks and unreachable new masks. Strip whole-domain terms. A positive whole-domain activation contributes on every nonempty prefix, a whole-domain reward only on the last. Restore these constants and the fixed start cost when summing.

On the normalized submodular function g, each ordered block has slope equal to its incremental cost divided by its size. Require nondecreasing slopes. For every subset T in a block with earlier union P and slope a, check the residual

    g(P union T) − g(P) − a |T| ≥ 0.

By diminishing returns, g on any set is bounded below by its initial value plus the sum of these local increments on its intersections with the blocks. Grouping an order stably by block minimizes the sum of its modular slope terms at each prefix size. Each nonnegative residual along a projected order must occur at least once in the original, and residuals vanish at empty and full blocks. The grouped order attains the additive bound, so grouping cannot raise the total. Solve each block by exact subset sums and a last-digit recurrence. Reuse identical projected tables.

For the separation inequality these local conditions lower-bound g at every cardinality by the polygon through block endpoints. Test the required line at each endpoint with the activation added, including a final check subtracting the whole-domain reward. All comparisons use integer or rational arithmetic.

Discovery starts from backward greedy and computes a lower convex hull of observed prefix costs. A subset below a block chord can be moved to the start of its block, strictly lowering the hull. Local descent searches for such subsets on large trial blocks. Every accepted block still requires exhaustive local verification.

## Limits

This is a sufficient certificate. Loose peak bounds, missed separations, incompatible peaks, too many optional masks or large blocks may prevent an answer. The guard limits include 17 digits per table, four million table states, 100000 boundary options, one million block entries and 1000 repair rounds per segment. The CLI reports failure on a failed proof. Run local tests with

    python3.13 -B -m unittest discover -s research/possibility -p test_cumulative.py -v
