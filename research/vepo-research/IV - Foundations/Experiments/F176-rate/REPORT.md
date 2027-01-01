# The verification rate of a finite software task

Fix a nonempty finite instance set X, a required deterministic result, local deterministic probes of positive integer prices and R batches with free computation and communication between batches. For t independent copies every tuple in X^t is legal. One message chosen by an informed worker lets a deterministic verifier probe across all copies, choosing each batch from all preceding answers. It must output all true results or reject, with at least one accepting message per input and no wrong outputs under any message. The total probe cap is floor(tb), including on invalid advice.

Let S be the finite collection of one-copy strategies without that cap. Output the required result exactly when the transcript forces it among **all** legal instances and reject otherwise. Repeating probes is unnecessary. For each x,s write c(x,s) for the cost on success and infinity on failure. Put

    A_λ(x,s) = 1{success} 2^{−λ c(x,s)}
    v(λ) = max_{mixtures Q on S} min_x Σ_s Q(s) A_λ(x,s)
    ρ(b) = sup_{λ≥0} [ −λ b − log₂ v(λ) ].

Use zero on failures even at λ=0. If b is at least max_x min_s c(x,s) and this quantity is finite, the minimum number M_t of messages satisfies

    t ρ(b) ≤ log₂ M_t ≤ t ρ(b) + O(log(t+1)).

The implicit constant depends on the task and deadline. Below this threshold no complete verifier exists, by repeating a hardest instance. Indeed one can restrict a successful global transcript to any component. Its local replies must force the result and its cost is at least the least successful local cost. The variational expression diverges there as well. The proof does not model a worker's cost of discovering a message.

## Converse with cross-task cooperation

Fix λ. By finite minimax there is a distribution on X under which every one-copy strategy has discounted success at most v(λ). Draw t independent instances from it. Consider any deterministic global strategy for a single message. Condition on its entire transcript after each wave. The consistent set is a Cartesian product of the local consistent sets. Conditional probabilities under the product distribution still factor. A globally conclusive transcript must be conclusive on each of these sets, even for inputs of zero prior probability.

Drop the budget temporarily. With no waves remaining, the indicator that all answers are forced is a product. Induct backwards. A global batch is a tuple of local probe sets. Its discount factors, and the conditional average of the product of continuation values factors because the answers come from independent instances. Maximizing over the sets separates. The resulting optimal discounted probability of simultaneous success is v(λ)^t. This includes decisions based on other components' previous replies.

Restore the cap. An accepting transcript has discount at least 2^{−λtb}, so each message succeeds with probability at most 2^{λtb}v(λ)^t. The messages must cover the whole domain. A union bound and optimization prove the lower bound. This argument need not assume that instances remain independent after a worker chooses the message. It analyzes every fixed message under the original product experiment.

## Exact coverage by separate plans

For an empirical distribution P of a length-t input let J_P(b) minimize I(X;S) over conditional distributions W(s|x) supported on successful strategies with average cost ≤b, using marginal P. This is a finite rate-distortion problem with failed verifications prohibited.

The Lagrange dual for the single cost constraint gives

    J_P(b) = sup_{λ≥0} [ −λ b + min_Q Σ_x P(x)(−log₂ Σ_s Q(s)A_λ(x,s)) ].

Indeed express mutual information as the minimum over Q of the mean relative entropy of W(·|x) from Q. With the cost multiplier fixed, normalize Q(s)A_λ(x,s) to minimize each row. Convex duality gives equality above the minimum feasible cost and continuity from larger budgets gives equality at the endpoint by compactness, allowing an infinite limiting multiplier. Substituting a maximizer of v(λ) yields J_P(b)≤ρ(b) for every P.

Round a minimizing conditional distribution to counts at each x by flooring every count except that of one cheapest successful strategy at x. Allocate it the remainder. Cost cannot increase, so integrality gives the exact floor budget even at the endpoint. The joint law changes by O(1/t) in total variation, and its mutual information changes by at most O(log(t+1)/t) by entropy continuity for fixed finite alphabets.

Draw a strategy vector uniformly from the rounded marginal count class. For a fixed input vector of type P, the probability of obtaining the prescribed joint counts is the product of the row multinomial coefficients divided by the marginal strategy multinomial coefficient. Standard factorial bounds make this probability at least 2^{−tρ(b)}/poly(t+1). Thus 2^{tρ(b)}poly(t+1) independent samples suffice to cover every vector of that type by the union bound. Unite the families for the polynomially many types. Fix one successful family permanently. The message selects one vector of separate strategies run synchronously. Reject before any batch that would exceed the cap. Covered vectors never trigger this check. This proves achievability for every input without a probabilistic failure allowance.

## Checks and implications

For the three-stage binary paths in F174 write z=2^{−λ}. Then v=z³ max(1/2+z/4, (1+z²)/2). Guess a middle address while evaluating the root. A hit needs just three probes total. On a miss either spend one extra and predict a terminal address or spend two extra and cover both. Uniform guesses equalize success across inputs. Under the uniform table law zero or two advance middle probes cannot do better, and terminal probes may be deferred for coverage. Substitution at b=3+β gives the three regions of F174, with the crossover z=1/2 producing its linear segment. The rate theorem needs no special symmetry.

A four-state example asks for the state itself with three unit probes in one wave, returning the corresponding entries of (0,1,2,2), (0,0,1,0), (0,0,0,1). One probe isolates the first pair of states separately or a single remaining state. Two suitably chosen probes identify all four. A hard prior (1/6,1/6,1/3,1/3) gives v=max(z/3,z²), matched by uniform choice of a single probe or the identifying pair. Here ρ(b)=(2−b)log₂3 for 1≤b≤2. A uniform prior would incorrectly predict only one bit at b=1 based on the most favorable single probe.

Run python3.13 -B check.py. Enumerating batch choices through five copies confirmed the nonuniform hard masses and the binary formula at nine rational discounts. Count 117732 structural units. Sol rate_challenge independently obtained the factorization and the type rounding proof including the minimum-cost endpoint. Inference costs unknown.

This is a synthesis of [Ben-David and Blais on discounted query scores](https://cs.uwaterloo.ca/~eblais/assets/pdf/direct_product_theorems.pdf) with [type covering for source coding](https://www.ocf.berkeley.edu/~chechang/docs/isit07a.pdf). The target here is the exact leading exponent for shared proof choices with hard cost, perfect soundness, total coverage and adaptive cross-instance batching. The product-domain assumption excludes promises coupling otherwise separate tasks. The local probe restriction excludes shared cache reads spanning instances.

Saved 0e32fb7627a509676a8ce8e10098e1386f7f6e6e7bf3a248d7229ccb4a145d4a, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. No Slot change. EVIDENCE.sha256 digest 369b8e47738a1c0683528ac9394a6becbec1654ffb3a792d7551d96e7efe4f30.

Next test whether a fixed pool of workers available in each wave can be modeled by separate prices, particularly at a fully saturated capacity boundary.
