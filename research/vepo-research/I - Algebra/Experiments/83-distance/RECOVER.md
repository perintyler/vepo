# Correcting adversarial outputs of independent word edits

A fixed Boolean oracle returns words. It disagrees with a read-once
word plan on at most a fraction δ < 1/8 of the Boolean cube.
`recover_once(names, observe, centers)` recovers an equivalent clean
plan with high probability. Supply independent uniform integer masks
in name order, with multiplicity. Use `sample_bound(k, δ, failure)`
for the number needed, or supply every mask once for deterministic
decoding. Only the centers and their one-bit neighbors are queried.
All queries are nonadaptive. Repeated masks reuse answers.

The guarantee needs a fixed error set and correct read-once promise.
A rejection can raise ValueError. Outside the guarantee or on a
sampling failure the method may return a wrong plan. Sampling is
external. A result is not a certificate about an unrestricted oracle.

## Why this works

Use the free group on the tokens. By cancellation a clean read-once
word is a product of g_i raised to x_i, in some fixed order, times
the baseline word. Here g_i is the singleton output times inverse
baseline. The following decoder also learns such products in any group.

Maintain a selected prefix P in a valid order of this product. For a
remaining name i and center x, let H,L be the high and low outputs on
its incident edge. Vote with

    P(x)⁻¹ H L⁻¹ P(x).

In clean data this is g_i conjugated by the selected remaining
predecessors. If they all commute with g_i, the vote is constant,
and i may move to the front of the remaining order. Otherwise toggle
its last noncommuting predecessor, fixing every other bit. This gives
two distinct results. Every atom then has probability at most 1/2.

At a uniform center, the probability of a bad endpoint is at most 2δ
by summing over the two equal slices. Write ε=1/8−δ. A constant vote
therefore retains its correct value with probability at least 3/4+2ε.
In the other case every atom has probability at most 3/4−2ε. Accept
the first name in fixed priority with a vote strictly above 3/4 and
use that atom as g_i. Repeat on the same centers. After all factors
are learned, use the strict majority of P(x)⁻¹ times the observed
output to recover the baseline. Identity factors may be omitted.

For m independent centers, Hoeffding bounds a missed correct atom by
exp(−8mε²). For false acceptance let t=floor(3m/4)+1. If some atom
qualifies, the first observation equals it with conditional probability
at least t/m by exchangeability. Given the first observation, its
matches among the remaining m−1 are binomial, with mean at most
(m−1)(3/4−2ε). Since t−1 ≥ 3(m−1)/4, the probability of any false
qualification is at most (4/3)exp(−8(m−1)ε²), independent of alphabet
size. Fix the clean priority path before sampling. A union bound over
that path suffices because on success the noisy path coincides with
it step by step. Including the final baseline majority, total failure
probability is at most

    (4/3)(k(k+1)/2 + 1) exp(−8(m−1)ε²).

## Returning ordinary words

Any adjacent commuting swap in a true read-once plan admits a word
realization. For adjacent choices U,V absorb intervening fixed text.
The ratios U₀⁻¹U₁ and V₁V₀⁻¹ commute by cancellation. If nontrivial
they are powers of a common element. A mixed first ratio starts
negative and ends positive, a mixed second starts positive and ends
negative. Powers of a cyclically reduced word preserve the endpoint
signs up to inverted reversal, while a nontrivial conjugating prefix
fixes them for all nonzero powers. Hence the ratios must both be pure.
Remove the common shorter U prefix and V suffix, exchange the remaining
commuting optional powers and retain the common text. An inert bit can
simply be erased. Thus the recovered order is feasible. Evaluate the
product at a shortest baseline and its singleton flips, then use the
greedy schedule of BASIS.md.

The radius is sharp. Two opposite orders of optional a and b differ
on exactly one quarter of the cube. Using a third inert bit to choose
the order on that quarter gives an oracle at distance exactly one
eighth from each. No decoder can always distinguish the intended one.
