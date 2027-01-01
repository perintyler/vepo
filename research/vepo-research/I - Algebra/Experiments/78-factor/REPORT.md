# Two independent output regions never require interleaving

**Theorem.** For target A_i B_j on two independent bits, a cheapest exact plan exists with all tests of i before all tests of j, even allowing unlimited repeated reads. The plan concatenates fixed words (header H>0) and arbitrary bit-selected pairs (header T≥H). Charge all stored tokens positive additive weights. Empty words are allowed. The observation is the final word at every assignment, excluding access order and effects. A grouped optimum is computable using sparse alignment with continuation costs. The proof below is for two names. The analogous arbitrary-name claim remains open.

## Two principles

For a fixed target, minimizing total cost equals minimizing headers minus weight of literal-only text. Indeed twice the uniform expected emitted weight is stored token weight plus literal-only weight. This uses no independence of repeated reads. Consequently a replacement that preserves the function and does not increase header costs or decrease the total literal-only weight suffices. An inessential name can first be specialized to constants. If only one name remains the grouping claim holds.

A useful special case: a pure j block followed by a pure i block can be reversed without cost increase if their word function is also a product in i,j order, even in the free group. Write U_j V_i for these block outputs. Then U_0⁻¹U_1 commutes with V_1 V_0⁻¹ by comparing the four products (the right ratio changing j must be independent of i). If either block is inessential reduce it to a literal. Otherwise both ratios are powers of the same reduced group word by cyclic centralizers as in 67. A mixed first ratio has a negative initial and positive terminal letter. A mixed second ratio has opposite signs at the ends. These cannot commute: powers of a cyclically reduced word have the same endpoint sign pattern or its inverted reversal, and powers of a non-cyclically reduced word have the same conjugating ends. Neither mixed form can commute with a pure power. Hence the U words are prefix-comparable, the V words suffix-comparable. Remove the shorter U prefix and shorter V suffix. The residual optional words commute, so exchange their order. Retain each shorter word as one literal if its original block had literal stages, since its weight includes all those stages. Otherwise absorb it into its new adjacent test. This uses at most the original header budget and retains the required literal weight.

## Locate a crossing

Take any competing plan. At a cut let f be the number of emitted literal tokens before it, p_i the total length emitted by first-name tests at bit value i in the prefix, q_j the analogous second-name quantity. Track

    z = f + max_i (p_i−|A_i|) + min_j q_j.

It starts nonpositive and ends nonnegative, since the total output lengths are |A_i|+|B_j|. Advance one token at a time, advancing each arm independently inside a pair. The integer z changes by zero or one. Split at zero, calling the prefix R and suffix S. Rename bit values so the maximum and minimum are both attained at zero. Then R(i,0) is a prefix of A_i and S(0,j) is a suffix of B_j. Both are exact at 00. Write

    A_i = R(i,0) D_i,      B_j = E_j S(0,j),      D_0=E_0=empty.

Let m count j tests in R and n count i tests in S, including partial tests. Call them crossed. If n=0 then D_i is always empty by length and similarly m=0 implies E_j always empty. Specialize R at j=0, S at i=0, and concatenate R(i,0), D_i, E_j, S(0,j). At most one new i test for D and one j test for E suffice. Keep all original literal pieces literal. Constant chunks from crossed tests may join any neighboring literal or be absorbed into an adjacent remaining test, even across the cut, without costing an extra stage. If the entire plan becomes constant one literal suffices.

At a stage boundary the m+n removed tests cover these corrections. For a split i test, the D correction merges with the retained i fragment ending R. The crossed i fragment in S offsets the split charge; E is paid by a crossed j test if needed. Reverse for a split j test. For a split literal, the split costs H. If at least one crossed test remains after paying corrections, it pays this charge. Without crossings rejoin the literal. It remains to handle one crossing or one of each.

## When the cut splits a literal

One crossing means all tests already occur in grouped order or there is one reversed pair of pure blocks between grouped outer blocks. For example if a single j in R precedes some i tests, n=0 ensures everything thereafter is j-only following the last i. The reversed middle is separable in the free group by cancelling the pure outer blocks. Apply the principle above. The other orientation follows by reversal.

For one crossing each, suppose both corrections are nonempty in some branch, or the header argument already suffices. Remove the outer pure i and j blocks. The remaining equation has form

    Y_j F_i G_j X_i = a_i b_j,

where Y and X are the crossed tests, F_i ends with the left literal fragment and G_j starts with the right. The removed outer blocks are actual prefixes of A_i and suffixes of B_j by the cut properties, so a_i,b_j are words. Specifically

    a_i=Y_0 F_i D_i,    b_j=E_j G_j X_0.

For each i, Y_0 F_i is a prefix of Y_1 F_i: it is a prefix of a_i and no longer than Y_1 F_i. Thus Y_1=Y_0 y with y nonempty (its length is |E_1|), and F_i is a prefix of y F_i. Both F words are prefixes of the periodic word y repeated forever. Symmetrically X_1=x X_0 with x nonempty, and the G words are suffix-comparable. Store Y_0 and the shorter F together as one literal, then a single i test for the remainders of a_i, a single j test for the beginnings of b_j, and the shorter G with X_0 as one literal. This retains at least the original fixed weight of F and G including both split fragments. If either F or G had an internal test, the old budget includes 3T+H, enough for 2T+2H. If neither did, the reversed middle consists of pure blocks, already handled. This exhausts all possibilities.

Fresh Sol contiguous derived the one-crossing cyclic argument and Sol cut_audit checked the header and two-crossing argument independently. For related periodic normalization and output order see [Boiret and Palenta](https://arxiv.org/abs/1606.03758) and [free-group output transducers](https://arxiv.org/abs/2001.03480). The result here concerns cost-preserving removal of arbitrary interleaving under a two-region promise.

## Algorithm

Cut any grouped plan at a stage boundary separating its names. The left output length differs from |A_i| by a constant d independent of both inputs since the right output depends only on j. Thus d can range from minus the common suffix length of A_0,A_1 through the common prefix length of B_0,B_1. Each such d gives precisely the target words with that common text transferred between regions. Optimize each side independently via 76. Taking the smallest sum is exact: every sum yields a feasible plan and an optimal grouped plan itself has a stage boundary of this kind, assigning any intervening literal wholly to one side.

Build a suffix index for the reversed longest left sides and one for the longest right sides. Every candidate side is obtained by trimming equal lengths from both rows. Reconstruct only the winning sides. For total input N and r matching position pairs in the two extended comparisons, O((N+r)log(N+2)) expected token operations and space, including the scan over possible shifts. As in 76 dense repetitions may make this unattractive.

## Replay and limits

Guarded op 3220 from df69e260438f1a0bbdcef6dbffa618e0485e6dac9aafbaf685f2bccf9a591eef to e268bcc0a3077f2eddaa5a22641b1c256c0c2035f121a973c2768dc2f557fb91. CLI and MCP clean 2bb27f6. Explicit sync. Audited 155 retained and three new paths by bytes and executable flags and verified saved MCP digests for additions. Scoped vepo check ran formatting only, with lockfile advisory. Direct Python 3.13 suite passed 84 tests (direct.txt). Use saved research/delta-algebra first on PYTHONPATH plus the same provider modules as in 77. Run oracle.py and panel.py with python3.13 -B -P. Both replay outputs matched.

* Exploration search.py seed 780 found 154 interleaved optima among 6,000 trials. Each tied a grouped solution. cross.py's filter discarded every example, so full.py retried the same 100,000 seed 781 skeletons, probing 7,246 without a counterexample.
* oracle.py exhausted 2,401 four-word tables over binary words through length two and sampled 2,000 more (seed 782). All 4,401 matched 75's unrestricted optimum and all assignments. 1,136 selected plans used over two reads.
* panel.py split 50's Git proposal lists at their stage midpoint. Tied decisions within each half. Both bits retained even in singleton regions for raw baseline cost. Verified all four outputs and unrestricted optimum in all 71 cases. H=T=41 and line weight four plus bytes. Against storing both arms of each region whole, modeled cost fell 504,532 to 297,137 in aggregate with 68 wins. Reads fell 142 to 126 overall, increasing on seven files. Search in 75 used 818,235 pair cells and 6,261 expansions. Sparse indexes used 35,279 matches, 262,814 nodes and 295,032 visits. These are distinct operations, no time inference. Provider read 1,591 blobs, 48,886,358 bytes. Panel admitted 1,999,775 candidate bytes and 399,992 alignment cells. Decisions are synthetic over real snapshots, no observed savings to human review or deployed builds.

Next test the cut argument and grouped optimization for many regions. Vepo telemetry showed no new failures. Repeated per-path reads for retained paths remain an opportunity for one immutable tree comparison with mode information.

Evidence manifest SHA-256 442baa3aca7ace89377ff3517e07d69523da313fe371ea9c1bcfdc65bbfa9aa2.
