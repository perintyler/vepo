# Four-bit barrier for twice-read changes

**Open result.** Experiment 85 guarantees that any two distinct linked word plans reading each name at most twice disagree on at least one sixteenth of assignments. One eighth is attained on three names. To decide if four flips are necessary anywhere, it suffices to consider four-name functions differing only at all ones. Fixing other settings preserves the two-read promise. This report narrows candidate shapes. It does not settle the general question.

## Schedule obstruction

By 85, compress the joint name trace on a circle. It has at most four occurrences of each name and contains every permutation from every cut. Check every possibility with 13 to 16 compressed positions (shorter impossible by f(3) and the largest-gap bound in 85). For each permutation starting with a, the worst starting cut for a given first a is just after the previous a. Hence checking just these cuts is exact. Up to simultaneous relabeling the generator visited 268,312 candidates. 49 passed at length 14, 1,130 at 15 and 4,035 at 16. Quotienting rotation and reversal gives 210 representatives. The computation includes some that may not split into two legal halves. The related [Brunnian links problem of Gartside and Greenwood](https://www.impan.pl/shop/en/publication/transaction/download/product/88964#page=4) uses free generators with deletion. Here occurrences controlled by a bit may emit unrelated words, so a free-generator length bound alone does not settle the question.

## Fixed-length functions

Assume both outputs have constant total length. Pad each name to two appearances per plan with empty arms. Any prefix length slope in a name is zero outside its two occurrences and constant in between. For each bit choose one of zero, its first length change on P, or that on Q. Use the functional of 85 with that exponent. A term is killed if any bit other than its own controller has the selected slope at the term. For fixed text adjacent to a choice the same killer as at that choice works, since that other bit's slope is unchanged. This also covers edges of the plan. Slope coincidences can only assist.

In all.py enumerate all (8! / 2^4)^2 / 4! = 264,600 ordered pairs of padded schedules under simultaneous renaming. For each half record by an 81-bit mask which selections kill every occurrence, then intersect masks. Just four pairs escape. Even for these, actual slopes can rule out an exception. For example if the first slope per name is common to both plans and nonzero, the binary tensor basis consisting of (1,1) and (1,t^slope) at each bit must display all 16 states to span the point indicator. At a stage whose two slope states differ, the local factor lies in their span. Each plan begins and ends at the same state and visits at most eight different states, so their union has at most 15. This also explains the failure of the balanced Gray-cycle approach: no vertex-simple 16-step tour can return to the origin halfway through it.

For distinct nonzero first slopes a_i on P and b_i on Q, normalize the three lines (1,1), (1,t^a_i) and (1,t^b_i) to the standard basis and their sum by independent changes of basis and scalar rescalings. The all-ones point indicator then has coordinate ratios z_i=(t^b_i−t^a_i)/(t^b_i−1). P terms lie in the span of standard basis states visited on its active-interval walk. Q states indexed by U comprise all basis subsets of U in their sum. Rational elimination in all.py on the four cases gives, up to renaming,

    z_1 z_2 + z_0 z_3 (1 − z_1 − z_2) = 0.

This is necessary only in the stated nonsingular subcase and insufficient by itself. Full tensor-span probes with arbitrary sampled state coordinates in rank.py were exploratory. Of 210 representatives, 102 had full rank at the sampled point. No inference of word realizability. Sol four provided the independent innermost-interval obstruction for constant versus read-twice (four.md). It does not exclude two nonconstant plans.

## Finite trials and reproducibility

No saved code change. Current private immutable Delta 40a39b530e1d80c6b6a19e6fc2ba52dd300d7c1735b380a9c2ab752654264cf1, same CLI MCP 2bb27f6, prior explicit audit and 120 tests unchanged. In this evidence directory run python3.13 -B on cycles.py, search.py, rank.py, gray.py, cover.py, all.py, slopes.py and target.py using the named .txt inputs and comparing each stdout to the corresponding .txt. All data synthetic.

* For any chosen lengths, create one position per stored token, unify every matched pair over the 15 proper settings and test for any unmatched component pair at the exception. A surviving pair would admit a binary coloring. This is exact for those lengths. 60,000 skeletons, seed 860. 57,804 met the seven-token filter from 72, none survived. The sample used only balanced rotations of length-16 representatives. Rank probes seed 861. The initial cover.py on those 1,320 rotations left four instances before the exhaustive joint check.
* For integer magnitudes through four, slopes.py found 2,592 tuples obeying the necessary rational equality at four test points. This filter does not prove an identity. target.py used all four shapes with those slopes, minimal lengths for each occurrence and any necessary balancing text distributed by the seeded generator. Of 10,368 trials, 10,240 met the filter. None survived. Other lengths, padding and degeneracies remain open.
* The union-of-alignments construction suggests a different result: an exact observation suite for any private words of known shape. Pursue that next.

Evidence manifest SHA-256 93bb6b40b8fd2cc83c572bc03f1eadb2d42ab8960ba911076696a2870a6a24ae.
