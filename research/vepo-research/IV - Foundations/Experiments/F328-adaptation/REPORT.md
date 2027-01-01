# One adaptive choice changes the required historical record

Saved 6622dba79ada3ea114a638927d28c740fd18ee231bb1d6c858f5db50e1e3a0ad, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 696b9edb1fac50ca7627dd5fa2794cfcb460e30fbdb6e5bf9e238695f6841967.

Consider complete marginal tables on a specified family of historical masks and no assumptions on correlations. The known monotone Boolean rule f has n essential inputs. We measure the exact population probability that inspection leaves the answer ambiguous under unrestricted completions. The gap here concerns exact identification and exact optimization. Perturbations witnessing it can be small.

## Fixed versus contingent actions

For a fixed batch B the indicator equals the multilinear polynomial f with missing bits set to one minus the same polynomial with those bits zero. Expectations are identified iff every nonzero monomial of the difference is contained in some historical mask, allowing the empty term for free. Sufficiency uses moments. Necessity follows by perturbing a full-support distribution by a small signed parity on an uncovered maximal monomial, or a signed direction altering only its moment by triangular inversion.

For all fixed batches the required subsets, closed downward, are precisely all proper subsets of the nonzero monomials of f. Every resulting term comes from a strictly larger monomial. Conversely omitting a single bit i leaves the derivative with coefficient on T equal to that of T∪{i} in f. Thus each inclusion-maximal monomial of f needs all its one-element deletions covered. In particular tables through degree deg(f)−1 are sufficient and necessary in the worst required order.

For n≥2 the ability to evaluate all policies with even one adaptive choice requires every (n−1)-subset to be covered. For each i there is some j such that restricting all other inputs to one assignment a leaves either AND or OR on i,j. Indeed the Boolean derivative in i cannot be constant unless i is irrelevant or the whole function equals i. A change across a j edge gives the required restriction. Inspect the n−2 other inputs. Use two policies differing only on prefix a, where they choose opposite last observations. The difference in ambiguity indicators is the indicator of a times ±(x_i−x_j). Both associated (n−1)-monomials are nonzero. Conversely such tables suffice even for unrestricted policies at budget n−1 by evaluating each path. Sol adapt328 checked both the local face and parity constructions.

## A multiplicative invariant for optimal decisions

Let W(f) be the minimum number of final query nodes at depth n−1 (root depth zero) in a deterministic exact decision tree on n declared bits, no repeated probes. Prune queries after determination. It is equivalently the minimum number of unresolved cylinders after n−1 probes. Uniform ambiguity cost is W(f)/2^(n−1). For disjoint positive-size blocks and monotone rules,

    W(f(g₁,…,g_r)) = W(f) ∏ W(g_i).

For the upper bound substitute optimal inner trees at nodes of an optimal outer tree. Each inner tree has W(g_i) full-length paths of each output, since its last queries split the two outcomes. Any path of full composed length must use every block fully. Counting both output values gives at most twice the claimed quantity in full-length paths and hence the desired bound on final nodes.

For the lower bound use induction on total declared bits from one bit. A constant positive-size inner block gives zero on the right. Otherwise branch on the first queried bit of block i. With two or more bits there, induction on the restrictions gives a lower bound with W(g_i) replaced by the sum of its two restricted counts, at least W(g_i). With one bit the block is identity, so remove it and use the analogous recurrence on f at input i. This includes arbitrary interleaving. Sol product328 confirmed the proof after clarification of depth versus named input. Zero-input blocks are excluded as substituting a fixed constant can collapse the outer function.

## Exact adaptive optimization can require all of that information

Use the [iterated four-input majority function](https://drops.dagstuhl.de/storage/00lipics/lipics-vol040-approx-random2015/LIPIcs.APPROX-RANDOM.2015.915/LIPIcs.APPROX-RANDOM.2015.915.pdf), ties broken by the first input. The literature studies decision trees and subcube partitions. Here the issue is the marginal tables required to choose an optimal adaptive inspection policy.

One gate is threshold three with weights 2,1,1,1. Fixing the heavy bit to zero or one leaves AND or OR on the others, and the degree-four coefficient cancels. All four triples have nonzero coefficients. After any first bit, for either value, any second choice leaves one AND or OR face for one outcome, and a constant or dictator for the other. Thus W=2. Any specified bit can be one of the last two on a live face. The two orders on this face are tied at uniform inputs.

For depth h≥1 the complete tree has n=4^h essential inputs, degree 3^h by disjoint substitution and W=2^((4^h−1)/3). A fixed plan at any budget needs at most (3^h−1)-order tables. In an optimal composed tree one can leave any target bit i in a live last pair on some path. At each gate arrange to query its target child last along a full path. Each previous block can be forced down a full path of the required output because each final node splits both outputs. Once in the last child the outer decision is its output. Repeat to the bottom gate and use its tied last face. Switching the last pair order on just this path gives two uniformly optimal policies with unequal top coefficients on the mask missing i by the earlier calculation.

For each i, perturb the uniform law in opposite directions by a small density multiple of parity on [n]∖{i}. Every other proper marginal remains identical. The minimum adaptive ambiguity is strictly smaller for at least one perturbed law than under uniform, since the two optimal policies have different slopes (choose the sign that decreases a nonzero slope). The two perturbations cannot have a common optimal policy since the sum of their optimum costs is strictly below twice the uniform optimum, using opposite slope extrema. This also excludes randomized common optimizers. Thus every (n−1)-table is needed even for exact optimal adaptive selection if full rows are unavailable.

## Checks

Python3.13 -B offline.py reproduces first.txt. All four-bit monotone predicates for the fixed support and essential-variable face tests, all compositions of three binary monotone gates, and each binary outer gate on two weighted four-bit thresholds checked by exact optimization. Opposite perturbations at one gate gave summed mass numerators 30 and 30 versus 32 at uniform, denominator 128, for every omitted identity. First pass 107781 units, reserve a replay within 1500000. Inference unknown. Next ask which rules require all marginal tables for optimal adaptive verification and what survives approximate objectives.
