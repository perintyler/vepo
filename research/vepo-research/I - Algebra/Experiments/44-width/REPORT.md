# One missing ancestry edge and the price of an exact stop

**Conditional theorem.** Assuming the [bichromatic Orthogonal Vectors hypothesis](https://arxiv.org/pdf/2308.08674) (see also [OVC, Conjecture 1.1](https://arxiv.org/pdf/1709.05294)), deciding exact certainty of even the raw common ID has no truly subquadratic algorithm in the size of an arbitrary revealed prefix. This holds for two equally weighted tips, at most two parents per revealed row, logarithmic height, one full next layer pending, a power of two expanded rows and no dependence on tie order. It holds for the combined planner and repair decision too. This concerns a prefix supplied from scratch. Neither a lower bound for a fixed stored history with preprocessing nor a claim that the hypothesis is proved.

Unit DAG edges point to parents. Every expanded row is fixed. Only pending and fresh vertices can gain outgoing edges in a finite acyclic completion. The graph on which the prefix arises and the single-edge refutation both have outdegree at most two. Compare least sum of the two tip distances on common ancestors, with global ID tie order. Maxima are computed on the two original tips and the planner uses them if both maximal. We do not observe row errors or scores.

## Reduction

For two lists of n Boolean vectors of dimension d equal to a constant times log n, build a partial graph on O(n polylog n) vertices and edges in that much time. The pending p_j encode the second list. Each x_i represents a first-list vector. Arrange integers H and L with L>H+2 as follows.

* Tips A and B are incomparable. Their only common vertices are w at distances (L,H+2) and all p_j at (L,L). Only B reaches x_i, at distance H.
* x_i reaches p_j exactly for nonorthogonal pairs. If every pair overlaps, **every vertex** at distance at most H+1 from either source reaches every p_j.

Both maxima persist since a first unread edge toward either tip would form a cycle. Initially w wins strictly. For an orthogonal pair the single edge p_j to x_i is legal and gives sum L+1+H, strictly cheaper. It cannot shorten the path to w because x_i has no path there. Without such a pair, every new or improved distance costs at least L+1. Two of them are too expensive. A winning rival with just one needs an opposite distance at most H+1. Such a rival already reaches all p_j, forbidding the improvement by acyclicity. This proves the equivalence including ties in either order.

## Binary construction

Choose H=1+ceil(log2(n+1)), D=max(1,ceil(log2 d)), L=H+3(H+D+2). Use binary distribution trees of fixed height, unary slack before splits, and disjoint internal vertices except for designated shared endpoints. B branches to n+1 pair nodes at depth H−1. Each points to a common B dummy and either its own x_i or the start of the B path to w. A follows a chain to depth H−1, then points to its A dummy and its own path to w. All these children are at depth H. On each side, both the dummy and winner path take one private step and from there offer an edge to a universal hub at H+2. The hubs route to every p_j at depth L. Each winner path also continues to w at the prescribed depth. The A dummy's intermediate vertex also has a terminal child at H+2. All shallow non-incidence vertices therefore reach all p_j.

Each x_i has one forced step, then a height D distribution to just its set coordinates. Each coordinate uses a binary tree of height L−H−1−D to just the pending vertices with that bit. Omit unused coordinates. Empty distributions end in place. Thus x_i and its forced successor reach all pending vertices in the all-overlap case. No other incidence vertex is shallow. All vertices other than pending have multi-source distance strictly below L, including w by its B path.

Round the number of expanded rows up to a power of two with a private binary heap from the A winner path vertex at H+2. That vertex has one spare edge. This needs depth O(log(n d L)), fitting the slack for sufficiently large n since L−H grows as 3 log n or faster. Equivalently increase L by a constant factor if needed, which changes the tree sizes only linearly. The script asserts the strict depth bound. The dummy routes keep two disjoint live branches before the terminal child is reached. They preclude a single exit and each earlier layer has an edge into the next layer missing the opposite side's route. After the terminal child is expanded the no-root cuts of 02 are disabled. Thus the power-of-two prefix is an ordinary scheduled probe of 27. The sound earlier cuts cannot settle it prematurely in a negative case. Even in a positive case the strict test of 27 has threshold at most L+1 and known optimum at least L+H+2.

This adapts the coordinate-incidence method of [sparse diameter reductions](https://www.cs.toronto.edu/~bor/2420s17/fine-grained.pdf) to certainty under unseen edges. The necessary additions are the forced reachability of every shallow rival, synchronization of the unread layer, and strict comparison against one fixed winner. No priority claim. Bitset propagation in 04 and 30 still gives an essentially quadratic upper bound on sparse graphs and linear with bounded frontier. The lower bound does not apply to a conservative rule with abstentions.

## Evidence

Sol width_review independently confirmed the earlier ID-sensitive version, including that completions must preserve covered outgoing rows. The stronger strict construction and total row padding were added after assignment. Python 3.13.12, clean Vepo 2bb27f6, saved Delta c7a1f6efa9700448d4980ae42deb2d11b91bddcfa17bb6bc6da9047e28b57315, Git d6036f206787580a4b0f6d8548b43e1579589ecf. From the assigned Slot with X the Algebra Experiments directory

    export PYTHONPATH="$PWD/research/delta-algebra:$X/26-frontier"
    python3.13 -B "$X/44-width/instance.py" | diff - "$X/44-width/result.txt"

All 512 ordered two-by-two dimension-two inputs with both ID orientations, plus 42 larger complete, single-defect and seeded controls through n=31. Verified scheduled prefix against 26, exact certainty against 30, all incidences and each single-edge refutation on the full graph. Total 554 cases, 83,448 vertices, 11,528 incidence tests, 1,588 successful attacks, 85 stable and 469 unstable. Maximum 1,024 expanded rows. No timing. Next derive the minimum reachability demands for exact certification and measure the width of that relation in real history.

Evidence manifest SHA-256 ccb26614a1ce21934a109079cb0533c015c217f7fac50e98f18362367b792767.
