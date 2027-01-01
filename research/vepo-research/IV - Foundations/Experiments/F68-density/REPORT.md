# A direct sum up to constants for every fixed wave count

There are d independent length-n rational vectors with known sums one, arbitrary signs. A probe is any rational scalar linear measurement, allowed to mix every entry of every task. A deterministic protocol in r waves must certify at least one nonzero coordinate per block. Let R_i be cumulative measured rank including initial block sums through wave i. Let q_1,…,q_r be positive integers as equal as possible with sum d+r−1.

**Theorem.** On some transcript of every correct protocol,

    ∏ R_i ≥ n ∏ q_i.

Consequently total calls b for n≥2 satisfy

    b ≥ max{d, (n∏ q_i)^(1/r) − d} ≥ max{d, d n^(1/r)/r − d}.

Separate balanced search on each block costs ≤dr(ceil(n^(1/r))−1). Thus the optimum is Θ_r(d n^(1/r)) uniformly in d,n≥2 for each fixed r. The constants depend on r. F67 gives exact sums for one and two waves. This does not settle exact additivity or the fully adaptive dependence as r grows.

## Sparse explanations of partial observations

At transcript V, the span of measured rows, let f be the known response functional. For a coordinate set S let E_S be its coordinate subspace. Define h(S) as the minimum support of a vector representing f on V∩E_S by dot product. Restricting the representing vector to S never hurts. Write h_T=max_{|S|≤T} h(S) for real T≥0. Initially h_T=min(d,floor(T/n)) since a full block is required to reveal its sum and one entry suffices to represent it.

Here is the step that deals with coupling. For an enlarged row space W of rank R and any a>0 choose U maximizing

    ρ(U) − |U|/a,    ρ(U)=dim(W∩E_U).

Comparison to the empty set gives |U|≤aR. For any S,

    ρ(U∪S) − ρ(U) ≤ |S outside U|/a.

Take a sparsest vector y representing old answers on V∩E_U. Extend f to match y on W∩E_U, which is consistent on the intersection. Complete the functional on W arbitrarily. All answers are rational and some full input realizes them.

For this one extension and **all** S, on W∩E_S subtract the response of y. The residual vanishes on rows supported in U. It factors through projection to S outside U, of rank at most ρ(U∪S)−ρ(U) since W∩E_U is killed by projection on W∩E_(U∪S). Any linear functional on this image is a combination of at most its dimension many coordinate projections. Thus

    h'_T ≤ h_(aR) + floor(T/a).

This maximization is a density threshold on a linear matroid. In fact |U|−ρ(U) is the column rank on U of a matrix with kernel W. Compare the principal partition methods of [Soto](https://arxiv.org/pdf/1007.2152). Here the threshold controls the support needed to explain arbitrary new restrictions. The affine search context comes from [Rossman](https://users.cs.duke.edu/~br148/single-element-recovery.pdf). The issue beyond the single-output theorem is preserving many necessary coordinates even when later replies become coupled.

## Closing the argument

Apply that step only through wave r−1. After the last queries are specified let K be all individually measured coordinates, e_j in the final row span. Then |K|≤R_r. In every block its portion K_i must carry a known nonzero form already in V∩E_(K_i) on the penultimate transcript. Otherwise extend by zero on these coordinates, consistently answer the last wave and leave no fixed nonzero coordinate in the block. A coordinate outside K takes zero somewhere on every final affine fiber. Therefore any representation on V∩E_K needs at least d entries, so h_(R_r)≥d **before** the last wave.

For a_0=n this implies

    d ≤ Σ_{i<r} floor(a_i R_i/a_(i−1)) + floor(R_r/a_(r−1)).

Sol density_proof independently verified the step and suggested the integer sharpening. To avoid assuming future adaptive ranks, each time the new R_i becomes known choose a_i=(1−ε)q_i a_(i−1)/R_i for i<r. The final term must then be ≥q_r, yielding ∏ R_i ≥ (1−ε)^(r−1)n∏ q_i. Choose ε>0 so small that the integer product cannot fall one below n∏ q_i. For r=1 the endpoint gives R_1≥nd directly. Also any leaf must measure one individual coordinate per block, linearly independent modulo the initial sums since n≥2, so b≥d. Since R_i≤d+b and every q_i≥d/r, the cost bound follows. Combining the two terms gives for example b≥d n^(1/r)/(2r).

## Evidence

Python 3.13.12 seed 68, deterministic python3.13 -B verify.py. Eighteen systems of two blocks of size three, three extension steps each. Compared exact minimum supports on all 3456 coordinate sets against the constructive step. Twelve of 54 maximizing sets were nonempty and proper. This tests consistency and the support estimate, without enumerating adaptive protocols. 79200 structural units reserved for these checks, unused allowances for additional tests and retries. Manifest 6981e5090826fef877146032bb9671c28b709c3188a9ec5388ede258bc50a7dc. No source change, timing or model cost estimate. Thread 01a28d3f-a562-7c10-a64b-fa6c984a0347. Owner /Users/tyler/repos/vepo, Slot /Users/tyler/.vepo/slots.noindex/vepo/slot-27, ref vfr-1219-foundations, saved 0237b6694d21a32b1fd5195252ce8ed37a042e402c3f1ef24d8966f6ec0bc3ff, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP clean 2bb27f6 at launch, observed upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c, PR 73 head 525bb7d41dd6ce97710304d7ec1aea943620d320. Historical controls unchanged. Experiments are in this private program directory.

Next distinguish whether the loss with many rounds comes from charging cumulative rank repeatedly or from true coding opportunities.
