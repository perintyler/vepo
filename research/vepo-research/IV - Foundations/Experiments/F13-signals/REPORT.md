# When an observation repays a lost investigation

An organization can launch h investigations blind. An early diagnostic uses h−m of those slots, leaving m≥1. For each world w with positive prior π_w, let f_w be a normalized nonnegative monotone submodular utility on recruited sets. The diagnostic has a known finite channel P(z|w) and does not change the world. Let I and B be optimal expected informed and blind utilities with B>0. We compute the exact supremum I/B over admissible objectives and candidate sets at a fixed channel. It can be 1 even for a visibly informative observation.

A relevant instance is the expected weighted rank from F12 after world-specific outputs become available for testing. The theorem does not assume investigator independence. It requires diminishing returns within each world and an exogenous diagnostic. It does not apply automatically to changing source availability, interaction defects, free-form collaboration or the fixed-wave scheduling counterexample.

## Exact channel coefficient

Let c(T)=max_w P(T|w) for each nonempty label set T. Let k be an allocation of ≤h positions across labels with integer 0≤k_z≤m. Write H(k,T)=1−∏_{z in T}(1−k_z/m). Then the sharp factor is the value of

    maximize   sum_T d_T c(T)
    subject to sum_T d_T H(k,T) ≤ 1 for every k
               d_T ≥ 0.

In the dual, minimize total nonnegative mass on allocations subject to hitting every T with mass at least c(T). A unit-mass solution certifies that no diagnostic policy can improve on blind recruitment. Only maximal allocations need be checked by monotonicity.

**Upper bound.** Let X_z be the optimal informed recommendation for outcome z, padded with dummies to size m. For each w decompose the vector π_w f_w(X_z)/B over labels into positive multiples of nested level-set indicators. Sum these coefficients over w for each T to form d_T. The objective dominates I/B.

For any k the blind chooser may take independent uniform k_z-subsets of X_z and union them. Conditional on all other groups, the expected marginal gain from one such subset is at least k_z/m of the whole group's marginal. Indeed, the expected gains along a uniform permutation decrease by submodularity, even if other groups overlap it. Replace that subset with a whole group independently included with probability k_z/m. This cannot increase the expected utility. Repeat for every label. The replacement is only an analysis device and its size can exceed h. Its union earns at least the maximum utility among included groups. Each level T is hit with probability H(k,T). Since the original blind strategy was feasible this gives the constraints.

**Converse.** Give each z its own group of m investigators. Assign each T to one maximizing world w. In that world add a reward of d_T/π_w times the probability of hitting at least one independently uniform designated position in each active group's collection of positions, meaning success if any one of the |T| designated positions is recruited. This is an average of monotone coverage functions. Every blind allocation earns exactly the corresponding constraint value in expectation. Recruiting the whole group z on observation z attains the objective. The upper bound forces equality for an optimum. Equivalently, hidden refinements of worlds with duplicate channel rows can realize individual rank-one availability events. This argument does not require arbitrary utilities to be possible in a specific repository.

## What a single information number predicts

Put L=sum_z max_w P(z|w), the exponential of [Issa, Wagner and Kamath's maximal leakage, Theorem 1](https://arxiv.org/pdf/1807.07878). The channel is a prediction instrument here. We compare two different recruitment budgets.

For additive nonnegative rewards the exact fixed-channel factor is max(1,mL/h). For each item bound its selection probability by the maximum over worlds. These bounds are at most one each and sum to ≤mL by counting the m choices per signal. The weighted sum with unconditional item values is at most the stated multiple of the top h total. For mL>h give each signal m private items with value 1/π_w only at a maximizing world. Blind earns h, informed earns at least mL. A single universally useful item attains parity otherwise.

For submodular rewards and only L given, write h=qm+r with 0≤r<m. The sharp supremum is

    1 / [1 − (1−1/L)^q (1−r/(mL))].

Blindly draw q independent recommendations with label probabilities max_w P(z|w)/L, then draw another and uniformly retain r of its m members. Conditional on current selection S and world w, the expected marginal of a full draw is at least (I_w−f_w(S))/L, by monotonicity and domination of the true row divided by L. Here I_w is the conditional informed payoff. The partial draw retains at least r/m of that guarantee. Iterate and average.

For sharpness take m categories each containing n candidates. A uniform random category and uniform d-subset of indices form the world. Only those d candidates in that category help, with unit reward for hitting at least one. Signal one uniformly random member index of the subset, concealing the category. Then L=n/d. One candidate of that index in each category always succeeds. A blind strategy choosing b indices in the active category hits with probability 1−binom(n−b,d)/binom(n,d). Diminishing increments imply balancing across categories, giving q or q+1 choices per category. Let n grow at fixed d/n to obtain the formula. To hit any real L>1 exactly, let n/d approach from above and replace the signal by a common symbol with probability (n/d−L)/(n/d−1), tending to zero. L=1 is immediate.

For deterministic channels with D nonempty labels the factor is max(1,mD/h) even for submodular utility. The union of all recommendations has size at most mD. Take all of it or a uniform h-subset. The additive example attains the upper bound. Noisy labels can yield a strictly greater factor at the same L.

## Discriminator and Vepo transfer

Use six uniform worlds and four labels. One signal reveals a balanced partition bit plus a fair coin. Another gives a random endpoint of a hidden edge of the complete graph on four vertices. Both have two bits of output entropy, one bit of mutual information and L=2. At m=1, h=2 the first has exact factor one, since one optimal recommendation per side can be covered blindly. The second has exact factor 6/5. A uniform random blind pair meets any edge with probability 5/6. Scaling that distribution by 6/5 also covers every singleton's required 1/2 and every larger set's required probability one. The endpoint task attains this ratio. Thus even these three information summaries together do not settle whether a diagnostic can repay one lost hire. This objective differs from [learning selected variables by information gain](https://www.graphics.stanford.edu/courses/cs321-07-fall/Private/Readings/guestrin-uai2005.pdf) and [adaptive stochastic submodular maximization](https://arxiv.org/abs/0908.2788). No general novelty claim.

For F10's seven six-path matched adaptive cases the first native probe always tests mask 7. The full path mask gives four labels. Its OR projection gives two. At these budgets the fixed-channel factors are 2 and 1. A hypothetical equal-prior follow-up where each world has a different single useful task realizes 4/7 versus 2/7, blind 2/7. This is a calculation on recorded labels. No actual agent payoff or diagnostic latency is measured. The Director's shared-object loss is an additional reason to check whether the labels survive operationally.

## Checks

Fresh Sol derived the L-only factor independently, provided the rank-one category example and checked the fixed-channel proof including overlap. Exact rational primal and dual checks passed on 335 small channel/budget cases, seven strictly above the additive ceiling. Independent enumeration of realized actions on six edge-channel variants attained the LP values. Native syntax, scoped configured formatting and eleven Python tests passed. No Rust tests selected. The dense LP is exponential in label count. Costs of inference unknown.

Python 3.13.12, pinned clean CLI and MCP 2bb27f6, Git d6036f206787580a4b0f6d8548b43e1579589ecf. Saved 571b7d6aab0a3bad03e07e499dff21ce89892274d2b7bf45ee3acb2361016537 from 34c76b7a173b0f44ad4174253f1e0982dd184fd508d20fb987f51208d9a9aaf3. Sources under research/foundations. From Experiments/F13-signals verify manifest 7f271a52fc3031e9e7259290824f2b70dc7cc2dee2b53948be934f8325d8e4bd. Replay also reads F10-native/final.log with SHA-256 2894ee27ac3e95dd335f5fde0292b80a7e06577b00fecf7e19a4d95139aa8643. Use pipe failure propagation.

    shasum -a 256 -c EVIDENCE.sha256
    python3.13 -B test_signals.py -v
    python3.13 -B replay.py | diff - results.txt

Next question. Can the channel be learned cheaply enough to use this criterion before the cost of gathering evidence exceeds the possible gain?
