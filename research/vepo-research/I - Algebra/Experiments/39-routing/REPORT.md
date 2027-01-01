# The width at which comparing edit families becomes hard

A family is a nonempty finite list of alternatives. Each outputs a fixed-length word using input positions or constants, with repeated selectors allowed. A client can choose any concrete input over a fixed q-letter alphabet, q≥2. It observes whether **all** outputs pass an arbitrary relation on at most k output positions. Every stage chooses an alternative independently. There is no observation of internal choices, fetches, failures or time.

For fixed positive k, contextual equivalence is polynomial below the following thresholds and coNP-complete at and above them.

|Alphabet|First hard width|
|---|---:|
|Binary|4|
|q≥3|q|

Hardness holds even for adding the identity as a single alternative to permutations, each of which swaps at most three disjoint pairs. Every test on fewer than k positions can already agree. Repetition of a permutation library under arbitrary finite words changes the problem substantially, investigated next in 41.

## Congruence and normal form

For every concrete input and every choice of ≤k positions, retain the set of possible tuples. This characterization is exact since forbidding one tuple exposes any discrepancy. It is a two-sided congruence for independent sequential composition. Fix a downstream route. The tested tuple depends on at most k distinct intermediate positions, with constants and repeated symbols inserted deterministically. Union over downstream choices. For a prefix, fix its output and then take unions. The same reasoning admits independent parallel concatenation, alternative union and finite iteration with hidden lengths. Shared choices can break the law. A choice between constants 0 and 1 and its reversed listing agree alone but differ when a second route exposes the same choice index.

At width one each output position has a canonical row of possible literals C and input selectors S. If C is the alphabet erase S. A literal c belongs exactly when it can appear even on a uniform input avoiding c. For any missing c, set only input i to c to recover whether i belongs to S. Composition substitutes the rows of selected intermediate positions, unions constants and selected sets, then normalizes. With n inputs and m outputs the exact number of classes is

    ((2^q − 1) 2^n)^m.

Per row exclude the empty pair and add back one saturated class. Every combination is realized by independent choices. This gives the corresponding logarithmic worst-case bit bound and an attaining enumerative representation. For rows with selectors only, optimizing intermediate width is Boolean matrix factorization. A shared position contributes one rectangle from its inputs to the outputs selecting it. Conversely implement any rectangle cover by one such position per rectangle. Constants cannot improve a selector-only target since testing a uniform word of a different letter would expose them. Thus this optimization is NP-hard by [biclique cover](https://drops.dagstuhl.de/storage/00lipics/lipics-vol063-ipec2016/LIPIcs.IPEC.2016.11/LIPIcs.IPEC.2016.11.pdf), even though equivalence is easy. Isolated vertices may be removed first.

## Algorithms

A difference has a concrete polynomial witness. For each observed set and projected route on one side, pin its ≤k distinct selectors by enumerating their letters. This fixes a target tuple t. Avoiding each opposing route now forbids one simultaneous assignment of some free variables to the corresponding letters of t. Drop inconsistent assignments. An empty forbidden assignment makes this branch impossible.

If t omits some letter, set every remaining variable to that spare letter. For binary k≤3, at most one coordinate has the minority value. Let truth mean the majority letter. A forbidden conjunction becomes a clause with at most one positive literal. Use Horn propagation, starting false and forcing a head when all premises hold. Contradiction occurs only if an implication with no head fires. See the general setting of [Boolean constraint classifications](https://www.cs.upc.edu/~atserias/papers/gensatisfiabilityoperators/atserias-kolaitis-severini-2017.pdf). Sol route_review derived the thresholds independently, correcting the attempted extension of ternary hardness to larger alphabets with a spare letter. The independent algorithm for the hard cases here uses exact branching after unit exclusions.

## Pure permutation reduction

Start with 3-SAT on clauses of at most three distinct variables. Use the first k positions as anchors. Compare a library with the same library plus identity. A distinguishing input must prevent **every** alternative from matching the k anchor values. A swap from anchor i to a nonanchor v asks whether xᵥ equals the value of anchor i. A permutation of disjoint swaps therefore forbids exactly the conjunction of its tests in a distinguishing input.

For binary k≥4, include individual swaps between any of the first two anchors and either of the next two. Avoiding all matches forces the first two equal and opposite the next two. Call those colors false and true. Replace an all-positive triple p∨q∨r by (p∨q∨¬z) and (z∨r), and dually for an all-negative triple. Each clause can now be forbidden at its falsifying assignment by at most three disjoint swaps using at most two of each color.

For q≥3 and k≥q, include each transposition among the first q anchors. Avoidance forces them all distinct. A variable occupies one nonanchor position restricted to an ordered pair of colors (false,true) by forbidding each other letter with one swap. Transfer its truth to a fresh position encoded by an adjacent pair in

    (0,1), (0,2), (1,2), (1,0), (2,0), (2,1), (0,1).

Forbid both cross-truth combinations. Their two colors are distinct, so each uses two disjoint swaps. For each occurrence transfer until the literal's falsifying letter is the index of its slot in the clause, starting at zero. Now every falsifying triple uses distinct colors. Forbid it by one permutation.

Finally give every anchor k+1 private fresh partners and add the corresponding single swaps. Any other observation of at most k positions omits an anchor and misses one of its partners. Their swap matches identity on that observation for all inputs. At the designated k anchors the private partners can all be set different from their anchors, so they do not obstruct a satisfying assignment. Thus a distinction exists exactly for satisfiable formulas. All outputs are full permutations. The lower bound concerns explicit alternatives, including the ability to select a different matching alternative on each observation.

## Checks

Python 3.13.12. Exhausted all unordered pairs with replacement of one- or two-route families, two inputs and outputs with binary literals, widths one and two. Also 700 seeded larger systems (seed 391). In total 19,332 family comparisons and 30,927 concrete tuple checks agreed with the solver. Every reported difference replayed. Direct sequential substitution matched the composed width-one form throughout. The permutation construction generated 15,546 alternatives on 292 clause systems, including four unsatisfiable cases. At representative valid anchor assignments each distinguished-coordinate test matched the truth-table oracle. Other anchor assignments and the shielding of smaller observations follow by proof. No general SAT solver or native integration claim.

Unchanged Delta 9b7cc2ae55ba43e33dfe996e70bc48cae549374fc471230badd097869fafebb0 on Git d6036f206787580a4b0f6d8548b43e1579589ecf, clean Vepo 2bb27f6. From this directory with assertions and pipe failure propagation

    python3.13 -B check.py | diff - check.txt

No timing. Inference costs unknown. No priority claim.

Evidence manifest SHA-256 4b263d466d0309ba792c7672a76864329f7719735f0f24e18f5ecbc2069e4e11.
