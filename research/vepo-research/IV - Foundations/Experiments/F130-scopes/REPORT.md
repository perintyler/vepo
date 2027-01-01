# A square-root law for the number of joint constraints

Take n≥k≥2 fair bits, with zero meaning failure. We may choose up to m≥1 subsets (scopes), each of size ≤k, and require each law within total variation δ of uniform, retaining exact single-bit marginals. All other dependence is unrestricted. Let W be the smallest worst probability of all zeros. Let r=floor(k/2), and D=Σ_{j=0}^r binom(n,j).

**Theorem.** For fixed k,

    W = Θ_k( max{δ, m^−1/2, n^−r} ).

A uniform version at δ=0 is

    −ln W = min{(ln m)/2, ln D} + O(k).

Always −ln W≥k ln 2 in the exact case, even at m=1. The additive remainder can matter for growing k. The result counts entire marginal distributions supplied by an oracle. It does not count individual outcomes.

## A converse using all nonnegative duals

At δ=0 write characters as products of the signs (−1)^bit. For any design let L be the downward closure of scopes plus all singletons and the empty set. Every nonconstant character indexed by L has expectation zero. These conditions are equivalent to the specified exact laws by Fourier inversion.

By finite LP duality the maximum atom equals the least uniform expectation of a nonnegative polynomial P supported on L in the character basis with P(0)≥1. Average P with its global sign reversal. This leaves only even degrees, retains the expectation and gives value at the all-zero input at least 1/2. Call the average Q. There are at most

    M=min(1+m 2^(k−1), Σ_{j=0}^r binom(n,2j))

possible even characters, including the constant. Pairing even sets with two subsets of size at most r by a deterministic equal split shows the second argument is at most D². Cauchy, Parseval and the [Bonami inequality](https://theoryofcomputing.org/articles/v009a029/) in the form proved in F127 give

    1/2 ≤ √M ‖Q‖₂ ≤ √M 3^(2r) E P.

The even projection is important when n is arbitrarily large compared with m and when k is odd. Since the exact laws are allowed for every δ, the lower bound persists. Also mix uniform with weight δ on a fair common bit copied to every coordinate (weight 1−δ on uniform). This gives at least δ/2.

## Designs

For any t≤n with binom(t,2r)≤m and t≥2r, measure every 2r-subset of the first t coordinates. Let H be the average of characters of degrees through r there, with D_t terms. Then H² majorizes the empty atom. The diagonal terms contribute 1/D_t. Every off-diagonal product is a nonconstant character in a queried scope and has expectation bounded above by 2δ. Thus W≤1/D_t+2δ. This uses the usual orthogonality method for bounded independence, compare [Peled, Yadin and Yehudayoff](https://arxiv.org/pdf/0801.0059).

Choose the largest feasible t. If t<n then

    m < binom(t+1,2r) ≤ binom(t+1,r)² ≤ 4 D_t².

So W≤max{1/D,2/√m}+2δ. This proves the theorem. A single full k-scope also gives W≤2^−k+δ. When m exceeds the number of distinct possible scopes, repetitions add no information.

A more economical exact design for many available vertices uses k−2 common bits and all pairs among t additional bits, one scope per pair including the common bits. Conditional on the common bits all vanishing, the other t bits are fair and pairwise independent. Hence for odd t≥3 the sharp failure for this design is 2^(2−k)/(t+1) by F129, attained by taking an independent core and an extremal pair law. For even t replace the denominator by t+2. Extra unused bits can copy an existing bit. In contrast, equally many disjoint k-scopes admit failure 2^−k by copying a single uniform word. Match n by adding unused bits where necessary.

## A sharper barrier for proofs using orthogonal characters

Sol scopes supplied an independent argument. Consider any family A of f≥1 characters with pairwise symmetric differences in L. The standard squared average gives failure at most 1/f under exact laws. Necessarily

    f² ≤ m 4^k + 3f − 2.

Indeed compress the supporting sets in a coordinate by deleting that coordinate whenever the reduced set is absent. This preserves size and the difference condition. Differences losing a coordinate stay in L. If one gains it, two original sets contained that coordinate and only one moved. The stationary set already had its lower neighbor present, and the new difference is the old difference with that neighbor. Iterate to a downward closed family, terminating because total sizes decrease.

Now the union of any two sets A,B in the family belongs to L, using the difference of A and B minus A. All ordered pairs whose union size is at least two thus occur within some scope's powerset, contributing at most m 4^k. There is one empty-union pair and at most 3(f−1) singleton-union pairs. The shared-core design admits 2^(k−2)(t+1) orthogonal characters by multiplying all core characters by either the constant or one satellite sign. Thus, given enough vertices, this proof method is optimal up to a universal factor at all k. The argument does not bound general nonnegative duals by the same constant.

## Evidence and next question

Python 3.13.12, python3.13 -B check.py. Enumerated outcomes for four shared-core designs, checking all scope marginals and the squared-score expectations with exact fractions. Failure masses 1/8, 1/24, 1/48, 1/96 for (k,t)=(3,3),(4,5),(5,5),(6,5). Charged 11976 of 200000. Inference costs unknown. Sol also independently obtained the common-core construction and the pair price. Manifest f7dcb5530f787c6b8a3f23a4650a8fb9ff1a298843588e5768b2b0ab9c672c1a. Thread 01a28d3f-a562-7c10-a64b-fa6c984a0347. Owner /Users/tyler/repos/vepo, Slot /Users/tyler/.vepo/slots.noindex/vepo/slot-27, ref vfr-1219-foundations, saved 7603e28bbab50d4ec4042bc1bd088db3ef5cff1002ef9fac763c8a1fa56267c9, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP clean 2bb27f6 at launch, observed upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c, PR 73 head 525bb7d41dd6ce97710304d7ec1aea943620d320. Historical controls unchanged. Experiments are in this private program directory.

The degree estimate and character argument are standard methods. The contribution here is their combination with a budget on distinct scopes, including a finite-size cutoff and approximate laws. Can randomizing a measurement across fresh runs avoid the price of certifying each scope separately?

