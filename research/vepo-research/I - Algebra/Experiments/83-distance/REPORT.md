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

## Context and cost

Compare [Blum, Luby and Rubinfeld on self-correction](https://www.sciencedirect.com/science/article/pii/002200009390044W) and [local decoding for homomorphisms](https://cs.uwaterloo.ca/~elena-g/papers/journal-group.pdf#page=1). Here the ordered optional group product need not define a homomorphism. We recover an entire program including an equivalent order, at any fixed positive margin below half of 82's minimum relative distance, with O(k log((k+1)/failure)/ε²) nonadaptive word observations for k positive. The source may be adversarial on a fixed set of inputs, with no stochastic token model. The algorithm is polynomial for explicit returned words. Internally a center can participate in O(k²) group votes. Actual word and integer costs matter, as do the transferred bytes. Sol noise independently confirmed the argument and supplied the exchangeability proof avoiding a union over possible outputs. This is a recovery guarantee, not a general test of read-once realizability.

## Replay

Guarded op 3231 from e74331b402ce668c771f4ffbe2a466c4c251ad121889aa640234fc39bb7f7b43 to c52637bfaea15cd479809dbada6dba222fe6846e7243dc508b1a50672d6f1861. Clean CLI MCP 2bb27f6, explicit sync, audited 170 retained paths and three additions in bytes and modes plus MCP digests of additions. Scoped vepo check ran formatting only with lockfile advisory. Direct tests passed 110. Same saved and provider PYTHONPATH as 82. python3.13 -B -P on oracle.py and panel.py matched both saved outputs.

* Full-cube oracle.py exercised all four-letter binary sequences of optional symbols with all single-location alien corruptions and 800 random plans through six names with the largest allowed integer error count. All 1,056 cases exactly recovered over all 19,716 assignments with 1,652 damaged replies. Seed 830.
* A harder fixed attack gives the rival order on a subset of the two-name disagreement quarter with six extra inert bits. In 100 trials each with 16/256 contamination, m=64 had 96 successes, four rejections. Both 256 and 1,024 centers gave 100 successes. Conservative .01 bound at this noise uses 274 centers. At 31/256 and only 1,024 centers, 23 successes, 66 rejections and **11 incorrect answers**. These undersampled trials have no effective recovery guarantee. Exhausting the 256 settings would be cheaper and exact here. At the 32/256 midpoint, 17 successes, 66 rejections and 17 wrong in that sample size. Neither target can be preferred from the data alone.
* Git d6036f206787580a4b0f6d8548b43e1579589ecf. Same 71 independent proposal lists and shuffled name order as 82. Provider 1,591 blobs, 48,886,358 bytes, same 1,999,775 candidate bytes and 399,992 cells. If at least four names exist, replace the word whenever the first four numbered bits are all set by a single alien token. Twelve eligible cases. Use all centers when cheaper, otherwise sample_bound at δ=1/16 and failure .01 per case, seeds 831 plus case index. Four sampled cases. All 71 verified exactly by linked comparison covering 4,588,932 assignments. 1,652 centers, 20,782 distinct calls, 1,278 damaged replies, 117,128,830 returned bytes versus 1,183,472 for clean discovery. Deliberately damaged output oracle, no corruption of Git or Vepo. Byte counts are simulated interface volume. No deployment inference.
* Vepo checkpoint 238 MCP and 9,462 CLI commands. Next reduce output transfer and guard against wrong recovery with a separate decision procedure accepting only a read-once candidate and equality observations.

Evidence manifest SHA-256 8060c90e74199eab6d8376c97595dacc185afd4da3d21f8169cc79ff9345e0ee.
