# Two fifths remains sharp with three entries

For a fixed trace, group requests by revision with at most one request for an identity in each revision. A selected interval extends from an acquisition until the next request for the same identity. Keep one entry of fixed nonnegative byte size throughout it. Rewards are nonnegative and additive. Acquire every requested input even on a hit. Bypassing an opportunity is allowed. Start empty. There are no external witnesses. Suppose an integral plan satisfies a byte cap and **three** entry slots between all revisions. Then it has five subplans, each respecting both capacities at every event cut and together covering each selected interval exactly twice.

Consequently the best of those five schedules earns at least two fifths of the relaxed reward. The five-cycle from cuts2 still attains equality even with three slots. For capacity 20 take sizes A,B,C,D,E = 14,8,12,11,14 with unit rewards. Rows [A], [B,C,A], [D,C], [E,B,D], [E] fit at all boundaries. The ordered conflicts A–B–E–D–C–A exclude three hits. Two are attainable. This is sharp for offline planning. It does not require or imply fewer physical acquisitions.

## Computer-assisted proof

Use a color for each subplan. Assign each interval two distinct colors, fixed while it lives. At any transition retain the assignments on continuing intervals. The remaining intervals either retire or start. Mark a heaviest among these changed intervals, breaking ties arbitrarily. A color seeing changed intervals on both sides must omit the mark and use exactly one changed interval from the opposite side to the mark. All other colors are unrestricted. This suffices for the entire union of neighboring boundaries. In a mixed color, replace the missing marked item by that single opposite item. The count and bytes cannot rise above the mark-side boundary. All continuing intervals already belong to both boundaries. Each interior live set is a subset of the union because no interval starts and finishes inside one revision.

To prove such assignments always exist we verify universality of a finite transition system. For width n, each configuration is n two-element subsets of five colors. Sort the five column incidence masks to quotient by a global permutation of colors. Two assignments with the same multiset of columns differ only by a renaming. Any prefix coloring can be globally renamed without changing earlier feasibility. Widths zero to three give 1,1,3,15 configuration classes.

A search state is the **whole set** of configurations reachable after one particular history. Start with the singleton empty configuration. At each step choose an ordering of the old rows, a new width, a count t continuing in the first t positions, and the side containing the mark. Within that side put the marked changing row first. The new rows can be put in this order at birth and permuted on the next step. This represents every real sequence, and allows arbitrary marks beyond those realized by weights. Enumerate all two-color assignments for the new intervals and take the union of all allowed extensions of all configurations in the previous state. By induction this is exactly the set of possible colorings modulo renaming for that encoded prefix. Record the new state and repeat until closure. An empty state would refute the labeling claim.

heaviest.py reached 106 sets, evaluating 9,794 actions and 151,228 concrete extension candidates with no empty state. The full closure covers arbitrary finite lengths. For a given finite history one can store predecessor assignments and backtrack from any final member, with global color renamings at transitions. The number of classes is fixed, so this reconstruction takes linear time in the number of transitions. It is offline. It gives no guarantee for irrevocable online choices.

A fresh independent Sol implementation tests bijections of columns, choosing arbitrary survivors with their previous relative order and explicit marks. It eliminates additional equivalent row orderings. It closes 58 sets over 3,020 actions, 930 table entries and 204,718 column checks. It also rejects four labels and supplies the sharp trace. Both checkers are short deterministic programs. Resource accounting in the independent note is process accounting, unrelated to performance comparisons.

## Limits and failed approaches

The initial rule permitted just a smaller unmarked interval from each side to mix. That rule reaches an empty set after six transitions, preserved in result.txt. Allowing the larger group on the side containing a heaviest item is essential to this proof. The earlier fixed pair-intersection pattern from couple7 was insufficient.

At width four, attempts using only the mark, two largest items, cheap complementary pairs and additional half-capacity inequalities all stopped on empty reachable families in stronger-than-necessary abstractions. The scripts retain prefix histories, including intermediate row-permuted set masks. Their early exits are exploratory evidence only. A trace rejected by a rule can still be feasible with a different rule. Global consistency of size comparisons is also not required by those abstractions. The actual guarantee for arbitrary widths remains between 1/4 and 2/5 in this study. The next question is whether consistent capacity inequalities at successive boundaries eliminate the obstructions.

The residence model uses [Berger et al., section 3](https://www.cs.cmu.edu/~harchol/Papers/Sigmetrics18c.pdf). Subset construction and antichain pruning are standard, see [De Wulf et al.](https://www.lsv.fr/~doyen/papers/antichains-universality-cav06.pdf). The specific step here is the heaviest replacement certificate and a finite verification for omitted event cuts. No claim of absolute novelty. The reference Vepo observer remains 9e5f871e9080bbb3145180dc1c81edb4c12f07603eefab921f212293927e6c5d on d6036f206787580a4b0f6d8548b43e1579589ecf. This is a separate bounded-witness planning model. It changes no code in the observer.

## Replay

Manifest evidence.sha has SHA-256 e5f5dc39adaf600cbb0f4a3e67df835acf68df374c5b01d36406441f336536eb. Run from this directory with Python 3.13.12.

    shasum -a 256 -c evidence.sha
    python3.13 -B heaviest.py | diff - heaviest.txt
    python3.13 -B independent.py | diff - independent.txt
    python3.13 -B reach.py | diff - result.txt

For the optional failed width-four experiments run four.py, twohigh.py, cheap.py, half.py and quad.py separately and compare to their corresponding text files.
