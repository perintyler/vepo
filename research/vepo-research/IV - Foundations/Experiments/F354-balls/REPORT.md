# Near-optimal packing by choosing roots at several scales

Saved 017e3d52cd8026593a0dfaf9e33f8126035c4c5f572ccc6bcb3379d12c7c746b, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence dd0eda4a7f07c44c34dadb6702c6dc0c73215ec7ac22883615127c51da798e18. Compare the fixed-tree deadline criterion of [Hu](https://peterhuistyping.github.io/CPU_Scheduling_Review/Sched/SMP-1961-USA_Hu-ParallelSequencingAssembly.pdf). Here both the tree and its root may change, and we pay for original edges lost, without a fee on new edges.

Given a tree on n=tP+1 vertices with nonnegative edge weights of total one, there exists a rooted replacement schedulable in t full rounds of P workers, losing weight O(log(t+1)/t). Consequently there is a distribution over such replacements with each edge lost with probability at most that order, by minimax against weights. F353 gives an O(log(b+1)/b) worst penalty for the three-success gate even at full utilization. The path forces Ω(1/b) when P≥3. A logarithmic gap remains.

## Proof

Take t≥16, smaller t by a star. Use dyadic d=1,2,4,…≤t/16. Call a vertex light at d if the ball of radius d in the original unrooted tree has at most 2dP vertices including its center. Let f be the fraction light at this d. Choose the global root uniformly conditioned on not being light at any scale where f<4d/t. By summing the dyadic series this excludes at most half the vertices. Orient all parent pointers toward this root.

At each scale require at least 2dP **nonroot** vertices within depth d. A nonlight root already suffices. At a light root we have f≥4d/t, and we will spend O(1/(ft)) in lost weight.

Write h=max(1,floor(d/2)). Cut a minimum total weight residue of child depths modulo h, cost ≤1/h. These are tentative cuts. They partition the original tree into components of height ≤h−1. A component containing any light vertex has size ≤2dP by its diameter. Put L=fn≥4dP. Credit the a−1 light nonroots of the root component for free, where a includes the root. Order the other light-containing components by ascending ratio of parent-edge cost to light count. Take a prefix until at least 2dP light nonroots are counted. The prefix light count is ≤4dP−a including overshoot. Its cost is bounded by

    (4dP−a)/(L−a) · 1/h ≤ 4dP/(Lh) ≤ 12/(ft).

Indeed a prefix's weighted average ratio cannot exceed the full average. Redirect only the incoming edge of each selected component to the global root. Every credited vertex is now within depth h. Sol balls354 checked the overshoot and conditioning calculation, including the root exclusion.

All scales use original depths independently and the union of redirections can only make each path shorter. At each level the conditional probability of paying is ≤2f. Thus total expected cost across scales is O(log(t+1)/t). Finally redirect an entire minimum-weight depth residue modulo the largest dyadic D used. This costs ≤1/D<32/t and makes height ≤D. For every integer j between 1 and D, a dyadic d≤j<2d ensures at least jP nonroots within depth j. Hence the number at depth ≥j+1 is at most (t−j)P. F347's scheduling criterion proves feasibility. One may try all eligible roots for a deterministic weighted solution. The proof bounds loss of original edges even if some redirected edges were already incident to the root.

## Checks

From Slot use PYTHONPATH="$PWD/research/foundations" python3.13 -B -P with offline.py. Compare first.txt. All roots checked across 24 fixtures using paths, binary trees, stars with tails and clustered paths. Tested inverse-fraction cost, root exclusion, simultaneous profile and aggregate bounds with integer arithmetic at t=16,32,64 and P=3,2,1 respectively. The aggregate constants are loose at these sizes. Finite checks establish construction invariants only. First pass 679872 precharged units plus one replay within 1800000. Inference unknown. Next seek an estimate without summing the same mass across scales.
