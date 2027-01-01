# Four resident witnesses preserve two fifths of boundary reward

Take chronological revisions with each identity requested at most once per revision. Reuse from one request to the next earns a fixed nonnegative reward, requires holding a fixed-size witness throughout the interval and still requires acquiring the current input. Start cold, allow bypass and exclude prefetch, external copies and working operands from this model. Suppose a selected integral plan fits four entries and C bytes between revisions. **Five feasible subplans cover each selected interval twice**, even enforcing both capacities throughout each revision. An offline ordered plan thus earns at least two fifths of the relaxed reward.

This constant is sharp. Take sizes A through E of 14,8,12,11,14 bytes, cap 20, unit rewards and rows [A], [B,C,A], [D,C], [E,B,D], [E]. All five intervals fit on boundaries. Inside revisions the conflicts A–B–E–D–C–A each exceed 20. At most two hits fit and A,C attain two.

## Coupling the capacity tests

Give each selected interval two fixed colors out of five. One color is one plan. Every interior live set is contained in the union of the two adjacent boundaries since every interval crosses a boundary. Pad each boundary including exterior empty boundaries to four rows with fresh zero-size dummies. Count even these toward the entry cap at the union test. Order this union by descending size with a consistent tie break. Record L for old only, R for new only and S for surviving. Its two restrictions give the sorted boundary orders.

For the union column M of one color let p_X(k) count occurrences of X in the first k positions, for X=M, old or new. If some common λ in [0,1] gives

    p_M(k) ≤ λ p_old(k) + (1−λ) p_new(k)  for every k,

the column fits. Multiply by successive differences of descending sizes ending at zero and sum. The last prefix certifies count. Bounds on λ have denominators at most four, so a grid in twelfths suffices. A fresh Sol proof derives the dual of the real-valued local worst-case problem and explains why this can be conservative with fixed integer capacities.

This test alone permits a different adverse size vector against each candidate column. To couple the tests, take all t survivors together with any 4−t changed rows. Its partner takes the same survivors and all other changed rows. Both have count four and their byte totals sum to those of the two boundaries. **At least one partner fits.** Omitting rows and moving to lighter positions preserve safety.

Start with prefix-certified masks. At any uncovered pair branch on each partner, inserting all masks it dominates in prefix counts. Remove supersets of other completed leaves. Every real transition has feasible masks containing at least one retained leaf. At each branch there is a true choice, all implications preserve feasibility and pruning can only reduce obligations. No consistency of abstract choices across steps is required.

## Finite proof

A configuration is the sorted multiset of five four-bit columns. Each row occurs twice. This quotients by a common color permutation. A transition between configurations requires a bijection matching columns with equal survivor bits and permitted union masks. Such a matching extends a concrete prefix by renaming new colors. Propagate the whole set of possible configurations by taking the union of successors, starting with every configuration on the initial padded boundary.

The 60 hex lines in joint.txt encode an inductive invariant. A reachable family contains at least one of those nonempty sets. The start contains them all. Every image of each listed set contains a listed set. Monotonicity gives the induction. To find the list keep inclusion-minimal encountered families, expanding each retained family on all actions. A deleted family contains its replacement. Exhaustion without an empty image proves the invariant because every final member was expanded and each earlier containment witness has a surviving subset. Fixed finite tables allow linear time in history length for offline reconstruction by retaining predecessor matchings and backtracking. This gives no online commitment guarantee.

There are 321 words and 107 configuration orbits. The main checker joint.c used 563 minimal word and permission choices, 6,445,787 configuration-pair trials, 35,469 family images and 60 final minimal families. It uses bipartite matching of columns. A fresh Sol independently wrote verify.cpp with cross multiplication, explicit permutations and a different orbit order. I compiled and ran it. It skips the all-survivor identity, yielding 562 choices and 6,434,338 pair trials. It likewise closed on 60 minimal families after 35,406 images. The differences are precisely 107² trials and 63 identity images. Neither checker uses floating point. The complementary-pair lemma and a kernel-checked finite invariant are candidates for Lean. No formal verification yet.

## Failures and scope

In order.c modes zero and one reserve all survivors, testing only changed rows. Modes two and three include actual surviving bits. Even modes require one boundary as the sole prefix bound. Odd modes allow the mixture. Each tried 3,675,129 pairs. All returned abstract empty families after six, six, nine and nine transitions respectively. None supplies a numerical counterexample. The coupled amendment followed these failures. Next seek a guarantee above one quarter independent of width without enumerating boundary states.

The retention model follows [Berger et al. §3](https://www.cs.cmu.edu/~harchol/Papers/Sigmetrics18c.pdf). Compare [Gutowski and Mikos](https://arxiv.org/pdf/1608.03078) on interval coloring with vector and cardinality constraints under online hypotheses, and [De Wulf et al.](https://www.lsv.fr/~doyen/papers/antichains-universality-cav06.pdf) on antichain universality. The specific contribution is the coupled capacity implication and width-four offline covering bound. No general novelty claim.

Mathematical companion to fb3b40e3f9634ada181b39f6e5279076bc4253696f30b4d7ad9880cd45d27573 at base d6036f206787580a4b0f6d8548b43e1579589ecf. Vepo clean 2bb27f6. No change to that observer or configured build for this proof. Apple clang 16.0.0, assertions enabled. Replay from this directory with pipe failure propagation.

    shasum -a 256 -c evidence.sha
    cc -std=c11 -Wall -Wextra -O2 order.c -o "$TMPDIR/order15"
    "$TMPDIR/order15" 0 | diff - zero.txt
    for i in 1 2 3; do "$TMPDIR/order15" "$i" | diff - "$i.txt"; done
    cc -std=c11 -Wall -Wextra -O2 joint.c -o "$TMPDIR/joint15"
    "$TMPDIR/joint15" 4 | diff - joint.txt
    c++ -std=c++17 -O2 -Wall -Wextra -pedantic verify.cpp -o "$TMPDIR/verify15"
    "$TMPDIR/verify15" | diff - independent.txt

Evidence manifest SHA-256 1d2e9f1dc39931d39c963bd74c38a3c28239b931a5dd9686764cd5b28bbdc7e6.
