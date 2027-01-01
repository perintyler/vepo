# How much information is lost by choosing every investigation in advance?

A finite state has a known distribution. Each available job deterministically reports one bit of that state. There is no limit on planning or menu size beyond finiteness. Let A be the largest Shannon entropy of a transcript under an adaptive policy of worst-case depth k, and B the largest joint entropy of at most k tests chosen before seeing any answers. Actions of a deterministic policy are reconstructible from past replies. Private randomness with information measured conditional on the coins cannot improve either optimum. All logarithms here are base two.

**Theorem.** Write L=log k and D=log L. As k grows,

    sup over instances with B>0 of A/B = k / (D + log D + O(1)).

In particular a balanced ordered search is not extremal. This is a worst-prior family. The construction needs many distinct test functions, but only a single binary counter with a known zero reference and no missing measurements. Both the entropy and the query cap matter. The result is not a runtime prediction.

## Construction

A context is a uniform string of d=ceil(log(LD)) bits. Independently, its exit is uniform among m=floor(k/D) choices. There are b=k−d−m independent fair payload bits. Provide the context bits, an indicator for each context-exit pair, and each payload bit gated to zero except at one named pair. Adaptive search reads context, tries at most m exit tests and reads the b enabled bits. Thus A≥d+log m+b. Every job outside the context identifiers has positive probability at most 1/(2^d m). Subadditivity gives

    B ≤ d + k h₂(1/(2^d m)) = D + log D + O(1),

where h₂ is binary entropy. Hence kB/A≤D+log D+O(1). In contrast k fixed thresholds on a uniform ordered universe of size 2^k can expose about log(k+1) bits while binary search exposes k. The rare intermediate exits change the order.

## What can be extracted from a decision tree?

Fix an adaptive tree. A node reached with probability p and minority child probability q (both unconditional) contributes w=p h₂(q/p) to the entropy of the leaf. Let W be the sum of the k largest contributions, padding with zeros. Then W≤B. Indeed let Y be the output vector of the tests at those nodes, deduplicated. Expand I(Y;leaf) by the chain rule along the adaptive path. At a selected node Y determines the answer, so its weighted contribution is w. Other terms are nonnegative. This uses no assumption about off-path responses.

Let t be the kth largest weight. If t=0 then W equals the leaf entropy. Otherwise

    W = k t + Σ_nodes (w−t)_+.

We bound the full tree entropy by charging each node's excess once and using a potential for small contributions.

## The upper bound including the second term

Set α=D+log D−10, β=α/k, s=α L/(64kt), η=α L/(64√k), and C=(1+β)/(1−η). Work at sufficiently large k. At mass p with h steps remaining assign potential

    Φ(p,h) = p g(βh,sp),      g(x,r)=log(1+2^x/max(1,r)).

If sp≤1 the entire remaining weighted entropy times β is at most pβh≤Φ. Stop there. At the root Φ(1,k)≤2^α/(s ln 2)=kt D/(16α ln 2)≤kt, using natural logarithm in that derivative constant.

At an expanded node write r=sp>1, x=β(h−1), a=2^x. Dropping the time coordinate before splitting releases

    T = p[g(x+β,r)−g(x,r)] ≥ β min(r,a)/(2s).

This follows from the derivative a/(r+a). Denote by G the gain after splitting mass at that fixed x, namely the sum of child potentials minus p g(x,r). For a child of mass u>0 the per-unit gain is at most log(p/u) and at most log r, since g increases at rate at most one as log r decreases and clips at one. It is also at most log(1+a). Thus G≤w. Zero-weight terms are omitted. We show

    G + βw ≤ T + C(w−t)_+.

1. If q≤4t/L the majority contribution to G is at most q log e. The minority contributes at most q min(log r,log(1+a)). Together these are at most 4q min(r,a), since min(r,a)≥1. Hence G≤16(t/L)min(r,a). But T≥32(t/L)min(r,a), enough also for βt. Charge the remaining part of βw to excess.
2. If q>4t/L and sq≤1/√k, the minority contributes at most q log r instead of its entropy share q log(p/q). Thus w−G≥q log(1/(sq))≥q L/2>2t. This gives the inequality since β≤1.
3. Otherwise q>1/(s√k)=t/η. Here w≥q, so w−t≥(1−η)w. The inequality follows from G≤w.

Telescoping from the root and using the stopped-subtree bound gives βA≤CW. Since α(C−1)=o(1), this gives kB/A≥D+log D−O(1), including arbitrarily small positive B. This last uniformity is why the potential is scaled by t.

## Checks and comparison

Sol skew_entropy independently found the rare-exit mechanism and a matching order bound via a probability cutoff, improving on the initial k/log k prediction. Sol potential_audit checked the second-term argument, suggested stronger slack for large q and questioned a possible one-bit loss in clipping. The exact identity g(x,1)−g(x,r)=log((1+a)r/(r+a))≤log r resolves it. The argument here keeps the small factor C.

[Yang, Dang and Fischer](https://eecs.wsu.edu/~zdang/papers/entropygain.pdf) analyze information-optimal black-box test selection on a specified tree. [Golovin and Krause](https://arxiv.org/pdf/1003.3967) develop adaptive submodularity. Ordinary joint entropy is submodular, but observing a rare event can increase the usefulness of the next job on that history. We compare optimally chosen fixed and adaptive test lists over arbitrary finite binary menus and priors. No claim of absolute novelty.

Python 3.13.12, seed 81, python3.13 -B verify.py. Tested 19440 normalized local inequalities including all cases and near-boundary samples, 60 finite trees with arbitrary off-path completions, and analytic construction scales L=16 through 512. Numerical checks use floating point and illustrate the proof. The displayed large k examples evaluate formulas only. Charged 24486 structural units under 120000 plus unused 60000 reserve. Manifest ed83156e4c1004f767f0bca2d13f807ec6704768db0e6d1143c2bcf61954bdfa. No timing, source change or inference estimate. Thread 01a28d3f-a562-7c10-a64b-fa6c984a0347. Owner /Users/tyler/repos/vepo, Slot /Users/tyler/.vepo/slots.noindex/vepo/slot-27, ref vfr-1219-foundations, saved 7e0f059064c524195011f10cbef00cbbd1d5a4321231bc38daf29e06caeee52a, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP clean 2bb27f6 at launch, observed upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c, PR 73 head 525bb7d41dd6ce97710304d7ec1aea943620d320. Historical controls unchanged. Experiments are in this private program directory.

How many of these gains survive if feedback is restricted to two or a fixed number of waves?
