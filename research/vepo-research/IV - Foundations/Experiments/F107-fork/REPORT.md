# Exact optimal fork timing for hidden inherited failures

An extension of length ℓ costs ℓ and survives with probability exp(−ℓ), independently on distinct arcs of a finite rooted tree. A terminal implementation succeeds exactly when its entire path survives. All paths have length T, fixed before any observation. There is no branching charge, feedback or reconvergence. Write W=−ln P(all implementations fail), C for total arc length and R(T)=sup W/C. Independent starts add W and C.

**Theorem.** Synchronous binary splitting achieves the optimal limiting exponent per work over **all** finite trees:

    exp(T) R(T) → κ,       0.306334912664 < κ < 0.306334912665.

The same κ governs the discrete model when p→1 and L(1−p)→∞. Write

    L(b)=Σ_{j≥1} 2^(−j) ln(2^j b−1),    P(b)=Π_{j≥1}(1−1/(2^j b)).

Use the larger root b≥1 of L(b)=b. Then κ=P(b)/b. An optimal limiting schedule ends with arcs of length ln b, with b≈1.660561423397. The intervals approach ln 4 further up the tree, excluding a long initial stem. Length here is cumulative failure hazard, with a constant cost per unit. Empirical code-generation rates need not obey that law.

## Reduction to finite leaf caps

Prepending length ℓ to a subtree of failure exponent x gives

    f_ℓ(x)=−ln(1−exp(−ℓ)(1−exp(−x))).

Forks add x. Sol fork_shape proved exp(T)R(T) is nonincreasing. Cut at depth T−t and use f_ℓ(x)≤exp(−ℓ)x to compare with exp(t)R(t) for the suffixes, whose total length is at most C. The normalized ratio is bounded at positive t. For example, cut a tree of height one at a depth in [1/4,1/2] with at most 4C crossing arcs by integration. A successful path requires survival to the cut, whose exponent is bounded by 4C times −ln(1−exp(−1/4)) by subadditivity of f (splitting all shared prefixes). Positivity of the limiting ratio follows from the construction below.

For the upper bound it suffices to consider caps on leaf count growing slower than exp(T). Here is the direct argument suggested by Sol flux_audit. Charge each arc to its first descendant leaf in depth-first order. Partition the ordered leaves greedily into blocks whose charge reaches M=exp(T/2), allowing a final smaller block. Each leaf has charge at most T. The tree induced by one block has cost at most M+2T, since previously charged arcs lie on the path to its first leaf. Total duplicated cost is at most CT/M. Making duplicate arcs independent only increases W by subadditivity. Thus some block retains at least 1/(1+T/M) of the original ratio.

Cut that block at depth t between T−1/T and T−1/(2T), avoiding vertices and with width ≤2T(M+2T), by integration. Truncation increases W and decreases cost. The normalized ratio loses at most a factor exp(1/T). The cap at height t is o(exp(t)), so all such capped trees have W=o(1) by splitting everything into independent paths. Below we again call this height T.

## Stationarity

At fixed height and finite leaf cap a maximum exists. Suppress unary vertices, take finitely many topologies with compact time simplices allowing zero lengths, and contract zero lengths and redundant tips. Failure probability is strictly positive at positive height, including at degeneracies. Retain a best component at the free root by additivity. It has a positive initial arc, and all interior forks have positive incident lengths.

Put A=C/W for the maximizer, so AW−C has maximum zero with A fixed. Write x for the local subtree exponent and λ for the derivative of AW with respect to x. At the root λ=A and at forks λ passes unchanged to all children. In the forward direction along an arc,

    x'=exp(x)−1,    λ'=−λ exp(x).

These identities follow by differentiating f. Hence a_e=λ(exp(x)−1) and b_e=1+a_e are constant per arc e. The local derivative decreases to zero at terminal endpoints. Arc length is ln((λ_start+a_e)/(λ_end+a_e)).

Move a fork with k children slightly later, holding the other times fixed. Stationarity gives a_parent−Σ a_i=k−1 from the surplus derivative. Thus b_parent=Σ b_i. Also

    1+a_parent/λ = Π_i (1+a_i/λ).

Introducing a new fork grouping just children i,j infinitesimally later gives surplus derivative 1−a_i a_j/λ. It cannot be positive, so a_i a_j≥λ. For k≥3 the product expansion would imply a_parent−Σ a_i≥C(k,2)>k−1. Hence each interior fork is binary and λ=a_1 a_2. These variations do not change terminal depths or leaf count.

## Telescoping over the topology

Write B for b on the top arc. It is the sum of b over terminal arcs. Denote by I all arcs ending at a fork except the top arc. A tree with only one arc has vanishing normalized ratio at large T and is omitted. Summing lengths gives

    C = ln(A+B−1) + Σ_{e in I} ln(b_e−1),
    T = ln(A+B−1) + Σ_{e in I on path} ln(1−1/b_e) − ln b_leaf.

Indeed at a fork the parent denominator in the length ratio is b_1 b_2, and the two child numerators are a_1 b_2 and a_2 b_1.

Set g(u)=(u−1)ln(u−1)−u ln u, g(1)=0. Multiply each path identity by its terminal b and sum over leaves. Using W=ln(1+(B−1)/A) gives

    0 = AW−C
      = (A+B−1)ln(A+B−1) − A ln A − BT
        − Σ_leaves b_e ln b_e + Σ_{e in I} g(b_e).


## A sharp concavity inequality

Define V(b)=−Σ_{j≥1}2^(−j) g(2^j b) on b≥1. This is O(ln(2b)), since −g(u)=ln u+(u−1)ln(1+1/(u−1)) for u>1. It is strictly concave by strict convexity of g on (1,∞). For u≥2,

    V(u)=2V(u/2)+g(u).

Thus g(parent)≤V(parent)−V(left)−V(right), with equality only for equal child masses. Telescope over internal vertices including the top fork. Put φ(b)=ln b+V(b)/b and m=min_{b≥1} φ(b). We obtain

    0 ≤ (A+B−1)ln(A+B−1)−A ln A−BT−Bm+V(B)−g(B).

Consider capped maximizers with exp(T)/A bounded away from zero. Since it is bounded above, ln A=T+O(1). Since W=o(1), (B−1)/A=exp(W)−1=o(1). The first difference equals (B−1)(ln A+1)+o(B), by the mean value theorem. Hence B must diverge, as bounded B would leave a diverging negative term −ln A. Divide by B and discard the nonpositive −(ln A+1)/B. This proves exp(T)/A≤exp(1−m+o(1)).

Expand V=L−b ln P. Termwise differentiation, justified by geometric tails locally uniformly, gives bφ′=1−L/b. L(b)−b is strictly concave, negative at 1 and 2 and positive at 3/2 (certificates below). There are precisely two roots on [1,∞). The larger is the global minimum of φ, since φ(1)=φ(2) by the recurrence for V and g(2)=−2 ln 2, and φ increases strictly from the larger root onward. There exp(1−m)=P(b)/b.

## Attainment in the limit

Take J fork levels, each splitting in two, mass b on every terminal arc, B=2^J b and A=B³. Here A is a construction parameter, with no condition on C/W at finite J. Number arc layers i=0 to J from bottom to top, set a_i=2^i b−1 and use lengths

    ln((u_i+a_i)/(d_i+a_i)),     d_0=0, d_i=a_(i−1)² for i>0,
    u_J=A, u_i=a_i² for i<J.

These are positive. The bottom length is ln b, the interior lengths ln(4−2/(2^(i−1)b)). By induction the chance of success starting on arc i is a_i/(u_i+a_i). Indeed the two children each have chance 1/(1+a_(i−1)), giving union chance a_i/(d_i+a_i) before paying the arc survival factor. Thus W∼B/A. The same telescoping formulas for C and T give C/B→L(b)/b=1 and exp(T)/A→P(b)/b. This attains the bound along an unbounded sequence, sufficient by monotonicity.

Every equal-stage discrete tree of mesh t is a continuous tree with cost scaled by t. Conversely for a sequence of finite continuous trees with heights T tending to infinity, round their finitely many vertex times to the nearest mesh T/L with L chosen individually large enough for relative error in W/C below 1/T and mesh below 1/T. Preserve order along positive arcs and subdivide. Continuity for each fixed tree suffices. The joint limit of F106 therefore equals the continuous constant.

## Checks and limits

Python 3.13.12, run python3.13 -B exact.py and python3.13 -B tree.py. The first encloses logarithms by the series in (b−1)/(b+1) with geometric remainder. Use L(b)=2 ln 2+ln b−Σ_{k≥1} 1/[k b^k(2^(k+1)−1)] whose tail after 80 is bounded by 2^−80. The omitted product after 64 factors is at least 1−2^−64 by summing losses. Rational bounds give 1.660561423397<b<1.660561423398 and the stated κ enclosure. The second computes survival and length directly to 48 fork levels, matching to 11 decimal places. Numerical agreement tests the construction only. The proposed scalar differential relaxation in PLAN was superseded by the topology inequality. Sol fork_shape and flux_audit independently contributed the cut and cap arguments, with the latter also auditing local perturbations, cancellations and strict positivity. 7336+3120 charged under 180000. Costs of inference unknown. Evidence manifest 5658c5e9e70eddea1719a04136bd25e48379cefa07f87364eb642bdd801a870c. Thread 01a28d3f-a562-7c10-a64b-fa6c984a0347. Owner /Users/tyler/repos/vepo, Slot /Users/tyler/.vepo/slots.noindex/vepo/slot-27, ref vfr-1219-foundations, saved 39a073cc1872d72525d1ff884ec1fb8550fb14a45f20d01e1c38cc6b83381a2a, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP clean 2bb27f6 at launch, observed upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c, PR 73 head 525bb7d41dd6ce97710304d7ec1aea943620d320. Historical controls unchanged. Experiments are in this private program directory.

[Lyons and Peres, chapter 5](https://rdlyons.pages.iu.edu/prbtree/book_online.pdf) develop percolation and resistance bounds for trees. [Glasserman and coauthors](https://research.ibm.com/publications/a-large-deviations-perspective-on-the-efficiency-of-multilevel-splitting) analyze splitting for rare-event simulation. Here the plan pays for every arc before seeing any outcomes, and optimizes a terminal success exponent over arbitrary ultrametric trees. The exact constant relies on that objective, unlimited parallelism, independent innovations, fatal inherited failures and linear cost. No priority claim or real workload fit. If checking every output competes for a limited resource, what is the exact trade between checking and generation?
