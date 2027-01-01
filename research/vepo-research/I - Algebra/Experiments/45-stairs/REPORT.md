# One edge decides all old rivals for a pair

Use the unit parent DAG, positive multiplicities and fixed-row completion semantics of 43. Both tips known, all fresh tie positions permitted. Preserve the ordered maximal tips and the weighted and planner common IDs. First apply the incomparable pending-reach test of 43. If there is no common ancestor afterwards, neither tip can reach pending, so there is none in any completion. A comparable pair already has a common tip. For each required score let w minimize the known tuple (C,w), with smaller ID preferred. With weights a,b from s,t let m_s and m_t be the nearest pending distances plus one (empty gives infinity). If a m_s+b m_t ≤ C a fresh earliest sink pointed at by all pending vertices wins. Two pending edges suffice here.

**Otherwise an old rival can overturn the result in some completion iff a single new edge can do it.** For each direction s,t and known x other than w reached from t, require x to reach every pending p satisfying both

    (b d_t(x), x) < (a d(x,w) + b d_t(w), w)
    (a (d_s(p)+1) + b d_t(x), x) < (C,w).

A missing required reach proves instability. This rule includes the possibility that x itself is pending, with zero-length reach to itself. A maximal input cannot become common once its status is fixed.

Indeed, a changed winner must beat the initial key. A fresh vertex or two shortened distances would violate the fresh test. On the improved s path take its first unread edge from p. The rest reaches x, so x cannot already reach p. Charging at least one extra edge proves the second inequality. Appending a known shortest x to w suffix gives an upper bound on the changed incumbent, proving the first after cancellation. Conversely add just p to x. The second inequality and the fresh test imply d_t(x)<m_t. Any new t path through that edge is beaten by the revealed route to x, so d_t(w) stays fixed. Any new s path to w must use the shortcut and an old suffix. The first inequality beats this possibility and the second beats the old winner. Ties follow the displayed keys. The independent Sol review agreed. This replaces the multi-edge fans of 03 for old rivals in this two-tip problem.

## Algorithm

Order pending vertices reached by s in BFS order. Each surviving x requires a prefix. For the two possible objectives take the longer requirement for each x independently per direction. Use distance histograms to turn the integer inequality into a rank, and reverse BFS for each needed winner's suffixes. A forced path from t already meets a demand if t reaches every pending in that prefix. In reverse topological order compute the largest requirement among strict reachable vertices. Eliminate x when this value meets its own requirement. This preserves the conjunction by transitivity and induction. A remaining requirement can still be true without checking it by this particular algorithm. No claim of minimum proof size.

Bucket remaining demands in descending order of length. Propagate a bit per remaining rival through the known DAG. At pending position j check just the leading bits demanding that position. Split into blocks of b bits. With r surviving rivals summed across directions this takes O((V+E)(1+r/b)) time and O(V+E) words including graph storage, with word arithmetic and word-size blocks. The reference uses b=64. Unlike the exit masks of 04 this bound can be linear with unrestricted exit count. Conversely 44 forces r linear in its input list length. One can choose the smaller mask direction. Related [reachability indexes](https://arxiv.org/abs/1611.02506) use DAG chains. The distinctive structure here is a nested set of demands arising from cancellation of the old winner's suffix, permitting the transitive rank pass.

## Evidence

Saved Delta c7a1f6efa9700448d4980ae42deb2d11b91bddcfa17bb6bc6da9047e28b57315, Git d6036f206787580a4b0f6d8548b43e1579589ecf, Vepo clean 2bb27f6, Python 3.13.12. From the Slot with X the Algebra Experiments directory

    export PYTHONPATH="$PWD/research/delta-algebra:$X/26-frontier:$X/43-floor:$X/44-width"
    python3.13 -B "$X/45-stairs/test.py" | diff - "$X/45-stairs/result.txt"
    python3.13 -B "$X/45-stairs/witness.py" | diff - "$X/45-stairs/witness.txt"

118,656 four-vertex cases (all permutations, forward subsets, ordered pairs, nonempty pending subsets of sinks, weights 1,1 and 4,1), 5,000 seeded random DAGs and twelve 44 panels through 129 vectors matched the exact 30 verifier. At 129 complete overlaps 133 demands survived. Neither small nor random nor Git trials discarded any request via the suffix. A constructed unit example in witness.py needed it. Tips 2,3, pending 4, incumbent 1 costs 5. The shortcut 4 to 0 gives the earlier 0 cost 5 but reduces 1 to 4. Removing 0 to 1 leaves the original winner intact yet makes the attack successful.

Git results list read counts with caps of one, two, unlimited remaining demands on positive probes, then exact probe count and modeled edge inspections for forward BFS, reverse indexing, suffix BFS, topological processing, maximum propagation, bit propagation. Final counts are raw requests, forced-chain discharges, suffix discharges, merged requirements processed and survivors, then a histogram of (success, processed survivors). On failures processing may stop after one direction. As in 43 compare scheduled geometric stops only. The capped counts were obtained by suppressing otherwise successful decisions over the cap. The work counters cover the exact arm only.

Natural order and equal weights cost 3,306 reads across 106 queries with zero residual demands. At reverse 257,1 exact cost 3,273 vs chain 3,839 and 27's 7,508. Extra work after the two distance passes was 855+215+855+855+644=3,424 edge visits. One and two caps consumed 3,564 and 3,373 reads. Across 1,590 panel queries no accepted probe needed more than four survivors. These counts omit arithmetic, memory management and SQL cost. No native speed claim. Next seek an implementation retaining the gains while avoiding the general verifier's sorting, auxiliary graph and masks on common inputs.

Evidence manifest SHA-256 6e437b96bc6e0e8495287f6091f66b2f3da6b1eaa1c02b4d2868658cdf19202a.
