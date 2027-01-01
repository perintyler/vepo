# The general upper bound for known dense chains

Interleave m fixed named chains with N actions in total, m≥2. Every w consecutive actions meet all chains. A proposed vector of prefix lengths either passes or returns an earlier omitted and a later included action separated by at most w positions. All compatible orders must obey the same density and span constraints. For fixed m,w define

    β_m = 1−2^(1−m).

For any 1≤T≤N^m there exists a deterministic simultaneous design of O(N^m/T) checks leaving O(N T^β_m) possible prefix vectors in total. Thus two batches including an audit of all positive ranks cost

    O(N^(1+(m−1)β_m/(1+β_m))).

Choose T=N^((m−1)/(1+β_m)). Constants depend on m,w, and the hitting construction need not be efficient to find. The bound includes the exponents 4/3,13/7 and 12/5, removing F274's log factors. The proof combines a finite [net](https://doi.org/10.1007/BF02187876) with monotone boundaries on products of chains. It uses no knowledge of the hidden interleaving when choosing the probes.

## What is excluded by observing a short arc

As in F274 let t_i be the true position of the last included label on chain i of a candidate vector, or zero. Suppose the candidate is a prefix in an alternative order that meets every reported constraint. For a pair at cutoff distance g greater than a sufficient w-dependent constant, no recorded edge between the chains can have an endpoint between the cutoffs or within εg beyond, with ε=1/(100w²).

In the interior away from the endpoints the earlier-cut chain's label is excluded while the later-cut chain's label is included. At least one lies Ω(g/w) labels into its side of the alternative cut, by counting intervening elements of its own chain in the true order. Near a cutoff, the label of that chain is at most w(εg+2w+2) places from the alternative cut by density, while the other label is at least (g−εg−2w)/w−2 places from it. Both contradict a reported span ≤w for large g. Only the two endpoint positions of the arc are used.

Sol net275 warned that a prefix respecting the edge directions alone may be pinned to a slice one count wide. For example take ABC repeated, w=5, and the edges A_(6d)→B_(6d+1) and B_(6d)→C_(6d). For A and C counts 2d and 10d the only ideal B count is 6d. But such a prefix is impossible in any compatible layout for d≥2. The first omitted B must occur within five positions and its named predecessor lies at least 4d positions ahead of the cut. This distinction justifies the use of full cells below.

## Designing a batch without knowing any of the projected orders

For each j from 1 to m−1 put

    d_j=T^(2^(j−m)),    k=m−j+1.

Consider all partitions into k groups and one designated representative chain per group. This costs a constant factor. Ignore d_j>N. Bounded T can use all queries, so assume every d_j is sufficiently large. Use a grid of consecutive integer bins of length floor(δ d_j) on each representative count axis, with truncation at endpoints and a small constant δ depending on m,w.

For analysis only, expand a representative count into the counts of all members of its group at the true time of that representative's last included label, or at time zero for count zero. The map within each group is coordinatewise nondecreasing. Select representatives' test points as described below, and for each test **every completion** on the remaining m−k axes. This includes those unknown expansions.

Given the eventual transcript, consider all representative bins in product. Retain a cell if every point's expansion respects all recorded negative edges. Remove any cell visited by the true path of representative counts. The resulting union contains none of the selected points. If such a point were tested, its expansion could neither fail, since the reported edge would contradict retention, nor pass, since the cell would have been removed.

There are at most exp(O(N/d_j)) choices of this union even when the true word varies. An edge within a group always holds on its expanded counts. Between groups, a violation specifies a lower interval on one axis and an upper interval on another, since expansion is monotone. A cell failing even one point for that directed group pair belongs to a union of such corner rectangles on the grid. Each such union has a monotone staircase boundary, encodable in O(N/d_j) bits by unit steps. Intersect the allowed masks over the constantly many directed pairs. The cells on the true representative path form one monotone grid walk of length O(N/d_j), also encodable in that bound. No encoding of the fine expansion maps is needed.

If T≤N^k, choose O(N^k/T) uniform representative points with replacement. A particular union of more than C N T/d_j integer points is missed with probability at most exp(−Ω(C N/d_j)). The finite union bound gives a deterministic hitting set for a large enough constant, selectable by exhaustive search over all such masks. If T>N^k the same bound on residual size holds trivially without testing since d_j≤N. The cost of completions for each partition is O(N^m/T).

## Why surviving points land in full cells

Order the cutoff times and sort the m−1 successive gap sizes increasingly as g_1,…,g_{m−1}. Use the first j with g_j≥d_j. Join across the preceding j−1 gaps to form the k groups. Their internal time diameters are ≤m√d_j since d_{j−1}=√d_j, or zero for singletons. Every two groups have distance at least d_j. The assumed lower bound on T makes these diameters a small fraction of εd_j.

In the representative cell containing the candidate's representative counts, every true expansion uses group times differing from each original member cutoff by at most m√d_j+w(δ d_j+1). This is below εd_j/2 for suitable constants. A cross-group violation would have its short arc in the excluded interval of that pair. Within-group violations are impossible. Also the cell cannot meet the true path since different groups' representative times are farther apart than the changes of time allowed by the cell and the maximum delay w before a next visit. Thus the representative vector belongs to the unhit union just counted.

For fixed time order and order of the gaps, filling in group members from representative counts costs at most O(∏_{i<j}d_i) choices by the integer gaps on the joined edges. Each actual cutoff time determines the count. The product equals d_j/T^(2^(1−m)). Multiplying by the union bound gives O(N T^β_m). If there is no such j, count the first cutoff and all gaps directly to obtain O(N∏d_i)=O(N T^β_m). There are only constantly many order patterns. Querying all remaining candidates recovers the true chain of positives.

## Controls

Python 3.13 -B count.py. Every pair of monotone maps from six or seven values into three, combined with all 20 three-by-three staircase masks, was projected onto a three-bin grid on each axis. Direct full-cell evaluation equaled the extreme-corner test, attaining exactly 20 distinct coarse masks at both sizes. Exact rational exponent checks through m=65 and the thin-slice controls also passed. Total 376544 structural units. Inference unknown. EVIDENCE.sha256 digest ca5d291915e4e16321c12e3aa1460d4da55452c5016e46b442616dd3365ee8cc. Saved ac8746131a26c02041c151141d32c2e860443c0d5569ce7a5db33cce5e788293, Git base d6036f206787580a4b0f6d8548b43e1579589ecf unchanged.

Next extend F273's hidden projection construction to m chains. Does the full sequence of squared scales reflect a matching impossibility theorem?
