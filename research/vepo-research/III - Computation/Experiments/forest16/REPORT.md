# Strictly above one quarter at every witness width

Let B be the additive nonnegative reward of any integral witness plan certified between revisions. Reuse from one request to the next saves a calculation while retaining independent input acquisitions. Each witness has a fixed nonnegative byte size and costs one entry. Assume at most one request per identity per revision, cold start, no prefetch or external copies, bypass allowed and current operands separate. For arbitrary common byte and entry caps, the ordered optimum is at least

    B / (4√3 − 3) ≈ 0.25457 B.

There is also a deterministic construction attaining **14B/55** with O(n+m log(m+1)) elementary operations and linear space for n revisions and m selected intervals. This is rounding after selection. The result does not solve the relaxed optimizer or assume free discovery. The gap to the five-cycle upper bound 2B/5 remains, despite equality at widths two through four in earlier studies.

## Two complementary plans

Each interval is a directed multiedge between distinct revision vertices. At a vertex reserve all spanning intervals, even those not selected in the final schedule. Each of the two remaining sides, incident starts or incident ends, fits separately in the residual capacities by hypothesis. Any interior live set is contained in their union with the spanning intervals.

Mark the heaviest incident edge at each nonisolated vertex, using one global tie break. The union of marks is a forest. The least ranked edge of any undirected cycle would lose at both ends. This rules out a parallel pair too.

1. Assign each tree a fair independent root sign. Along each forest edge independently flip the sign with probability (1+t)/2. Retain edges directed from positive to negative signs. Only one side is used at each vertex. Signs at tree distance d have correlation (−t)^d by cancellation of shared factors. Distinct trees are independent. Thus a marked edge is retained with probability (1+t)/4 and any unmarked edge with at least (1−t²)/4.
2. Drop all marked edges. At each vertex pair consecutive remaining incidences in descending size order, allowing one trailing singleton. Select at most one per pair. In the original descending list of size n' the jth pair or singleton starts no earlier than rank 2j since the maximum is gone. Hence selected count is at most floor(n'/2) and size at most the sum of the even ranks, bounded by half the original incident total. Both constraints hold by averaging the two sides. The pair conflicts have degree at most two since each interval has two endpoints. Greedy three-coloring and a uniform color give every unmarked interval probability 1/3.

Use the cut with probability 4/(4+3t+3t²) and the pairing otherwise. The two lower bounds coincide at (1+t)/(4+3t+3t²), maximized at t=2/√3−1. Linearity of expectation proves existence. A fresh Sol challenge verified this and supplied an asymptotic star obstruction to improving the distance-two guarantee for unbiased signs. A triangle with one strictly heavier pendant at each vertex forces three pairing colors. These concern the rules individually. They do not show a sharp joint bound. Forest acyclicity, pairing, and the marginal calculation are small Lean targets.

The interval model follows [Berger et al. §3](https://www.cs.cmu.edu/~harchol/Papers/Sigmetrics18c.pdf). Compare [Alon et al.](https://people.maths.ox.ac.uk/scott/Papers/acyclic.pdf) on directed cuts and [Evans et al.](https://users.cms.caltech.edu/~schulman/Papers/evansKPS00Ising.pdf) on broadcasting bits on trees. The mechanism here couples a biased cut on an extremal forest with a schedule outside that forest. The gain is small in absolute terms but uniform in both capacities. No general novelty assertion.

## Constructing the cut

Write X_i for a sign. A directed edge i to j with reward w contributes w(1+X_i−X_j−X_i X_j)/4. Fix signs in forest DFS preorder. At step v choose the sign with larger conditional expectation, breaking ties positive. For each descendant endpoint i at depth difference k its linear term has multiplier (−t)^k. If both endpoints lie below v including v, their product is independent of the chosen sign. If just i lies there, the product contributes a negative term times the predicted sign of j. Earlier j has known sign. A later j in another tree has mean zero. A later j in this tree has mean equal to its fixed common ancestor's sign times (−t)^h with h the distance of j below that ancestor.

forest.py uses t=1/6 and computes full coefficients. Store contributions at endpoint i with a factor (−t)^depth(i). A subtree sum followed by a parity correction suffices for its ancestor's sign. For endpoints in preorder, schedule a contribution to the earlier at common-ancestor assignment if distinct from both, and to the later at earlier assignment. No more than two updates per edge. Binary lifting and a Fenwick tree give O((n+m) log(n+1)) cut arithmetic. Scaling by 6^(2D) for forest depth D can require linear bits even for tiny rewards. In a 512-vertex path with chords, that scale took 2642 bits.

## Bounded denominator construction

radius.py uses t=2/13 and L=6. Drop terms for k>L. Also omit the product term for an unknown later endpoint when h>L. Accumulate the remaining contributions directly in ancestor slots. Walk from the later endpoint toward the root for at most L links. Up to but excluding the first ancestor containing the earlier endpoint, schedule updates from the earlier fixed sign. If the common ancestor was reached, schedule the reverse contributions from it on the earlier branch up to radius L. Preorder intervals test containment. Linear terms are independent of earlier decisions.

For an endpoint, omitted linear and product terms beyond radius sum to at most w t^(L+1)/(2(1−t)) in absolute coefficient error including the factor 1/4. Additional omitted cross terms for k≤L sum to at most w t^(L+1)/(4(1−t)). At each depth difference there is at most one ancestor. Sum over both endpoints and all rewards. A truncated maximizing sign loses at most (1+t) times the error against the prior conditional average since the selected sign differs from its prior mean by at most 1+t. Telescoping gives loss at most

    3(1+t)t^(L+1) B / (2(1−t)) = 2880 B / 690233687.

A second fresh Sol challenge verified a looser factor two in place of 1+t, still sufficient. The original mixture gives 195/766, exceeding 14/55 by 1/42130. Even subtracting the full cut loss preserves 14/55. Return the best cut or pairing color. The rounded algorithm can also keep the ordinary independent cut as an additional candidate.

At fixed radius the cut uses linear time and space after sorting, with at most 14 scheduled contributions per edge. Integer coefficients use scale 13^12 after dropping the common 1/4. They need O(1+log(B+1)) bits for integer rewards. Sorting and building the pairing cost O(n+m log(m+1)) overall. Rational reward denominators can require extra precision. The 512-vertex control now used a 45-bit scale and maximum final coefficient width 47 bits, with 2291 scheduled updates. The full variant used 767 events and 9718 Fenwick cell operations. These are distinct work units, with no timing comparison.

## Checks and limitations

Seed 16007. The full implementation checked 1438 cases, including 729 small ternary edge patterns, 700 generated traces, five specific controls and four deep graphs. Exhaustive completion agreed on all 6164 tested coefficients and decisions. There were 83,316 completion scores and 173,455 schedule or capacity evaluations. The biased cut beat an ordinary chronological conditional-expectation cut 49 times. Pairing alone beat both once. The ordinary baseline beat both eight times. Taking all three attained the exact union optimum in 849 of 1434 tiny cases. Testing the union is exact for distinct identities with starts ordered before ends, and conservative for other event orders. The five-cycle achieved two of five.

The first radius prototype shadowed its parameter names with vertex indices and tripped an assertion. The failed source and log are retained. The corrected replay covers 914 cases with 13,498 edges. Of 7614 coefficients compared with full conditioning, 2480 differed numerically. No cut changed there. Further tie tests did change a root sign on a path with only its final edge rewarded. No score difference found in 1000 targeted cases. The guarantee permits different decisions. Radius plus pairing beat the ordinary baseline in 119 cases and lost in 36. No expected speedup or empirical worst-case ratio inferred.

Mathematical companion to 3cc2adff3f2ab76673028859f1b768f59f72f2b35d4a0709b4c54bc20c7a8d3d on d6036f206787580a4b0f6d8548b43e1579589ecf, clean Vepo 2bb27f6. No observer edits in this cycle. Python 3.13.12 with assertions and pipe failure propagation.

    shasum -a 256 -c evidence.sha
    python3.13 -B test.py | diff - first.txt
    python3.13 -B radius_test.py | diff - second.txt
    python3.13 -B ties.py | diff - ties.txt

Next determine whether coupling local pairing and forest schedules within a single assignment closes more of the gap. A separate question is whether verified evidence attached to edit proposals can reduce syntax work before materializing a new revision.

Evidence manifest SHA-256 d2f3de8abb71d679abb969e2730205cb9ea28f1118a37d9d012fe3720a06184e.
