# One line separates independent and coupled edits

A fixed rank in a file assembled from explicit complete-line alternatives can encode hidden weighted bit with only two blocks per bit. Every OBDD order can require exponential size. Yet any single-rank query of this form, with arbitrary repeated bits, admits an exact histogram and budgeted frontier in polynomial arithmetic work in the explicit input and numeric budget. The query can also reveal the exact set of influential bits, even if all one-bit histograms are identical.

## Argument

Let n be bits, t blocks, E listed lines, R the lesser of the rank and E+1, B the nonnegative integer budget. Each block choice is controlled by one bit. P/F are per-line labels and U means missing. A bit selects a single additive charge and signed gain across all its occurrences. Preserve the smallest original mask when tied.

With one occurrence per bit a source-order decision graph tracks just the remaining distance and terminal verdicts. With two, emit one filler per selected bit, then in reverse order one marker per bit carrying that bit as a verdict. Append F to both final variants. Rank n+1 reads bit w for Hamming weight w>0 and gives F at zero. For n=8m any first 4m queried bits contain at least m indices in [a,a+4m] for a=m or 3m by the size of the union. Vary those m bits among patterns of weight floor(m/2) and fix the others to make prefix weight a. A suffix of weight i−a exposes any difference at index i. Hence at least 2^m/(m+1) residuals occur in every order.

An existing line has a unique supplier block, variant and offset. Fix the supplier bit, including its effect on all earlier blocks. Every other bit contributes one of two aggregate prefix lengths. Each possible line yields a disjoint guarded equality on their sum. A bit's length contributions are constant between its occurrences. Cover those intervals with nodes of a segment tree over suppliers, omitting its own occurrence leaves. Each leaf path extends by every other bit exactly once. Share the prefix DP at a node between both children. Keep unconditional counts per length and one winning gain and tie mask per length and cost. Nonnegative lengths and charges allow truncation, and a common disjoint suffix preserves ordering. At each leaf add the fixed bit once. Subtract existing answers from 2^n to recover U.

For D=O((n+t) log(t+2)) stored extensions, arithmetic work after labeling is O(n+t+D R(B+1)+E(B+1)) plus sorting final costs. Depth-first storage is O(t+D+R(B+1) log(t+2)) cells. Counts and masks can need n+1 bits. A length change may affect every later supplier. The prototype rebuilds. Numeric budget matters because powers-of-two gains and equal costs can give exponentially many nondominated totals.

For exact support, couple two suppliers, one in each world where a target bit changes. Include a missing sentinel at the end. Enforce both supplier guards while giving every other bit the same choice in both worlds. Paired prefix lengths below rank suffice. An unequal valid pair witnesses dependence, and every disagreement yields such a pair. Space is O(nt+R²) cells and work O(n²(t+1)²R²) for positive n. The smallest counterexample to marginal screening has rank 2, x choosing empty or F, y choosing PF or FP. Both marginals are balanced and both bits essential. PROOF.md gives details.

[Prior work on hidden weighted bit](https://arxiv.org/pdf/1601.00501) includes Bryant's OBDD obstruction and Bova's disjoint case partition. [Offline dynamic knapsack](https://codeforces.com/problemset/problem/601/E?locale=en) and [interval decomposition](https://algorithm.tamnd.com/divide-and-conquer-on-queries/) are precedents for the sharing method. This synthesis ties those ideas to a physical line-rank operation, including repeated owners, missing results and paired support. No priority claim.

## Tests

All 93 exhaustive cases matched verdict counts, complete budgeted frontier and exact support for 34,702 masks (6,300 P, 15,906 F, 12,496 U). Tested separate supplier DPs and shared traversal. The paired solver visited 4,577,778 transitions. Truth-vector MTBDDs were small at these scales. Optimizing the maximum residual count over all chains of subset cuts gave widths 4, 8, 12, 17 at n=4,6,8,9 for hidden weighted bit. At n=12 forward and reverse MTBDDs used 238 and 205 nonterminals.

At n=64, shared traversal used 768 extensions and 74,026 visits versus 8,064 and 563,438 for supplier-by-supplier recomputation. At 128 bits, 386 input lines, 1,792 shared extensions, 281,738 visits, peak 165 combined cells per table and 38,092 cumulative retained score cells sufficed. Separate extension count 32,512 is analytical for 128. Both sizes matched the closed form 2^(n−1) passes and all Pareto points (w,w,2^w−1) for w from 1 to 8 with unit scores. No timing claim.

Real inputs are the same 12 line groups as cut01 on crates/vepo-direct/src/source.rs. The initial query at line 231 for fn lookup depends only on bit 1. That holds even with six repeated bits. Exploratory end-rank tests use equality with the corresponding endpoint's final brace line. Both depend on bits 1,3,4,5,6,8,10,11.

| Rank | P | F | U | Best eligible mask | Cost | Gain | Paired visits | Shared search visits |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|408|208|3632|256|854|6|15|711118|3342|
|482|112|256|3728|3702|8|16|745614|3324|

Two blind Sol reviewers supplied independent proofs and qualifications. Luna confirmed counts and supports. Its first winner ignored eligibility. A corrected independent enumeration confirmed both winners among 190 and 81 affordable passes. A local repeated mask was first expanded incorrectly and corrected before saving the projection. See REVIEW.md. All 36 native Vepo span reads on six files matched the exact bytes including blanks, missing lines and the mixed winners. These are text fixtures, without a compilation or merge claim.

## Reproduction

Git d6036f206787580a4b0f6d8548b43e1579589ecf and starting Delta 576b0422202e751e05e6706fedef85f3e2cd4a0bf59c0fbbbfffbd72b1d4dc4a. Parent b24870847a048fcb95fd0b3ae4581b6907d37e362991baccae028b8c090194f5. Saved vfr-1219-possibility c79b78c288302b3704439df8ea4c6734a1cd63fc8156aa15ddedcca960e8c7ae. Python 3.13.12 and clean Vepo 2bb27f6. Eight direct tests passed, four per cycle. Configured Rust gate queued separately pending load recovery. Unknown model and peak memory costs.

    E="$HOME/repos/vepo-research/II - Possibility/Experiments/rank02"
    (cd "$E" && shasum -a 256 -c EVIDENCE.sha256)
    bash "$E/replay.sh"

Run from the assigned Slot. Requires frozen cut01 evidence manifest 4ae3f8adc6ebe832fd37418d77eeb1e32f996d91dac018ee5596e0e50d95b1c9. Current manifest SHA-256 8738e155d7d824af0117ec81230053de59c2bd4b991d2d2e127366045f499db2.

Exact dependency discovery here can dwarf optimization. Can we recover all pivotal counts in a single paired computation?
