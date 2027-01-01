# Signed optimization of visible source edits

Run from the Slot root using the [spectrum prerequisites](SOURCE_SPECTRUM.md).

```sh
python3.13 -B research/possibility/source_score.py
python3.13 -B research/possibility/source_score.py --price 0 --distance 426
python3.13 -B -m unittest discover -s research/possibility -p test_factored_query.py
```

The distance of a distinct visible change set is its **minimum** number of physical flips across admissible old and new realizations. A layer contains all change sets at one distance. The default is the first most populous layer. Every member has one vote. The default objective is mean symmetric difference from the layer plus 0.000300 times the labelled bytes changed. The population is constructed and says nothing about developer preferences.

Use `--price P` for a nonnegative byte price P in millionths. Let N be the layer size, f the per-occurrence vote counts, H the sum of symmetric differences and B the labelled bill. The score numerator is 1000000 H + P N B over a denominator of 1000000 N. Each selected occurrence j costs N − 2 f[j] units of H in addition to the constant sum of f. Among primary ties choose the **larger** B to give the endpoint approached from lower prices. Multiplying the integer numerator by one plus the maximum possible sum of bills and subtracting B implements this rule exactly. `ties` counts visible edits after this secondary choice. For a hard byte limit see [budgeted consensus](SOURCE_CONSENSUS.md). A linear price can skip the best feasible point.

Alternatively supply `--weights file.json` with the same `mapping` as the source model and a `weights` array of signed integers, one per occurrence in source instance order. The output gives the required length in `occurrences` for the default query. In this mode the score is the sum on selected occurrences and every minimum counts. An optional `--model` chooses a different input. The output `xor` is one winning set of zero-based occurrence indices. Its independently pinned physical pair, changed paths and reparsed source are checked. No claim about compiling, executing or testing the generated software follows.

## Method

1. Compile the existing deterministic visible projection, delaying arithmetic. A derivation consists of a distance shift, a mask of positive visible representatives and independent factors. A product concatenates the lists. At a disjoint sum pull out the common mask and multiset of equal factors by distributivity. Identical coefficients alone cannot identify common labelled factors. Combine remaining products in order of increasing span. Preserve the distinct proof identities when sharing coefficient arrays.
2. Group k disjoint binary factors with singleton branches of relative degrees 0 and s. Their count polynomial is (1 + t^s)^k. For s positive, degree rs has binomial(k,r) choices and each upper branch occurs in r/k of them. For s zero all 2^k choices coincide in degree and each branch has half the votes. Reverse the desired coefficient, weighting each split by the opposite child count. Apply each group total to its own branch masks. Complemented aliases receive N minus their representative's frequency.
3. Reuse the reached degrees for each signed query. A complemented alias adds a constant and negates its weight. For an independent group choose the r smallest upper-minus-lower differences. A strict inversion would improve by exchange. At the cutoff take h of a tied block of size u in binomial(u,h) ways. For zero step choose every negative difference and double the count per zero difference. Grouping requires unit multiplicities per branch. At a product minimize over degree splits, multiplying child counts. Sum counts across all tied splits and disjoint alternatives. The projection has one derivation per visible edit, so this induction counts visible minimizers exactly. Retain one mask for recovery.

The direct solver dispenses with ranks. Reuse a `Slice` and supply a fresh `Budget` to each `minimize` call. The price pass visits demanded states and product splits plus label translations and group sorting. Memory includes degree arrays, counts and witness masks. Elimination width can make compilation exponential. Limits include 200000 proofs and factored nodes each, 160000 arithmetic gates, two million coefficient slots and demanded states each, 8192-bit counts and periodic memory checks. A guard returns `unknown`. Population size, count of operations and source verification work are separate quantities.
