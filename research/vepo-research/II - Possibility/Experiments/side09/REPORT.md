# One unannounced dependency changes the optimal experiment

Suppose the observable bytes stay fixed but a deterministic Boolean score may depend on an unknown single choice, with unknown polarity, or be constant. This is exactly the real multilinear degree-at-most-one Boolean version of the released Foundations problem. From the vertex at zero every nonzero linear coefficient must move its value to the opposite bit. Two such moves together leave the Boolean range. Therefore only the two constants and the 2n signed literals remain. For n≥3 their answers on the n masks of weight n−1 are all distinct. Identifying all target answers is equivalent to identifying the hypothesis.

## Exact capacity

With queries of weight at most r≥1, the minimum worst-case deterministic adaptive count is the least k≥2 with

    n ≤ min(2r,2^(k−2)) + sum from j=3 to k of min(r,2^(k−j)).

For the upper bound on n, if 2r≥2^(k−2), the expression equals 2^(k−1)−1. A depth-k binary tree must distinguish 2n+2 hypotheses. Otherwise take h≥2 as the last j with 2^(k−j)≥r. Follow the constant-zero path, padding to k if necessary. At most hr distinct coordinates appear by query h. Every remaining positive literal must first separate from zero at a later query j where its bit is present. All those newly separated literals must fit within that query's opposite subtree, of capacity 2^(k−j). Summing gives the bound. This argument counts distinct coordinates by the cutoff. It does not assume a coordinate selected in both first queries has already been identified.

For achievability assign disjoint batches. The first two queries together use up to min(2r,2^(k−2)) coordinates, each at most r. Later batches have the listed sizes, stopping when all coordinates have been assigned. If the first two answers differ, only their union can contain the deciding literal. Its sign is fixed once its position is known. With at most 2r candidates one can split them evenly by selecting just enough candidates of the more frequent sign to leave floor(m/2) on that side when m survive. This costs at most ceil(m/2)≤r. Complete identification in k−2 more answers. If the first answers agree, the candidates are that constant and the outside literals of a single sign. Continue until a batch differs. Resolve such a batch by halving in the remaining queries. With no difference, report the constant.

## Adaptivity and verification

At n=6 and r=2, four adaptive calls suffice. A mandatory first empty call costs one more. Four fixed calls cannot suffice. The six columns must be distinct, nonconstant and pairwise noncomplementary. They have at most eight total ones. At most four singleton columns are possible, forcing four singletons plus two pairs. The pairs must be disjoint by row capacity, hence complementary. Five fixed queries work with the five singleton columns and one extra pair. The fresh Sol reviewer identified a second gap at n=10,r=2 with adaptive six, fixed seven and empty-first seven. See review.md.

The independent computation after a first query S tracks (a,b,c), the remaining literal counts inside and outside S and a surviving constant flag. Selecting x of the inside and y of the outside with x+y≤r yields children (x,b−y,c) and (a−x,y,0) according to agreement with the first answer. Ignore nonsplitting choices. The exact minimax DP needs O(n²) states and O(r²) split tests per state at a fixed radius. Full belief-set search agreed on every first query for n=3..6 at all positive radii below n. Fixed families were searched through n=5. After the initial table the capacity formula was recorded and independently compared to the recurrence across 887 pairs through n=64, r≤16. Largest case counts were 1,209 cached states and 100,464 split tests. Strategy replay tried every possible true function for n≤12 in the comparison grid plus (64,16). All answers and worst depths agreed.

This is a variant of [bounded combinatorial search discussed by Benevides et al., p. 139](https://bgw.labri.fr/2014/bgw2014-booklet.pdf#page=149), with a possible constant and unknown polarity. We make no priority claim. The result offers one limit on extrapolating the unrestricted rational linear lower bound to Boolean observations. It does not cover arbitrary unknown interactions, conditional missingness or arbitrary choice-dependent line contents. A useful next question is whether the same compression remains possible with two hidden dependencies.

## Replay

Python 3.13.12. No Vepo source change. Research Delta c79b78c288302b3704439df8ea4c6734a1cd63fc8156aa15ddedcca960e8c7ae, Git d6036f206787580a4b0f6d8548b43e1579589ecf. This is an exact synthetic follow-up to cover07, separate from the configured checks. Inference cost unknown. Evidence manifest 7e519cf9e6682075b0e413f3b5706dbb07c973aa91c6b631bc73f8cc8ee0c68b.

    E="$HOME/repos/vepo-research/II - Possibility/Experiments/side09"
    (cd "$E" && shasum -a 256 -c EVIDENCE.sha256)
    bash "$E/replay.sh"
