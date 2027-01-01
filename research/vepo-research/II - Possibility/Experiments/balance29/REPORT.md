# Balanced edits with a guaranteed score and direct indexing

On 1,390 real hunk decisions at a floor of 36,284 net additional nonblank lines, the largest fully independent legal menu gives 1,022 bits. The primary balanced construction carries 1,094 whole bits and a later adjustment gives **1,095**. Each of its 1,097 varying edits is offered in exactly half the selections. One can decode any address without traversing earlier selections. The bits of the address need not correspond individually to edits. Growth is a test objective only. No claim of semantic validity, training benefit or build success.

## One exact extremum

Fix a Boolean box already certified legal under every recombination. Give it additive score s, center c equal to the mean over the box and threshold G. Require each optional bit to occur in half the selected points. Then every nonempty balanced selection has mean c. If c<G none exists. Otherwise **the unique largest balanced selection** consists of all points with G≤s≤2c−G. This band is closed under complement. Relative to it any balanced competitor adds only points of deviation above c−G. Centered sum must remain zero, so if any are added, strictly more must be removed. For c=G no additions are possible. This proof also covers an empty band at a lattice gap. It counts points with equal weight, without repetitions.

Independent Sol balance_bound checked the proof and gave two boundaries. The two-bit floor x+y≥1 gives the nonbox optimum {01,10}. With three bits and two inequalities x+y+z≥1 and x−y−z≥−1 both odd parity and the complement-passing family have maximum size four. Comparable balanced variables under implications must agree pointwise by monotonicity and equal means. One representative from each connected component of comparable varying variables forms an antichain in the SCC order. Thus without a floor the entropy ceiling for general coordinated choices is its width, attained by varying an antichain of SCCs and fixing strict successors on, all other variables off.

Here the floor-specific upper bounds restrict the underlying box to raw independent variables. For implication x→y with gains (1,−1), threshold zero, 00 and 11 can vary together, while neither one-switch legal raw box has the necessary mean. No unrestricted bound follows from the raw table.

## Algorithms

Compute the maximum doubled center for every independent dimension using runs28 with contribution twice the gain for fixed-on bits and once the gain for free bits. The same residual decomposition, deterministic endpoint tie rule and max-plus combination work. Fixing any free bit favorably weakly increases the center. No anchor. The largest dimension reaching 2G is an entropy upper bound. Use its maximizing box. This need not maximize band cardinality.

Orient each optional bit toward improvement, with absolute weight w, worst score a and total weight W. The polynomial P=∏(1+z^w) counts sums. Keep sums in [G−a,W−(G−a)] intersected with [0,W]. For each distinct positive w with multiplicity m, write R=P z^w/(1+z^w). Then R_j=P_(j−w)−R_(j−w), and logarithmic differentiation gives j P_j=∑ m w R_j. Start with P_0=2^(zero count), mirror at W/2. This takes O(W times distinct positive weights) integer operations plus input work, pseudo-polynomial with potentially long integers. Compare [Flajolet and Sedgewick on generating functions](https://algo.inria.fr/flajolet/Publications/book.pdf) and [Cover on enumerative coding](https://isl.stanford.edu/~cover/papers/transIT/0073cove.pdf). The synthesis here combines these methods with a certified edit box, balance and a hard floor.

For direct access merge light subtrees first by summed weight plus leaf count. At fixed sum order splits by increasing left sum, then left rank, then right rank. Child counts multiply. Order root groups by increasing sum. Complement reverses the ordered splits, the child ranks inductively, and the outer sum order. A zero-weight leaf has two opposite tied ranks. Thus rank r pairs exactly with N−1−r. For b=floor(log₂ N)≥1 keep the first and last 2^(b−1) ranks, still perfectly balanced. A single point in zero dimensions needs no bits. Raw indexer.py expects nonnegative integer weights and uses assertions for internal invariants. Limits apply before ordinary test usage, with no untrusted-input guarantee.

## Real comparisons

Git 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b → d6036f206787580a4b0f6d8548b43e1579589ecf for lexical hunks, 0bab9ae8f1c14d7ba657a4d8a75f4e496d6f5857 → 53193fa2cc5d39cda0a48a4d8ebea5c1c4f03a99 for 76 grouped decisions and relative17 native syntax receipts from da08006f934a3142fb8e39acf010a07976e8f49ea3644d661212d9481cd6bcde. Relative requires clean syntax on 34 changed files with clean endpoints, frozen also fixes seven out-of-scope paths to the old image. Floors rounded up against each policy's best point.

|Family|Percent|Independent bits|Center upper|Band log₂|
|---|---:|---:|---:|---:|
|Hunks|90|1022|1098|1094.823|
|Hunks|75|1112|1133|1132.949|
|Hunks|99|636|747|742.729|
|Relative|90|36|39|37.870|
|Relative|75|41|43|42.856|
|Relative|99|20|25|22.640|
|Frozen|90|28|31|28.611|
|Frozen|75|33|36|33.831|
|Frozen|99|16|19|14.632|

Prediction failed. The large 90 percent recovery clears 50 extra whole bits but misses within-two accuracy. At frozen 99 the selection even loses against the independent comparator. Post hoc tests registered in TUNE.md gave hunk 90 log₂ counts 1095.113 and 1094.762 at dimensions 1097 and 1096, and frozen 99 improved to 17.436 at dimension 18. Keep the better independent offer when appropriate.

For hunk 90 the primary root cost 291,489 recurrence slots versus 1,065,748 ordinary sorted subset additions. For relative 90 it cost 34,155 versus 13,685. These units differ, recurrence uses large multiplies by small factors and exact division. Across all cases the largest index used 72,431 stored coefficients and 1,823,191 recurrence slots in construction. No speed claim. Every coefficient matched the ordinary DP. Direct probes tested rank inversion and reversal. The menus26 record-language count or per-file image product certified injectivity throughout every enclosing box. All 12 example compositions passed direct lexical rescans and every covered eligible projection matched prior clean labels. No fresh native work. Seed 2901 checked 1,572,864 subsets over 24 four-bit trials and 54,727 points across 100 tiny cases. The two-floor counterexample used a separate 256-subset check.

## Evidence

Assigned private Delta 64b4c88e78323e676995e40c4ae9eacb1998afc7c04661ae808335d22894244e, Git base d6036f206787580a4b0f6d8548b43e1579589ecf, clean Vepo 2bb27f6, Python 3.13.12, no saved revision change. Run bash "$HOME/repos/vepo-research/II - Possibility/Experiments/balance29/replay.sh" from the Slot with adjacent studies and optional verified search14 and obligations11 caches in that order. Replay matched. I reran the full verification once, repeating the 12 materializations and tiny tests beyond the initial experiment counts. No additional instances. Unknown inference costs. Evidence manifest 771fe120a319d72b0ae99df915116f5480072f96b1d0152b08a372141d2ddb61.

Next compute the best center for unrestricted coordinated choices and test whether the raw bound is substantially exceeded on real source.
