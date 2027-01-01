# When is a shared ancestry of implementations worth the risk?

A unit of inference extends one existing state by one stage. A terminal implementation needs L successive stages. A new stage is sound given a sound parent with probability p∈(0,1), independently across new vertices. A bad ancestor invalidates every descendant. There is no intermediate feedback. The scheduler can choose any finite rooted tree with a free ground root and all leaves at depth L, paying one per other vertex, including each terminal candidate. Perfect terminal checks identify a successful leaf if one exists. Arbitrarily many independent agents can work at each level. No extra cost for branching, no reconvergence and no partial credit.

Let η_L be the supremum over trees of −ln P(no success) per paid vertex. At fixed L this is the exact asymptotic failure exponent per unit work as the total budget grows. The upper bound is definitional. For the lower bound repeat any near-optimal finite tree independently, wasting at most one copy of work.

**Theorems.**

1. For fixed p, η_L/p^L decreases weakly to a strictly positive computable constant c(p). A finite tree search with depth h and size cap about p^(−h/2) gives certified relative error O_p(h p^(h/2)).
2. For p→1 and L(1−p)→∞ jointly, η_L is asymptotic to κ (−ln p) p^L for a universal computable constant κ between 3/(8 ln 4) and 1/2. It equals sup_{t>0} c(exp(−t))/t.
3. Thus sharing changes the number of complete independent attempts needed for a given exponent by a factor asymptotic to c(p)L at fixed p, or κ L(1−p) in the second regime. Full-chain replication has exponent −ln(1−p^L)/L. The comparison is of rates after optimizing the large-work limit, not fixed-budget success at arbitrary L.

## Exponent recursion and a resistance bound

A forest of independent branches adds exponents. Prepending one shared vertex applies

    f(x)=−ln(1−p+p exp(−x)),       f(∞)=−ln(1−p).

This increasing concave function is subadditive and bounded by px. Cutting off the first generation thus gives η_(L+1)≤p η_L. The same subadditivity shows that splitting any shared vertex into independent copies with disjoint descendant lists can only increase the exponent. This relaxation costs work.

If n_i is the number of paid vertices at depth i, then the root exponent W satisfies

    1/W ≥ Σ_(i=1)^L (1−p)/(2 p^i n_i).

Indeed 1/f(x)−1/(px) is increasing. The derivative has this sign since f(x)/x≥√(p f'(x)), by concavity of log f' and the integral geometric mean bound. Its limit at zero is (1−p)/(2p). At each level upper bound the sum of f applied to the child totals by n_i times f at their mean, then iterate the reciprocal inequality. Cauchy gives

    η_L ≤ 2(1−√p)² p^L / [(1−p)(1−p^(L/2))²].

The relaxed optimum has populations proportional to p^(−i/2). This does not make such a schedule exactly optimal in an integral tree. Compare [Lyons and Peres, Probability on Trees and Networks, chapter 5](https://rdlyons.pages.iu.edu/prbtree/book_online.pdf) on adapted resistances (1−p)/p^i for independent tree percolation. We work directly with negative log failure, which adds over independent starts.

Sol ancestry obtained the complementary bound W≤n_i[−ln(1−p^i)] by forcing all continuations to succeed and splitting all sharing before level i. Consequently

    η_L ≤ 1 / Σ_(i=1)^L 1/[−ln(1−p^i)].

They also obtained a constructive lower bound. Let m=ceil(ln 4/(−ln p)) and r=p^m≤1/4. After an initial chain of length L mod m, repeat floor(L/m) levels of binary branching where each child is a chain of m paid stages. Survival for i complete branching levels satisfies z₀=1 and z_(i+1)=2r z_i(1−r z_i/2). Since z_i≤(2r)^i the product of correction factors is at least 1−r/(2(1−2r))≥3/4. Total work is at most 2m times the number of leaves. Thus η_L≥3p^L/(8m) and c(p)>0.

## A convergent finite certificate

At depth h compute e, the best exponent per vertex among single paid-root components of size at most N≥h. Multiple components take a weighted average. An exact dynamic program stores minimum failure probabilities F_h(i) for forests of cost ≤i. Use F₀(i)=0 for an already complete state and F_h(i)=1 for i<h. A component of budget j has failure 1−p+pF_(h−1)(j−1). For i≥h minimize that expression times F_h(i−j) over h≤j≤i. Compute e from the component column by comparing powers, avoiding logarithmic decisions.

Set B=N−h+1. Traverse an arbitrary forest in preorder and cut into groups of B successive paid vertices. A group needs at most h−1 ancestors from preceding groups to restore connectivity to ground, precisely a subset of the ancestors of its first vertex. Duplicate those ancestors independently, retaining only paths to terminal leaves assigned to each group. This can only increase the total exponent by subadditivity at each split. Each resulting component has size ≤N and total size rises by at most (h−1) per boundary. Hence

    c(p) ≤ η_h/p^h ≤ (e/p^h)(1+(h−1)/B).

To extend the finite optimizer indefinitely, replicate a best component into a pack of size C in [N,2N). The pack exponent is Ce. At each successive step t≥1 above the packs let d_t=2^floor(log₂(p^(−t/2))) and d₀=1. Combine d_t/d_(t−1) copies of the previous construction under one paid vertex. At extension depth T the work divided by d_T C is at most

    U=1+Σ_(t≥1) 1/(C d_t) ≤ 1 + 2√p/[C(1−√p)].

Input to f at step t is at most d_t p^(t−1) Ce. Since f(x)≥p(1−exp(−x))≥px(1−x/2), the total fractional loss compared with linear propagation is at most Ce/[2√p(1−√p)] by summing the step losses, whenever this is less than one. Thus

    c(p) ≥ (e/p^h) max(0,1−Ce/[2√p(1−√p)]) / U.

Using the explicit upper bound on U weakens the inequality safely. Since e≤p^(h−1)η₁, choosing N of order p^(−h/2) gives the stated error. Costs and probabilities of finitely many trees are continuous in p. These bounds converge uniformly on compact subintervals of (0,1), using the same N of order p_max^(−h/2) and a uniform positive lower bound, so c is continuous.

## Scaling the stages

Put p=exp(−t), A(t)=c(p)/t. For integer b≥1,

    A(bt) ≤ A(t) ≤ exp(bt) A(bt).

Subdivide each paid stage at parameter bt into b serial paid stages at t, preserving survival. Taking limits proves the first bound. In reverse, at depth bL choose a cheapest residue of levels modulo b. Retain levels j,j+b,...,j+(L−1)b with j in 1 through b, dropping the first retained level as well. There are at most total work divided by b paid vertices left. Ignoring the prefix of length j can only increase the exponent and the original exponent is at most p^j times the sum of remaining exponents. Force the final b−j stages to succeed, and replace the retained b-stage connections by independent edges of success p^b. Splitting shared segments for free in this comparison can only increase the exponent. Thus the original exponent per work is ≤p^j η_(L−1)(p^b)/b. Divide by p^(bL)t and pass to the limit.

For fixed T>0, choose integers b so bt→T as t→0. Continuity gives liminf A(t)≥A(T) and limsup A(t)≤exp(T)A(T). The former implies existence of the limit κ equal to the supremum, bounded above by 1/2 by the resistance bound at small t. The latter sandwiches κ to arbitrarily small relative error at a computable finite T. The branching construction supplies the positive lower bound.

For joint limits t→0, Lt→∞ the normalized finite-depth rate is at least A(t). For an upper bound choose b as above, write L=qb+s, 0≤s<b, and ignore the last s levels before the residue argument, retaining q−1 coarse levels. The normalized bound is at most exp(2bt) times the corresponding normalized coarse-depth rate. Here q→∞ and bt→T, so compact-uniform convergence applies. Sending T to zero finishes the proof.

## Evidence

Python 3.13.12, python3.13 -B verify.py and python3.13 -B exact.py. Finite rational DP and rounded exploratory logarithms in the first run. The second uses exact integer comparisons and rational logarithm enclosures from the positive odd series in (1−x)/(1+x), bounding the remainder by the next term times a geometric factor. At p=1/4, h=6, N=100 the selected component has 79 vertices and 0.3934<c(p)<0.4332. At p=1/2, h=10, N=64 it has 61 vertices and 0.1981<c(p)<0.2560. The prefix certificate uses an upper bound for √p at least 1/2 in both cases. Charged 75386+50664 under 180000. Manifest bc0c2640b47e1a56894bc1b382b3a26135055114f885aed950e92eb3e35a65d8. No performance or inference counts. Thread 01a28d3f-a562-7c10-a64b-fa6c984a0347. Owner /Users/tyler/repos/vepo, Slot /Users/tyler/.vepo/slots.noindex/vepo/slot-27, ref vfr-1219-foundations, saved 39a073cc1872d72525d1ff884ec1fb8550fb14a45f20d01e1c38cc6b83381a2a, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP clean 2bb27f6 at launch, observed upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c, PR 73 head 525bb7d41dd6ce97710304d7ec1aea943620d320. Historical controls unchanged. Experiments are in this private program directory.

Is the universal constant strictly below the relaxed resistance upper bound? Can a continuous-stage treatment determine how often an optimal development should fork?

