# Exact edit families at every score floor

The saved Python solver in research/possibility/floors.py optimizes the worst signed gain at each exact number of independently switchable edits. Each guarantee comes with the least packed attaining box. Query a hard minimum score by binary search. The frontier covers points missed by scalarized objectives (frontier27). Returning one witness per dimension avoids counting tied optimizers.

On four preselected combinations of pinned Vepo revisions the 90% score floors retained 226, 299, 478 and 733 independent hunk switches. Every switch combination gives a distinct source projection by exact suffix-language counting. Three masks per floor passed direct lexical rescans. No global mixture enumeration, parser, Rust build or quality guarantee for these new pairs. Scores measure net nonblank line growth. This illustrates a method for optimizing a stated proxy.

## Combining independent components

Use menus26's Boolean boxes and frontier27's three pivot cases. A bit can be fixed off, fixed on or free, with predecessor and successor propagation. SCCs with several bits cannot be free individually. Reject all uncertified higher-arity clauses. Remaining comparability components are independent. For n bits encode an objective as guaranteed gain times 2^(2n) minus its packed integer witness (upper mask above lower mask). Addition preserves the intended tie rule since independent components have disjoint supports. Negative values work with exact integer arithmetic.

Combining arrays A and B requires the maximum sum at every total index. Partition each into disjoint contiguous runs of nonincreasing first differences of the **encoded** values. In one run pair, beginning at the sum of their first indices, the best t additional switches use the t largest marginal increments. A decreasing merge preserves the order within each input so every prefix of the merged list is feasible. Every candidate split belongs to some run pair. Take the better result on overlaps. For lengths m,n with p,q runs we evaluate exactly qm+pn−pq candidate sums instead of mn. The additional scans inspect m+n entries. Lexicographic tie handling is part of this analysis. This method is exact even when neither complete profile is concave.

Compare [Axiotis and Tzamos on capacitated dynamic programming](https://arxiv.org/abs/1802.06440) and [Bringmann and Cassis on near-convex convolution](https://arxiv.org/abs/2305.01593). Few changes of marginal order differ from a uniform additive distance to convexity. Sol convolution_audit independently confirmed the greedy proof and warned about a one-sided competitor. One globally concave operand gives a maximizing Monge matrix A[j]+B[k−j] with monotone maximizing column. Our strong control merges slopes for two globally concave operands, uses monotone divide and conquer for one, and enumerates splits otherwise. SMAWK can improve the one-sided case further. No priority or general asymptotic advantage claimed.

## Measured work

For each row the same residual decomposition and exact witnesses were compared across the three product methods. Scans, preprocessing, discovery and source verification are separate. Candidate counts are sums evaluated, not runtime or instructions.

| Model | Quadratic | Whole-array hybrid | Run pairs | Scan entries |
|---|---:|---:|---:|---:|
|1,390 broad hunks|656,584|22,952|14,489|14,541|
|151 broad files|2,176|759|511|519|
|Relative 76|1,842|792|635|714|
|Relative frozen|857|227|227|263|
|291 hunks, 2→0|33,256|2,319|2,319|2,583|
|386 hunks, 4→2|77,178|7,141|7,141|7,953|
|583 hunks, 6→4|142,716|6,112|6,112|6,727|
|888 hunks, 6→0|323,514|11,423|11,423|12,466|

The 45.3× reduction in candidate sums on broad hunks is 1.58× against the stronger control. All four new pairs tie that stronger control. Alternating marginal adversaries at length 48 gave 1,728 candidates versus 2,304 quadratic, and pairing the oscillating input with a globally concave input took 1,176 versus 296 for monotone search. Sol's warning materialized. The number of residuals can still be exponential and integer widths grow with n.

Reachability initially dominated on broad hunks. A second version uses iterative strongly connected components and topological propagation in both directions. Its graph-step counter fell from 753,163 to 17,590 on that row. Six-bit files increased from 57 to 75. These counters cover different loop bodies and omit bitset widths. The previous implementation remains in scans.py. Both versions returned the same full tables on all twelve model variants. 29 synthetic transitive-closure comparisons also agreed.

## Floors and verification

| Pair | Endpoint bytes examined | Rules | Required | Guaranteed | Independent bits |
|---|---:|---:|---:|---:|---:|
|2→0|7,216,635|150|9,380|9,397|226|
|4→2|6,417,229|225|8,677|8,681|299|
|6→4|5,176,876|347|20,167|20,179|478|
|6→0|5,976,282|863|37,835|37,836|733|

Index 0 is 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b, 2 is 1837df17cdfa2d216028bc45863d659facb10549, 4 is 53193fa2cc5d39cda0a48a4d8ebea5c1c4f03a99 and 6 is ffd495f9758eaf8e1b1e7d9485b29f653b8d50e9. These are new pairings on the same repository history. Data overlap prior frames. Source acquisition and indexing are frozen in search14, with byte hashes rechecked. The four additional comparisons used 16 original menu closure solves, 307,881 residual visits and 972,851 clause checks. Every new floor used the ceiling of 90 percent of the best point score. Input pairs and the original eight controls are pinned by pins.txt, menus26 and frontier27. Seed 2728 gave 70 small exhaustive systems through seven edits. Seed 124 checked 496 generated convolution pairs and two adversaries.

## Replay

Private vfr-1219-possibility 64b4c88e78323e676995e40c4ae9eacb1998afc7c04661ae808335d22894244e from 7566b4219f4c7cba33d2f057d39e0fb6cc0dc4bf0d5324f360d5df98e4e6a7e3, base d6036f206787580a4b0f6d8548b43e1579589ecf. Verified three new paths at the saved ID by CLI and MCP, explicit slot sync and modes. Clean Vepo 2bb27f6. Python 3.13.12. Scoped configured check with changed.txt and one worker passed formatting only and warned about host Cargo.lock. No Clippy or Rust tests selected. All 30 direct Python tests passed. Inference costs unknown. Evidence manifest 57055486e7350d123e88a07392d8d8185df14493f13edc4263901000f60e7e80.

From the assigned Slot run bash "$HOME/repos/vepo-research/II - Possibility/Experiments/runs28/replay.sh" with adjacent frozen controls and optional verified search14 source cache argument. Replay script syntax checked, constituent programs executed separately. To preserve the real-rescan budget the full script was not additionally rerun.

Next move beyond an independent switch per edit. Can a small number of coordinated switches cover constraints that force many individual bits fixed while preserving guarantees and injective source outputs?
