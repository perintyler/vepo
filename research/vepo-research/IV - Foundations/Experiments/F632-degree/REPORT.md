# The boundary degree controls correction of local errors

Saved 73985ad44d7e951bf312e98fe50c780941b081c72436d43e572b4396f12c8edc, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 5905ef4933dcd55886f1bc4fe42cdc4a2c71869d3c0427ba7348a10c05df6fde.

Observe comparison masks on a graph G over n≥3 ordered snapshots. Each binary label has one change. At most Δ edges incident to any vertex may report incorrect masks, with no global bound. The target is all transition gaps, equivalently all clean differences. Initial binary values stay undetermined. Compare [cut majority for corrupted rankings](https://proceedings.mlr.press/v119/agarwal20a/agarwal20a.pdf). Here the change family restricts relevant cuts to intervals, and the exact adversary is a deterministic degree budget.

**Theorem.** Every clean gap tuple is uniquely recoverable iff for every nonempty consecutive interval of interior positions, some vertex has at least 2Δ+1 observed edges crossing its boundary.

Two different placements of a transition disagree on exactly the interval between them up to complement. Hence the corresponding differences disagree on its boundary. If both explanations fit then each vertex sees at most 2Δ disagreements by adding budgets. Conversely a deficient boundary is bipartite of maximum degree ≤2Δ. Split its edges into two groups of maximum degree ≤Δ. For instance pad both sides to equal size with isolated vertices and then add edges allowing parallel copies to make the graph 2Δ-regular. A perfect matching exists by counting neighbors of every subset, and iteratively removing perfect matchings gives the split. Handle zero degree directly. Shift one cut to realize the boundary and pick observations matching one hypothesis on the first group, the other on the second. All other labels can be fixed. Sol independently obtained this criterion.

## Sharp star decoder

For Δ≥1 even the full graph fails at n≤4Δ since a balanced interior interval has both sides of size at most 2Δ. For larger n at least 2Δ+1 stars are necessary by taking an unanchored interior singleton if fewer stars are bought. This many suffice. Fix an anchor a. For each other anchor b estimate its difference from a by majority over n two-step routes through all vertices, with self comparisons zero. The two direct copies can both be bad but at most 2Δ votes are corrupted by the combined incident bounds. For each nonanchor, vote through the anchors using their recovered differences from a. At most Δ of those votes are incorrect. Each vote is a mask so one may take a majority by equality. Finally validate the single-change condition and compare recovered and observed masks at each vertex to check feasibility. Runtime linear in star panel size with mask operations. For arbitrary identifying graphs one may test each cut separately per bit within degree budget, then check joint discrepancies. This remains polynomial.

## Checks

Python3.13.12 -B -P offline.py. All 1024 graphs at n=5, Δ=1 tested against direct single-label corruption families. Exactly two seven-edge graphs and no smaller graph identify. Total boundary counts ≥3 gave 48 false positives, including the clique on the first four vertices. Every one of 1040 three-star decoding cases returned the clean differences. 482576 units including replay. Inference unknown. Next minimize the number of observations, allowing arbitrary graph panels.
