# Independent agents can nearly halve the history budget by using common names

Take m labeled free actions and at least two ordered checkpoints in the F251 positive certificate problem. Each of r agents independently chooses a binary row, putting its ones before all checkpoints and zeros after all. Within each side use any order. Success is exactly that all m columns are distinct up to complement. Equality at an untouched internal gap allows a lock there, while opposite columns permit a checkpoint-between lock. These results price complete passing histories under a shared model. The agents need no messages once they have the same action identifiers and sampling policy.

## Exchangeable actions

Suppose each row law is invariant under all permutations of actions. Row laws can differ, and each can be a mixture of arbitrary sizes. A success probability bounded away from zero requires r≥2 log₂ m−O(1). At m(m−1)2^(−r)→λ∈(0,∞), the greatest possible success probability tends to exp(−λ).

Condition on all row weights. Set q_i to the fraction of ones in row i, a_i=q_i²+(1−q_i)² and A=∏a_i. For at most k coordinates, coupling draws from that row with and without replacement gives total variation O_k(1/m). Pair equality therefore has probability (1+O(r/m))A and disjoint pair equalities have joint probability (1+O(r/m))A², since the per-row comparison probabilities are bounded below by 1/4. Two overlapping equalities have probability at most (1+O(r/m))A^(3/2) by q³+(1−q)³≤(q²+(1−q)²)^(3/2). Sol independent254 supplied this uniform second moment argument. Relative variance for the count of equal pairs is

    O(1/(m² A) + 1/(m sqrt(A)) + r/m).

Thus success tends to zero if r=O(log m) and m²A grows unboundedly, including when 2 log₂ m−r grows unboundedly since A≥2^(−r).

For the window take a sequence of deterministic weights maximizing success (conditioning upper bounds any mixture), and a subsequence with m²A bounded, since otherwise the preceding case applies along a further subsequence. Write b_i=(2q_i−1)². Then ∑b_i=O(1) by boundedness of ∏(1+b_i). Count equal or complementary pairs. Its Poisson parameter to vanishing additive error is

    binom(m,2) (A + ∏(1−a_i)) ≥ m(m−1)2^(−r).

Expand ∏(1+b_i)+∏(1−b_i) to see the inequality. To check Poisson convergence along any subsequence where the parameter converges, take fixed factorial moments. On k disjoint pairs, for prescribed equality or opposition on each, the with-replacement row probability is a product of k factors a_i or 1−a_i. It is bounded by a_i^k. The additive row coupling error O_k(1/m) accumulates to O_k(r/m) A^k by telescoping against this upper bound. Summing over signs and disjoint labels gives the appropriate power of the mean.

For overlap patterns on v vertices in l connected components, prescribed signs permit at most two assignments per connected component. If consistent, a component of size s with one realizing pattern of weight j has with-replacement probability q^j(1−q)^(s−j)+q^(s−j)(1−q)^j. This symmetric polynomial equals 2^(1−s)+O_s(b_i). After coupling and multiplying over rows, the total per labeled pattern is O_v(2^(−r(v−l))). At least one component has size ≥3 so multiplying by O_v(m^v) gives o(1). Hence the maximum is asymptotically at most exp(−λ), attained by independent fair choices via the birthday product.

## Which dependence matters?

Even outside exchangeability, if every four coordinates within each row are independent fair bits, equal-or-opposite pair indicators are pairwise independent, including pairs sharing an action (condition on its column). Their sum has mean μ=m(m−1)2^(−r) and variance ≤μ. Success probability ≤1/μ when μ>0, so the same leading budget is necessary.

Three-wise independence gives a different answer. At m=2^d assign distinct d-bit names to actions. Each agent draws d fair bits selecting a subset of name coordinates and an independent fair bit. It takes the parity of the selected name coordinates plus the extra bit modulo two. This uses the elementary [limited-independence construction](https://sites.cs.ucsb.edu/~vigoda/6550/Notes/Lec5.pdf). Any three distinct names augmented by a one are linearly independent over the binary field, so every three choices are independent fair bits. Four names forming a rectangle can have fixed joint parity.

Normalize each column by its first bit, complementing if necessary. On the remaining r−1 rows the selected masks differ from the first mask by independent uniform masks, conditional on that first mask. The constant bits have no effect on distinguishing names. Success occurs exactly at full column rank, with probability

    ∏_{i=0}^{d−1} (1−2^(i−r+1))     for r≥d+1.

This follows by exposing the d columns of the random (r−1) by d matrix. Below d+1 the column space is too small. At d+1 the product tends to a positive constant (about 0.289). At d+1+s failure is less than 2^(−s) by the union bound. For arbitrary m take a subset of the next power of two. Thus the information bound is attainable to an additive constant for any prescribed constant reliability.

A success panel and a failure panel can have the same cut sizes. In fact independently permuting actions in each row preserves each row weight, and preserves all three-coordinate marginals. It makes the law exchangeable and removes the gain. Even the expected number of bad pairs is identical among the three sampling policies. The parity policy concentrates many collisions in the same failures, permitting more panels without any.

## Evidence

Python 3.13 -B labels.py, seed 254. Exact triple marginals through 32 actions, exact panel probabilities on 4 and 8 actions for two budgets, total 54764 cases including 12000 sampled panel triples. At m=128,r=10 there were 1548 successes in 2000 labeled panels, zero in their independently shuffled versions, and zero for iid fair controls. Mean bad-pair counts 15.296,15.875,15.857 compare to theoretical 15.875 for all three. At r=14 the respective successes were 1976,758,747. Inference unknown. Saved 4504f4f78106c2d1a4d98053e04aa7df3c3ca12eabd6b8de003028637c97d77c, base d6036f206787580a4b0f6d8548b43e1579589ecf unchanged. EVIDENCE.sha256 digest f9359e70810f4e29e0886404c489b8c14fb73aba352ef5167afb35b1992b616c.

Next find the greatest possible success probability at the minimum number of histories under a common iid row law. Independent agents with distinct preassigned roles can trivially place the required binary digits, so role symmetry is essential here.

