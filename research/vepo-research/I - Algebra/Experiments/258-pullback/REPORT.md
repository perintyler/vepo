# Pull timing demands backward through a path

For each file subset S consider the maximum finish on S, zero for the empty set. Use lower bounds T(S), initially zero, with separate minima at joins. For an edge with footprint M and weight w the estimated start is T(M). If S misses M leave T(S) unchanged. Otherwise compute

    T'(S) = max(T(S ∪ M), T(M)+w).

This specializes the [max-plus approach to disjunctive invariants of Allamigeon, Gaubert and Goubault](https://www.cmap.polytechnique.fr/~allamigeon/publications/AllamigeonGaubertGoubaultSAS08.pdf) to backward queries for overlap jobs. On exact times the identity follows from the overwrite on M and nonnegative duration. The transfer is monotone. In the abstract pass it retains disjunctions that the algebraically equivalent concrete formula using T(S) instead of T(S ∪ M) can lose at joins. Only request needed subsets. Intersect each with files that could already have been touched and cache by vertex and resulting subset. The table can still require exponentially many subsets.

## A precise path interpretation

Give each job a score of its computed lower start plus its duration. At b the bound equals the minimum over individual prefixes of the largest score of a causal ancestor of b **on that prefix**. Indeed, scan that prefix back with demand initially b's footprint. When an arc intersects the demand, it can reach b, so include its score and union its mask into the demand. Otherwise skip it. Max with the fixed edge score distributes over minima of predecessor prefixes. This gives exactly the recurrence and proves the interpretation by topological induction.

Every safe static writer of b on a given prefix is such a causal ancestor. Induct on scores and the new pass dominates even WRITER's strongest simultaneous channel bounds. Sol subset258_review also verified this by induction on backward demands from arbitrary suffixes and supplied a four-file strict example.

## Strictness with three files

Modify BYPASS to use just one index and **allow** the bypass back to its own B. The three routes are A D B, H D B and A J B. Each block consists of two toggles. A uses x, H and J use z, D uses x,y and B uses y,z. D and B toggles cost one and the other toggles cost p>1. Thus all routes have the same guarded semantics.

A cannot statically supply B since it is incomparable with B on the escape through J. D has low starts due to the H branch. The static start at B is just two, limited by A D. Pulling B's demand across D captures x as well as y and z, so either high block A or H contributes 2p. On the bypass J supplies 2p. The bound is exactly 2p, also the true earliest B start. The ratio is unbounded. This still leaves WRITER's repeated two-toggle diamonds as a failure: each singleton demand can choose the other file at earlier joins, and the abstract height stays two.

## Evidence

Run python3.13 -B -m unittest test_pullback. Compared every start against literal path ancestor scores, static bounds and exact earliest starts on 5,074 cases and 40,512 complete routes. All matched the ancestor formula. Six instances strictly improved on static bounds and 44 still had some inexact start. This includes 4,164 exhaustive two-file graphs, 900 seeded three-file graphs and ten special families.

On d6036f206787580a4b0f6d8548b43e1579589ecf every bound **matched** the strongest static result, including height 4,737. This took 19,012 cached subsets and 23,705 incoming edge visits. These counters exclude setup, bit operations and lookups. It needs no pairwise incompatibility compilation. No improvement appeared in ten two-file and ten three-file projections selected from six frequently touched files, keeping original weights even on jobs with empty projected masks. These are scheduling probes only. Equality of numerical bounds here does not establish existence of a small static representation on other graphs.

Next pull back weighted demands with unequal offsets, to preserve delays along causal chains and compute exact work-dependent optima.

Sun Dec 20 02:50:55 UTC 2026 parent 54147e8a02521435600432ccf7d2b033001c08acb0422c3f81f9b146b8483586 new fecd82b0e2e92a753ece32d2ee15a4c4ee5f8e6cc5f537eb0714d693404f621e op 3544. Clean CLI MCP 2bb27f6. Verified 697 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 722 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol subset258_review verified the suffix invariant and gave a strict four-file case. Next use max-plus offsets for exact curves.

Evidence manifest SHA-256 5e64c7a88f50854a4769fdcd4a93052e99d6578512ca5e4ba99a541f838c7af4.
