# Packed evaluation and the cost of exact receipt consistency

Let T=2^d. Each receipt gives its sampled vertex and the free-coordinate mask of a stable terminal subcube, size s in {1,2,4}. From b retained receipts compute exact integer statistics for cube42 in O(bK+T) word work, O(T) auxiliary bits for fixed K=4 given disjoint-or-identical records. Deterministic exact single-pass consistency on arbitrary records requires Θ(T log d) bits worst case as d grows. No changes to Vepo cells31 871bfb34c3777eac96cbff4063d3a6e75b0b0d9380cdd6439c12641ade46f217, the motivating observation model.

## Reduction

Keep occupancy H and one plane per size including singleton plane S by enumerating submasks of free directions and XOR with each vertex. The leave-own-class-out prediction of cube42 (report 737e7934523b7e86d92129c2066b6670abae878e9ed1489ba0d069db32e30831) is

    B = ((¬H ∨ S) ∧ ⋀ᵢ H[neighbor i]) ∨ (Σᵢ S[neighbor i] ≥ ceil(√d)).

Removing a singleton leaves its own neighbors unchanged. Removing a hit nonsingleton removes a neighbor from each member and changes no singleton. For unseen vertices no removal is needed. Set V=pop(B), P_s=pop(B ∧ plane_s), h_s=pop(plane_s)/s. At supplied miss factor ρ the singleton statistic is

    V + Σ_s (1[s=1] h_s − P_s)/(1−ρ^s).

Supply paid sample count and thinning metadata separately. No Poisson draws or statistical guarantees tested here.

Let W be a power of two of order d and ≤d/2 for large d on a Θ(d)-bit word RAM. It divides T. Flip block index by XOR when 2^i≥W, else exchange alternating intervals of length 2^i by masked shifts. Generate masks by filling O(W log W) bits or exact division. Keep totals through T in a constant number of words. Reduce three equal-weight planes to parity and majority carry of double weight in five logical gates, decreasing total plane count once. At most one half adder per weight finishes the column. No carry escapes bit_length(d) since each lane sums at most d. Compare low bits upward starting true, AND when threshold bit is one, OR otherwise. Unequal higher bits decide and equal bits preserve the comparison. This equivalent ordering simplifies the proposed high-first comparator. O(d) work and reusable words per block. A popcount table by removing the low bit takes O(2^W) words and work if necessary. d=0 has one lane and vacuous threshold. This adapts [Kaser and Lemire bitmap threshold circuits](https://arxiv.org/pdf/1402.4073) to XOR-indexed neighborhoods with an estimator-specific removal identity.

For b≥T even input probes can cost Ω(b). On all duplicates of one singleton changing an unread record to a different unseen singleton changes h_1. This matches dense overall order. No Ω(T) claim for sparse or indexed inputs.

## Integrity

Partial occupancy and size checks miss a vertical edge splicing two occupied horizontal edges of a square. Keep each vertex's complete free label for strict checking and fail terminally on disagreement. A common vertex and identical free directions imply identical subcubes. Labels need O(log d) bits per vertex by storing at most two indices and presence, unlike the Python dictionary. Conversely choose m=T/8 disjoint edges for d≥3. At least Td/4 candidate edges remain each step since each chosen edge removes at most 2d. Divide by m! to get at least (2d)^m choices. Complete by singletons. Two such prefixes can be distinguished by appending a differing edge, conflicting only on the other prefix. Hence distinct memory states are necessary with no rereads or external storage. This elementary count avoids detailed [hypercube matching estimates](https://eccc.weizmann.ac.il/eccc-reports/2008/TR08-087/index.html). Fresh Sol review found the same separation and the d=0 control, plus baseline and placement risks. Lean targets include the removal identity and prefix injection.

## Evidence

Run python3.13 -B masks.py | diff - first.txt and python3.13 -B edge.py | diff - edge.txt on Python 3.13.12. Original d≥1 series seed 431219, 42 shuffled small and eight named cases agreed bitwise. Five strict errors and one permissive alias reproduced. The separate kernel extends through d=0 where the original would take the square root of −1. Five tiny controls checked exact rational reduction, lane boundaries and equality. Charged 240736 + 2694 of 600000. Each ingestion charges 4T/W map entries plus b records plus all expanded sizes including duplicates, twice in first harness. Packed model includes initialization, partner setup, 12 per two-plane local swap or 3 per indexed pair, coverage ANDs, counters, comparator and combination. Summary charges 8 per block as three popcounts, three intersection-counts, output count and aggregation setup. Direct counts short-circuiting neighbor probes. Sparse counts vote scatter, touched and fixed-neighbor candidate visits plus coverage probes. Counts omit generation, reference set conversion, assertions, machine arithmetic and allocation overhead.

Mixed d=11 W=64 took 1813 receipts, 3054 expansions and 128 map entries per build. It used 4663 carry operations plus 256 summary charges, against 5197 ripple plus the same summary, 19190 direct probes or 10534 sparse visits before totals. Three receipts at the same d needed 50 sparse visits. All pairs needed 2048 sparse visits. Over 42 small inputs both direct and sparse used fewer counted steps in aggregate than packing. Further possible optimizations from review include counting holes at high coverage and skipping scatter when h₁<r. Primitives have different costs and these are operation counts only. Next determine how much consistency state survives a bounded error budget on the whole decision.
Evidence manifest SHA-256 d2cc434755f6f736cc428f5db3be3588cef4d8a8fbf071e14be9c8cc649c5f72.
