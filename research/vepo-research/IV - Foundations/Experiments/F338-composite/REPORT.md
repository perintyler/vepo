# Adaptive queries close the four-view divisibility gap

Saved d4a703757f3aac59aebddf74e71a62ffeb5b401cce518184cb838af18731d756, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence e7781e93cdcbe11060afa61d6219c62d466a947f2615b0b96107eb093b1930b7. Same [decision tree](https://theory.cs.princeton.edu/complexity/dectreechap.pdf) setting as F337 with k=4 and no peak correction. A deterministic optimum exists exactly when

    4 divides a_0+a_1 and a_2+a_3,
    2 divides a_1+a_2.

F337 proves necessity. This extends that sufficiency beyond the prime criterion. It uses only a single adaptive choice within the four special checks, after all ordinary observations.

## Proof

A special tree omits one bit after inspecting three. At a pattern X say it points down if its omitted bit is active. For rank j, the divergence needed in F337 equals a_j minus the number pointing down across the combined ordinary cohorts j−1 and j. This is because a tree on cohort j contributes an outgoing special edge exactly when its omitted bit is inactive, and one on cohort j−1 contributes an incoming edge exactly when its omitted bit is active. So we need exactly j(a_(j−1)+a_j)/4 trees pointing down at each j-set.

Sol middle338 found two trees. A queries 0 then omits 2 on zero or 1 on one. B queries 1 then omits 0 on zero or 3 on one. Inspect the other two bits. At rank two A points down precisely on 01,12,23 (pairs of indices). B covers the complement. At rank one A acts like fixed omission 2 and B like fixed 0. At rank three they act like fixed 1 and 3 respectively. In particular all four representatives are distinct.

Make a list of length a_1+a_2 cycling fixed omissions 0,1,2,3. The first a_1 entries go to cohort one and the rest to cohort two. If the length is two modulo four, replace the final entries 0 and 1 by A and B after a common permutation. Require their rank-one representatives for entries in cohort one or rank-three representatives for entries in cohort two to match the original labels. This is possible because the requested representatives are distinct. Full blocks of four and the optional final pair each balance rank two. At rank one the first list segment still has balanced representative counts differing by at most one. At rank three the second segment does as well. Complete these to constant counts by fixed omissions on cohorts zero and three, respectively, possible by the divisibility hypotheses. Every assignment outside the four relevant weights may use any special omission. This realizes the required divergence.

For m=3,r=3 the list has length six. Fixing a special omission solely from ordinary observations is insufficient since the counts of omissions in every pair of coordinates would have to be three, forcing each count to be 3/2. Thus within-block adaptivity strictly reduces the private randomness required for this strategy class.

## Checks

Python3.13 -B offline.py reproduces first.txt. Enumerate 232 distinct last-zero profiles of four-bit trees. At m=3,r=3, each triple of trees in an interior cohort gives one of 7920 distinct vectors on its two incident layers. Requiring the exterior rank to admit completion leaves 396 middle profiles on each side with 284 complementary matches. Also check the construction for both lengths from zero through seven with even total and the completion bounds through m=79. 143656 units with one replay reserved. Inference unknown. Next investigate repeatable behavior at many missing checks without constructing decision trees explicitly.
