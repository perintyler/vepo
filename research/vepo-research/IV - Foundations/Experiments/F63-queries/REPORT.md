# Exact price of turning one discrepancy into an independent observation

An evaluator returns u(x) on any binary length-L word, L≥2, with nonnegative rational outputs. The anchor 0^L has known positive value, and all single changes are known. Interpolate by multiplying their ratios to the anchor. One word and its true differing value are supplied. The task is to certify an invertible two-by-two prefix–suffix table containing the anchor row and column at some cut, thereby increasing a current rank-one table. Allow arbitrary words and even logical inference of the certificate. Count additional evaluations, with at most r≥1 waves of independent simultaneous evaluations. Replies can affect later waves. Exact deterministic worst case.

Set n=L−1. With budget b=ar+v, 0≤v<r, the task is always possible **iff**

    (a+1)^(r−v) (a+2)^v ≥ n.

Even if all true cut ranks are at most two and all outputs positive integers, the same worst case holds. One wave costs L−2. Unlimited feedback costs ceil(log₂(L−1)). This is the same integer product optimization as F42, now arising in the cost of a rank increase. It concerns evaluations of a function, excluding the cost of obtaining the initial discrepancy.

## Upper

Take the changed positions of the supplied word in order, m≥2. Mark the words with the first j changes, j=1…m, according to whether the evaluation differs from the multiplicative prediction. The first mark is zero and last is one. Split the m−1 intervening edges into q+1 nearly equal intervals by evaluating at most q boundaries. Keep any interval whose endpoint marks are zero and one in that order. No monotonicity is needed. After batches of sizes q_i with product of (1+q_i) at least m−1, repeated ceiling division leaves one edge. Equalize allocations for maximum product by exchanging a unit from a larger part to a smaller one whenever they differ by at least two.

Split just before the new changed position. The previous word is the new prefix followed by zeros. The singleton supplies the other column paired with the zero prefix. The cross word is the new word. The previous agreement and new discrepancy imply a nonzero determinant, even if some singleton ratios vanish. This strategy uses evaluated entries only. Sol find_cut independently supplied the mark argument. Compare [ordered search in rounds](https://arxiv.org/pdf/2012.00738) and [learning multiplicity automata](https://languagelog.ldc.upenn.edu/myl/ldc/morph/beimel.pdf).

## An arbitrary-word lower bound

The initial proposed trailing threshold u_j=1+indicator(all bits from j through L are one), 1≤j<L, fails. All cases admit the same last-cut certificate with all-ones prefix and final one against zeros. Sol's single adjacent interaction gives a logarithmic information lower bound and by counting possible observed certificates the full one-wave bound when entries must be read. To permit free logical inference, use all adjacent interactions at once.

Choose weights θ_i summing to one, initially rational. Define

    u(x)=2^(D Σ θ_i x_i x_(i+1)).

All initial data are fixed, including value 2^D at all ones. At any cut i all factors separate into row and column factors except the single crossing edge. Hence rank ≤2, and rank one when θ_i=0. Any successful certificate must identify a nonzero weight. Even grant the learner the exact rational linear form in the exponent before scaling.

This is single element recovery, closely related to [Assadi, Chakrabarty and Khanna](https://arxiv.org/pdf/2007.06098) and [Rossman's affine formulation](https://users.cs.duke.edu/~br148/single-element-recovery.pdf). The particular reduction is through an edge interaction model of cut rank two. Here is a direct integer-round proof.

Maintain N possible rational weight vectors summing individually to one, with disjoint supports and all giving the same earlier replies. Start with n unit vectors. For q new probes form the q-dimensional column of replies for each possibility. By the classical Tverberg theorem there are ceil(N/(q+1)) disjoint groups whose convex hulls share a point, since N≥(q+1)(ceil(N/(q+1))−1)+1. See [Bárány and Soberón](https://arxiv.org/pdf/1612.05630). Repetitions are allowed by a limiting perturbation and compactness. The intersection constraints admit rational convex coefficients by linear feasibility over rational data. Mix the possible vectors within each group with these coefficients. New vectors are nonnegative with disjoint supports, agree on the new replies, and preserve all previous replies.

Only finitely many possible batches and sequences of batches exist under fixed L,r,b. Before giving the initial data fix one such rational reduction at each node of the tree of all batch choices, independent of any algorithm's behavior. Clear all resulting denominators by a single positive D. This makes all u values integers even if later queries depend on D and on the scaled replies. **No small bit-length promise** is made. If the product is below n even on the most balanced allocation, at least two disjoint possibilities survive on this adaptive transcript. No cut works for both. This proves the lower bound.

For a purely elementary alternative allowing positive rational outputs with negative exponents, repeatedly extract an affine basis of the remaining columns. Each extraction removes at most q+1. After ceil(N/(q+1))−1 extractions one column remains, representable by affine coefficients in every extracted set. Use these signed combinations and that remaining singleton. This is the version checked computationally.

## Evidence

Python 3.13.12, deterministic python3.13 -B verify.py and python3.13 -B extra.py. Confirmed the old common certificate, arbitrary mark schedules through L=9, and balanced capacity against a recurrence. Checked two-query batches on all distinct adjacent-edge masks through L=7 and a further query through L=6. All 6035 two-wave single-query schedules at L=6…8 retained disjoint indistinguishable possibilities. These tests verify the signed construction. The nonnegative alternative uses the theorem above. Initial and extra column reservations 33571 and 23112 plus 25000 other checks, within 180000 including unused retry budget. Manifest 26ec69b25732efb06ac6880054eb7b96f0f78ec32216ca55d6a5bbee0b729c63.

No saved source change, timing or model cost estimate. Thread 01a28d3f-a562-7c10-a64b-fa6c984a0347. Owner /Users/tyler/repos/vepo, Slot /Users/tyler/.vepo/slots.noindex/vepo/slot-27, ref vfr-1219-foundations, saved 0237b6694d21a32b1fd5195252ce8ed37a042e402c3f1ef24d8966f6ec0bc3ff, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP clean 2bb27f6 at launch, observed upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c, PR 73 head 525bb7d41dd6ce97710304d7ec1aea943620d320. Historical controls unchanged. Experiments are in this private program directory.

Next separate randomized suggestions from witnessed rank increases, and ask which evidence jointly secures more than one improvement.
