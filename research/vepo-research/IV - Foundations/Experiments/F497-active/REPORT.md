# Adaptive checks of ground truth under a global budget

Saved e314685c2c9f8593a6ed93350efe778a7121421b828cdf80458c1f3bf072b640, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 72c48dd6abe41d09e89efbf1d49677385868751327080855534d616f3176b274. Keep F493 and allow L≤floor(B/h) truth queries, selected at arbitrary times based on all previous observations. Write M=floor(B/h), k=min(h,floor ln M)→∞ and d as in F496 with this k and L. Then the uniform .03 expected absolute error horizon for odd majority pricing is

    Θ(h k (1+d)²).

Thus adaptive selection of tasks to verify cannot improve the order in this model. A particular mixture may benefit. The experiment assumes independent tasks and no information about them except the replies and truth queries. [Lee and Valiant](https://www.ias.edu/sites/default/files/LeeValiant_Uncertainty.pdf) consider fully adaptive coin sampling. Here hidden truth creates a second resource with its own conditional information bound.

## Upper

Use M full panels, preselect L to label. F496 requires independent sources. If L≤M/2 use the remaining panels for agreement, losing at most a bounded factor in k and 1+d. Otherwise label half and ignore any spare queries, giving the full labeled order by F489. More explicitly, decreasing k by at most two allows at least floor(d/2) whenever d≥2 and k is large, by monotonicity of φ in both arguments.

## Reduction and hard laws

As Sol target497 observed, strengthen the experiment by completing the selected task's full h-panel immediately before revealing its label. Future votes for that task are read from the completed panel. This gives at most B+hL≤2B raw votes, all of them on as-yet-unverified tasks, and L truth queries. It can reproduce the original transcript exactly. Repeat queries need no additional random draw.

Use F496's lower pair with J=min(h,64k), r=min(J,64(d+1)), a=c√(J/h) and c sufficiently small. Add to both a common mixture component of weight 1/4, uniform on the J advantages

    x_j=2ρ_j,     ρ_j=√(j/h)/16,    1≤j≤J.

The majority-error gap remains >.09. All advantages are at most (1/8)√(J/h). The signed moment differences in X before assigning a truth sign satisfy

    Δ_j=0 for j≤r or even j≤J,
    |Δ_j|≤(C c j/√(hJ))^j for 1≤j≤J,
    |Δ_j|≤2 a^j for j>J.

These follow directly from the F495 even factors. The common component prevents a rare outcome selected from many inexpensive pilots from providing a large conditional advantage.

## Uniform prefix calculation

For a prefix of length n≤h with sum S define

    f(z)=(1+z)^((n+S)/2)(1−z)^((n−S)/2).

Let D be its likelihood relative to fair votes under either law, averaging both truth signs. At radius ρ=ρ_j the complex modulus of f is at most exp(ρ|S|+2hρ²) by the logarithm series. Meanwhile D≥(8J)^(−1) exp(2ρ|S|−8hρ²) by retaining the common point with sign aligned to S and using ln(1+u)≥u−2u² for |u|≤1/8. Therefore

    |[z^i] f|/D ≤ 8J exp(10hρ²) ρ^(−i).

This holds for every history regardless of why it was selected. For 1≤i≤J take ρ=ρ_i and multiply by the moment difference at i. The bound becomes 8J(C' c √(i/J))^i. For i>J take ρ=ρ_J to obtain at most 16J(C''c)^i. These estimates also hold for f(−z). Replacing f by z f in a numerator gains an extra factor ρ≤√(J/h)/16.

On an unverified task the likelihood uses the even part, so all differences through J disappear. Before querying another vote the signed mean numerator is the integral of z f(z) against the symmetric signed law. Denominators differ relatively by O(J 4^(−J)) and predictive means differ by O(√(J/h) J 4^(−J)) by support and the numerator estimate. Take c sufficiently small throughout. If J=h the predictive differences vanish exactly since n+1≤h. Otherwise conditional KL summed over all vote requests is O(M J³ 16^(−J))=o(1), since the probabilities stay bounded away from zero and one.

At a truth query, use the likelihood of one sign divided by twice D. Raw likelihood differences through r vanish. For r<J the conditional probability discrepancy is at most

    C J [exp(−φ_J(r)/2) + 4^(−J)].

Indeed each remaining low-order summand is bounded by 8J·2^(−i) exp(−φ_J(i)/2). The displayed expression times L vanishes since φ_J(r)≥64φ_k(d+1)/(1+ln 64)>10 ln L and also dominates 10 ln J for large J when r<J (use r≥64). For r=J only the high tail remains, absent if J=h and negligible otherwise. These bounds compare true conditional probabilities at a common history because the allocation rule contributes no likelihood factor depending on the latent world.

To combine KL and probability bounds, first replace only the vote kernels of the first experiment with those of the second at every history, keeping truth kernels fixed. Pinsker and the KL chain rule give o(1) total variation. Then change the truth kernels by sequential coupling, paying at most L times the uniform discrepancy. Thus the original experiments are asymptotically indistinguishable, proving the claimed lower bound.

## Check

Python3.13.12 -B offline.py reproduces first.txt, 738352 charged terms including replay. It uses exact rational signed contrasts and a rational rounding of the common grid for h=16 and 36. Every prefix checks marginalization of the completed likelihood, early raw cancellation, and the dominance of the completion-plus-truth absolute contrast over the truth-only marginal. Reported ratios use the common grid alone as reference, before scaling by its mixture weight or normalizing the contrast. At h=36,J=8,r=2 the largest such ratio for revealing truth and all remaining replies is about 2.82e−7. These are diagnostics for the analytic bounds. Inference unknown. Next translate stopped log identifiability into a cost certificate for a concrete Vepo planner.
