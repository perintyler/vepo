# An exact law for missing verification histories

Saved d4a703757f3aac59aebddf74e71a62ffeb5b401cce518184cb838af18731d756, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 116b0a479babf16a1c4cdbd5066b9e31add3be983745c9f404531daacee37b43. This extends F335 to any number of absent views. Compare [randomized regret](https://arxiv.org/abs/1401.7043) and [decision trees on simplicial complexes](https://www.combinatorics.org/ojs/index.php/eljc/article/view/v12i1r3). Here the projected edge capacities and a saturating family of workloads yield a closed form without enumerating policies or laws.

## Rule and answer

There are m≥1 ordinary and k≥1 special checks, n=m+k. Only the m population tables obtained by omitting one ordinary check are given, each uniform. All correlations compatible with those tables are allowed. Decide if successes exceed r, 0≤r<n. Make n−1 distinct inspections adaptively. Cost is probability of an unresolved answer under unrestricted completions. Minimize worst excess over a planner knowing the joint law. Draw coins privately after nature fixes the law.

Define c_j=C(k−1,j)C(m,r−j) for 0≤j<k, zero otherwise. Write C=Σ c_j=C(n−1,r), and

    d=max(0, max_j [c_j − (k−j)c_(j−1) − (j+1)c_(j+1)]).

The exact minimax regret is

    [C(1−1/k) + d/(k(k+1))] / 2^(n−1).

Pick a uniformly random special index to reserve. Inspect the other k−1 special checks. With j successes among these, omit the reserve unless j is the unique positive correction index in d. At that index omit an ordinary check instead with probability d/((k+1)c_j). Finish every other check. An early conclusive answer may stop the plan.

For k≥2 this isolates the entire price of losing the smaller tables relative to F334. Only j=0 or j=k−1 can require correction. At j=0 it occurs precisely when kr≤m, and at j=k−1 precisely when k(n−1−r)≤m. These are disjoint since m≥1 and k≥2. For k=1 always split equally. The decision requires only a count, one random index and at most one further coin.

## Projection

In units of 2^(1−n), each policy has uniform cost C by the iid distribution of inspected bits. For any other compatible law its density relative to uniform is

    1 + (−1)^(|x|+|y|−r) h(x)

for special pattern x, ordinary pattern y and arbitrary h in [−1,1] on the special cube. This follows by cancellation along each ordinary direction. Maximize regret over h at sign vectors by convexity. A leaf is an edge. Its deviation vanishes on ordinary edges. An unresolved special edge from x to x' contributes (h(x)−h(x'))/2. Call h=−1 vertices negative.

For each fixed ordinary vector contract ordinary queries along their known answers. The remaining tree tests at least k−1 special bits. Every special edge left unqueried with j successes at the lower endpoint corresponds to a distinct length k−1 transcript of weight j. Thus there are at most C(k−1,j) such edges and an unresolved one requires ordinary weight r−j. Sol layers336 independently proved the bound by Pascal induction. Hence the expected numbers u_j of unresolved special edges by layer satisfy 0≤u_j≤c_j. Every vector in this box is attained by the reserve policy with conditional special omission probabilities u_j/c_j (arbitrary when c_j vanishes).

The planner can symmetrize over special labels without increasing worst regret. Its deviation becomes Σ_j u_j(x_(j+1)−x_j), with x_j the fraction negative on layer j. Write D_j=u_(j−1)−u_j for 0≤j≤k, with u outside its range zero. Then deviation equals Σ_j D_j x_j.

## Exact worst case for any symmetric planner

Write L_j=(k−j)/k and R_j=j/k. Let t_j be the fraction of capacity c_j occupied by the informed planner's favorable edges (negative to positive), set to zero at zero capacity. Each contributes one unit of improvement. Disjoint endpoints within each ordinary vector imply

    L_j t_j ≤ x_j ≤ 1−R_j t_(j−1)

by counting negative starts and positive ends, taking exterior t zero. Ignoring unfavorable edges gives the upper bound max Σ_j D_j x_j + Σ_j c_j t_j over these intervals and 0≤t≤1. Every interval is nonempty as L_j+R_j=1. Choose the endpoint according to the sign of D_j. The resulting objective is affine in t, thus maximized at binary t.

This relaxation is exact. Pick one distinguished special axis. When t_j=1 set the lower and upper endpoints of every edge of that axis from layer j negative and positive respectively. All assigned pairs are disjoint. Fill free vertices in each layer to maximize D_j x_j. This attains the specified endpoints of the intervals. The informed policy reserves that axis, omits it at counts j with t_j=1 and otherwise omits an ordinary bit. Thus every counted improvement is realized with no adverse edges. The adversary's exponential search has reduced to k independent binary choices.

## Closing the bound

Write z_+=max(z,0). Taking all t equal to one gives C−Σu_j/k by telescoping. Switching individual t to zero when beneficial yields exact worst regret in edge units

    C − Σu_j/k + Σ_j [L_j (u_j−u_(j−1))_+
                     + R_(j+1) (u_j−u_(j+1))_+ − c_j]_+.

At u=c a positive term requires a strict peak. Its value is the corresponding positive gap in d divided by k. At interior j with c_j>0, put a=r−j, b=m−a. The weighted neighboring sum divided by c_j equals

    j b/(a+1) + (k−1−j) a/(b+1) ≥ 1,

since a²+b²−ab≥1 for nonnegative integers with a+b=m≥1. At the extremes the binomial ratios give exactly the stated conditions, so at most one peak needs correction.

If no gap exists, u=c minimizes the base term and pays no penalty. Otherwise let j be the peak and z=c_j−u_j. The objective is at least

    C(1−1/k) + z/k + [d−(k+1)z]_+/k,

because the neighbors cannot exceed their capacities. This is minimized at z=d/(k+1). Set only that entry lower. The new value is at least each neighbor since it is (k c_j+(k−j)c_(j−1)+(j+1)c_(j+1))/(k+1) and each existing neighbor has coefficient at least one. No new strict peak is created. The penalty vanishes and the bound is attained. This also shows the optimal symmetric counts are unique. When another c is positive and d>0, random fixed omissions cannot implement their differing fractions.

## Checks

Python3.13 -B offline.py reproduces first.txt. An independent DP on ordinary counts and special partial assignments computes informed optima. It checks all sign laws at k=2,3 with m=1..3 through the middle threshold, remaining thresholds by complementation. For k=4,m=1 it checks signs invariant inside two pairs and five distinguished-axis laws per threshold, a restricted family. Separately the projected formula and its proposed optimizer agreed for all 9702 triples with k,m=1..21, including 1970 positive gaps. 662409 structural units per pass, one replay reserved. Inference unknown. Next ask how many deterministic contingencies implement this optimum and whether a less expensive representation suffices on large systems.
