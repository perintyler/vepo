# Many line tests, few independent shifts

## Structural result

Fix a file assembled from explicit lists of complete lines. Each block chooses its zero or one list using one of n possibly recurring bits. Test any collection of positive absolute ranks by a predicate on the line at that rank. Any present failure gives F. Otherwise any missing line gives U, and the remainder pass. The code tests exact equality. Let d be the rational row rank of the linear parts of all potentially supplying block start offsets, together with total file length. For fixed d the number of tests does not enter the exponent. Exact aggregate counts and the budgeted passing Pareto frontier take polynomial arithmetic work in explicit input length and numeric budget. When d is unrestricted even P feasibility is NP-hard and counting P is #P-hard, with alternatives of just one or two lines.

Each start offset equals a constant plus a sum of per-bit line-count differences from earlier blocks. Bound the interval that each variant could cover using minima and maxima conditioned on its owner, keeping a superset of all suppliers. Extract d independent rows from these offsets and total length by exact elimination. A shift is the vector of those d linear forms. Equal shifts imply equal values of every needed affine form. One representative assignment per reachable shift suffices to recover them, including their constants.

Within a shift, inspecting every candidate variant at its fixed start turns a present failure into a forbidden value of that variant's owner bit. Combining these unary exclusions exactly describes nonfailure **on that shift**. This also handles conflicting tests. Every failed rank has an actual supplying variant that is forbidden, and any chosen forbidden variant supplies a failing rank. Total length determines whether some requested line is absent. A second DP restricted by the exclusions counts each requested shift, reusing one run for all shifts with identical exclusions. Subtract nonfailures from 2^n to count F. Within a length tuple and cost keep maximum signed benefit, then smallest mask. Every future choice is common to those prefixes and disjoint in bit coordinates. Nonnegative charges justify budget pruning. Reserve P for cases with no missing ranks.

Let E count all listed alternative lines, t blocks, Q tests, B budget, Z reachable shifts and G distinct surviving sets of unary restrictions. For any partial assignment in the DP, setting every remaining bit to zero realizes that shift in the full unguarded problem. Thus every layer, even under guards, has at most Z ≤ min(2^n,(E+1)^d) distinct keys. Each coordinate is an actual prefix length less a fixed constant. After labeling and exact basis selection, bounds and tests cost O(tn + Q log(Q+2) + Zt(Q+log(Q+2))) in a unit line-comparison model. The DPs cost O((G+1)nZ(d+B+1)) expected arithmetic and tuple operations plus final extraction and sorting O(Z(B+1)+B log(B+2)). Rolling storage is O(Z(d+B+n+1)+tn+Q) cells beyond file data. Counts and masks take O(n+1) bits. Binary-encoded huge budgets keep the usual pseudo-polynomial limitation. A label-only change preserves the first DP if tests stay at the same ranks, but can change all guards. This prototype rebuilds.

## Limits and closest methods

The DP resembles [multidimensional integer programming by cumulative sums](https://arxiv.org/pdf/1707.00481). The file-specific step discovers coordinates and reduces an unbounded list of tested positions to a shift-dependent family of unary restrictions. This extends the disjoint supplier approach of rank02 to a simultaneous conjunction. It does not enumerate the joint vector of all individual verdicts. The bound is XP in d. The implementation can perform poorly even on a tautology. No absolute novelty claim.

An independent Sol reviewer verified the argument and gave the following parsimonious reduction. Concatenate one gadget per 3-CNF clause. Each of its three literals emits one good line when false and two when true, using the underlying variable with polarity. Follow them by one fixed bad line then three filler blocks with complementary lengths. Each gadget has length ten. Local rank four is good exactly when the clause is true. Requiring it in every gadget preserves satisfying assignments one for one. A guard literal shared across all clauses also gives always-feasible optimization hardness by rewarding the guard assignment that disables this escape. The gadget then uses four literal blocks, width thirteen and rank five.

One-dimensional shifts need not give small OBDDs. Use the rank02 hidden weighted bit file on n bits, then append k guard blocks with n+1 identical lines per alternative. Each guard emits only F or only P according to a fresh bit. Rank n+1 checks hidden weighted bit and ranks 2n+2+j(n+1), 0≤j<k, check every guard regardless of prefix weight. All required shifts depend only on that weight. Fixing all guards true recovers the all-orders exponential OBDD obstruction. At n=48, k=32 the search over 2^80 masks used 49 shifts, 48 guard patterns, 236,453 DP visits, 3,233 line probes and 30,537 cumulative retained score cells. Exactly 2^47 pass. Unit weights and gains on original bits and zero scores on guards gave all eight expected frontier points and a directly verified winner.

## Evidence

68 exhaustive cases with 25,684 masks, 1,617 P, 930 U, 23,137 F. Zero discrepancies against direct concatenation and exhaustive Pareto optimization for both shared and separate guarded DPs. Four unit tests passed, including a direct formula comparison. Raw DP visits include score candidates. MTBDD counts are forward and reverse nonterminal nodes from truth tables.

| Real test | d | Shifts | P / U / F | Shared / separate visits | Probes | MTBDD | Winning mask |
|---|---:|---:|---|---|---:|---|---|
|Both brace ranks|2|64|0 / 384 / 3712|440 / 2684|122|16 / 15|none|
|103 head tail lines|2|64|112 / 0 / 3984|1528 / 1732|336|15 / 15|3702|
|92 mixed tail lines|2|64|96 / 0 / 4000|2820 / 4316|492|18 / 18|2902|
|All 482 head lines|8|256|1 / 0 / 4095|782 / 823|114088|12 / 12|over budget|

The two brace tests separately admit 208 and 112 passing masks but have no joint pass. All three target spans agreed with native Vepo reads and exact full bytes, including both eligible winners. These are source observations only. The 482-line control spends far more effort discovering restrictions than optimizing. A second adverse control encodes eight tautologies yet still uses 256 shifts despite a reduced diagram with zero nonterminal nodes.

## Replay

Git d6036f206787580a4b0f6d8548b43e1579589ecf and input Delta 576b0422202e751e05e6706fedef85f3e2cd4a0bf59c0fbbbfffbd72b1d4dc4a. Vepo 2bb27f6 clean, Python 3.13.12. Pinned mixed projections at c79b78c288302b3704439df8ea4c6734a1cd63fc8156aa15ddedcca960e8c7ae. The algorithm is in the private experiment only. Manifest SHA-256 b15196091bac57eaa8c8ba73f4a152b021d397c026bf8fa4b7baec430afc1fbb. Requires frozen cut01. No timing or memory measurements.

    E="$HOME/repos/vepo-research/II - Possibility/Experiments/suite04"
    (cd "$E" && shasum -a 256 -c EVIDENCE.sha256)
    bash "$E/replay.sh"

Can we detect and remove irrelevant dimensions before enumerating shifts while retaining an exact certificate of every discarded observation?
