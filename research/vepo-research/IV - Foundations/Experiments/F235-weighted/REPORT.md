# The geometry of experimental cost

In F234's monotone replay model let n=D−1. Comparing the i-th item in list A with the j-th in list B costs

    D−i+j+2 = n+3−i+j

elementary acquisition attempts. Each comparison starts fresh, using F^(D−i) S F^j S and observing admission on the last step. A further S for object counts or a constant restart cost changes only the lower order. Both lists have n elements and distinct ranks. Let W_n be the minimax deterministic total price of discovering their interleaving, over the full monotone class. This is an abstract scaling experiment. Only D=2 was suggested by the Director's measured fixture. Nothing here estimates native runtime.

**Theorem.** There exists a computable constant C with

    W_n / n² → C,       28148301767/12600000000 ≤ C ≤ 68/29.

The interval is approximately [2.23399220, 2.34482759]. Ordinary head-to-head merging costs up to (3+o(1))n². A diagonal alternating instance forces only (2+o(1))n² by adjacent comparisons, missing a substantial cost of the worst setup geometry.

## From discrete decisions to a variational problem

For each fixed L≥2 let M(a,b) denote the optimal unweighted worst comparison count to merge lists of lengths a and b. These finite numbers can be computed by minimizing one plus the greater remaining depth over splitting cross comparisons on the set of possible interleavings. Let f_L be the upper concave envelope of

    ((b−a)/L, M(a,b)/L)   for a+b=L.

It is symmetric and takes values between zero and one. For any such polygonal f let

    V(f) = sup ∫₀² y(t) f(y'(t)) dt

over polygonal paths from y(0)=1 to y(2)=1 with |y'|≤1. Here t counts emitted elements divided by n, and y is one plus the excess of emitted B over emitted A divided by n. In particular 0≤y≤2. Then

    V(f_L) ≤ liminf W_n/n² ≤ limsup W_n/n² ≤ V(f_L) + 4 ceil(log₂(L+1))/L.

For the upper bound learn the composition of each consecutive block of L outputs, with a possibly shorter last block. Given the remaining sorted tails, test whether at least a A-items are in the next block of length w by comparing the a-th A with the (w−a+1)-th B. Search only the feasible count interval, so every query exists. Binary search takes at most ceil(log₂(L+1)) comparisons per block and each costs ≤2n+3. This gives the displayed surcharge. Within a full block use the exact unweighted method. Each comparison costs n y at the block entrance with additive error ≤L+3. Linearly interpolate its slope (b−a)/L. The price error including interpolation is O(nL) in total, and the final short block costs O(nL). This is negligible for fixed L.

For the converse restrict the merged word to an announced ordered sequence of full blocks of given compositions. Each block can contain an arbitrary internal interleaving independently. Comparisons across blocks are fixed. Whatever the strategy, each within-block adversary can answer to decrease its remaining worst unweighted depth by at most one. Thus all block lower bounds hold together even under interleaved probing. Charging the minimum price in each block gives the same integral up to O(nL), using the discrete points in place of the envelope.

To realize an envelope segment, mix its two endpoint compositions in the required proportions. More explicitly subdivide the path into finitely many pieces of duration ≤ε at slope changes and additional chosen points. Within each choose the desired number of each block type by flooring its real count at scale n/L. Total A and B counts can only decrease, leaving O_ε(L) items to append in fixed order. On each piece prices differ by at most O(ε) after normalization, plus vanishing rounding errors. The weighted lower integral approaches the prescribed one by taking n large then ε small. This proves the bounds for each fixed L. Letting L grow proves existence of C even without assuming convergence of an unweighted merge rate.

## Computing the path supremum

For any nonnegative symmetric concave polygonal f as above put c=f(0)>0. At a proposed maximum height H∈[1,2] define

    p_H(y) = min_{0<v≤1} (Hc−y f(v))/v,
    J(H) = 2Hc − 2 ∫₁ᴴ p_H(y) dy.

It suffices to minimize over positive vertices of the graph including the endpoint 1. On each linear segment the quotient is monotone or constant, and for the segment adjoining zero its minimum occurs at the positive end. The integrand is nonnegative. A path with maximum H has reward ≤J(H) since each traversal pays p_H(y) per unit vertical movement against the ideal rate Hc. There must be both an ascent and a descent across every height from 1 to H, and extra excursions cannot help.

The bound is attained at a maximizing H. Choose on each interval the minimizing slope v and write τ(H)=∫₁ᴴ dy/v. This is the time for the ascent. Switch points are proportional to H, since p_H(y)=H p_1(y/H). In particular τ(H)=H∫_{1/H}^1 du/v(u) increases continuously, from zero to at least one. Differentiating the piecewise integrals, the moving switch terms cancel and

    J'(H) = 2c(1−τ(H)) − 2 p_H(H).

Here p_H(H)=H p_1(1)≥0. Hence a maximum can be chosen with τ≤1. Ascend with the minimizing slopes, dwell at H for time 2−2τ and descend symmetrically. All inequalities become equalities. Rational polygon vertices yield finitely many piecewise quadratic expressions with rational breakpoints and coefficients, giving a finite evaluation of V(f). Combined with the preceding error bound this computes C to arbitrary prescribed precision, albeit with expensive local comparison games.

## Explicit bounds

For 0≤v≤1 an upper envelope is

    f(v) = min(1, 5/4−3v/4, 13/8−11v/8).

Use the even reflection. The first term is tape merge. For the others take chunks of 2 or 4 in the longer list. Compare their last element to the shorter head. Either emit the whole chunk at one comparison, or position and emit the shorter head at additional cost at most log₂(chunk size), also emitting the preceding long elements. With fewer than one chunk left use tape. Thus for chunk size h the normalized rate is at most

    (1+log₂ h)(1−v)/2 + (1+v)/(2h) + O(h/L).

This is the [Hwang–Lin binary merge idea](https://epubs.siam.org/doi/abs/10.1137/0201004?journalCode=smjcat). Concavity dominates f_L up to the same vanishing error. The minimizing slopes for p_H are 1/3, 3/5 and 1 as H/y crosses 5/4 and 13/8. Here p_H(H)=0. At H=40/29 the ascent spends 5/29 time at 3/5 and 24/29 at 1/3, so τ=1. The formula gives V(f)=68/29.

For a lower path spend 267/1000 of the ascending unit at v=1/2. At this imbalance, composition (1/4,3/4), counting interleavings gives normalized depth at least binary entropy up to o(1), thus ≥0.81−o(1) since 3^75<2^119. For the remaining time take v=13/63, corresponding to composition (25/63,38/63). Theorem 1 on [optimal tape merge at ratios through 38/25](https://arxiv.org/pdf/1610.03266) gives normalized depth 1−1/L at multiples of 63. Take L through multiples of 252 and reverse the slopes symmetrically for the descent. The explicit lower integral with values 0.81 and 1 yields the stated rational bound.

For tape merge itself, charging all 2n output steps with fictitious comparisons after a list runs out yields a leading constant at most three since y(t)≤1+min(t,2−t). The word starting with n−1 B items, then n A items and the final B approaches equality. Sol skew235 gave a separate preliminary strategy beating three by a fixed constant via one initial comparison followed by conditional grouping. The variational approach improves that bound and explains why local unweighted complexity contributes to the global price.

## Checks and limits

Python 3.13 -B small.py solves exact unweighted profiles through length ten and weighted equal-list games through size five, obtaining weighted costs 4,16,32,52,77. Its tape column is a loose upper check. profile.py computes the rational paths, searches the 1001-point lower mixture and checks the upper inequalities on a grid. partition.py exhausts block identification on every balanced word through eight items per list and blocks through eight. Counts 73297+102102+122956 structural cases excluding local loops. Inference unknown. The integral and direct-sum argument concern setup-weighted merging. No priority claim or uniform result for actual repositories.

Saved a8699e821bc3fe3290bf8d9b417f97e9061c3e4bcaf75d4c8e2f10af50a7feed, base d6036f206787580a4b0f6d8548b43e1579589ecf unchanged. EVIDENCE.sha256 digest e21f372e344f0eb0050d0fa1c70303a45112da6526d9a11c6b098bee09095961.

Next allow exact snapshots of prepared experiment states. Which manipulations can be shared without sharing the unknown observation itself?
