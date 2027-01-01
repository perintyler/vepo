# Learning to use a hidden dependence

Keep the F217 complete-pair model with N ordinary providers, one independent backup and k≥11 purchases per campaign. Unknown H is one of M=binom(N,k) ordinary k-sets. Independent campaigns draw delivery signs with probability relative to uniform

    1 + ρ product of X_i for i in H,     0<ρ≤1/2.

The location persists, the signs do not. Assume ρ is known. Let S count successes in k−1 fair trials and let g(s)=U(s+1)−U(s) for F217's complete-pair gross utility. Let G=ρ E[g(S)]/4 be the clairvoyant gain per campaign over independent delivery. For any fixed positive fraction less than one and sufficiently large M, the following are minimax orders.

* To earn that fraction of G on a fresh campaign takes Θ(M/ρ²) previous campaigns with feedback and Θ(M log M/ρ²) with calibration policies fixed before the first campaign.
* Over T campaigns the least worst-case cumulative expected regret in units of G is Θ(min(T,M/ρ²)).

The first statement concerns expected deployment gain. It does not require the learner to output H. The second permits learning during deployment. No computational efficiency in the number of providers is implicit. M can itself be enormous.

## Exact statistical reduction

Conditional on the past, this campaign's first k−1 observations are independent fair signs. Even for an adaptive policy, before the last observation the set of k queried providers is known. If it equals H, the product of the k observed signs has mean ρ, otherwise zero. This follows by marginalizing any unused coordinate of the product. Given the first signs and the final product one recovers the last observation. Thus the entire transcript can be simulated from independent randomization and a single chosen Bernoulli arm observation, with a dummy fair draw allowed. Conversely query any prescribed set for a direct sample. The statistical experiments agree for identification. Action-dependent utility needs additional accounting.

For a fixed policy π let L_H be its expected gain divided by G. On a prefix with s successes and product z=±1, the extra conditional reward is ρ z g(s)/2 if the final purchase completes H and zero otherwise. Total weight g on positive and negative parities agrees by the polynomial cancellation in F217. Hence −1≤L_H≤1, the positive parts sum to at most one and the negative parts have total magnitude at most one. The clairvoyant policy buys k−1 members of H, completes H only at positive parity and otherwise uses the backup. Its normalized gain is one, and zero under any other marked group.

One can therefore convert any deployment policy to a randomized guess of H with probability of correctness at least L_H under H, by assigning the positive parts as probabilities and distributing leftover mass arbitrarily. Conversely a guess yields its probability of correctness as normalized gain. This proves equivalence at the level of optimal deployment, allowing arbitrary computation.

## Lower bounds

Let P_0 be the independent calibration law and P_H an alternative. By the chain rule the divergence D(P_0 || P_H) is the expected number of campaigns inspecting precisely H under P_0 times −log(1−ρ²)/2. Summing over H yields at most tρ² after t campaigns. By Pinsker and averaging, even optimal guessing has average success at most 1/M+sqrt(tρ²/(2M)). This also bounds expected normalized gain averaged over H. Apply it before each campaign up to a small constant times M/ρ² to obtain the cumulative lower bound, using nonnegative expected regret thereafter. Sol harvest independently obtained the deployment lower bound.

For fixed calibration policies the expected number of inspections of H is identical under the two laws because each selected k-set depends only on fresh fair prefixes and preselected randomization. This time average the forward divergences D(P_H || P_0). The single-sample divergence is at most ρ² by the log inequality. Uniform-prior mutual information is therefore at most tρ²/M by comparison with the common reference law. By Fano, constant success needs order log M information. Equal repetitions of all M sets and selecting the greatest empirical product mean attains the bound by a bounded-sample tail estimate and union bound.

## A controller with bounded loss

Cycle through candidates, using the chosen candidate's clairvoyant policy on every visit. Keep going with that candidate until its score crosses a rejection threshold. On positive prefix parity, observe the final product Z and add Z−ρ/2 to its score. Otherwise use the backup and leave the score unchanged. Start each visit at zero. Move on when the score is at most −1/ρ. Only half of campaigns contribute samples. Conditional on contributing, the signs have the stated arm law because the final conditional product mean is independent of the prefix.

On an incorrect candidate the score has drift −ρ/2 per sample. Stop at the crossing or a finite cutoff. The stopped score is bounded below by −1/ρ−1−ρ/2, so the expected sample count is at most 4/ρ² by the stopped drift identity and monotone convergence. The expected campaign count is at most 8/ρ². On the correct candidate the exponential of minus ρ times the score is a nonnegative supermartingale by the bounded-increment moment inequality. The probability of ever crossing is at most exp(−1). Thus there are at most 1/(1−exp(−1)) expected passes before staying forever at the correct candidate. A correct visit incurs zero expected regret per active campaign, even if it is eventually abandoned. Incorrect visits cost one unit per campaign. This proves the cumulative upper bound. To get a deployment policy after a fixed calibration horizon, choose uniformly among the earlier candidate policies. Its expected shortfall is at most the cumulative bound divided by the horizon.

The identification and finite-loss phenomena are related to [best-arm exploration](https://www.jmlr.org/papers/v5/mannor04b.html) and [bounded regret with known gaps](https://proceedings.mlr.press/v30/Bubeck13.html). The contribution here is the exact reduction and simultaneous gain while learning under this restricted delivery model.

## Checks

Run Python 3.13 -B kernel.py. Enumerate delivery worlds at N=13,k=11 under five policies including adaptive choices and backup, and verify product likelihoods and gains against direct weighted sums at ρ=1/2. Run stop.py for exact integer probability propagation through 4/ρ² samples with ρ=1/d for d=2 through 8. These truncated checks are separate from the infinite-horizon proof. 168960+70506 guarded worlds, prefixes or score states. Inference unknown.

Saved 19f0090be5daaf58b917eb91697d2c9c783e87e356389758a47f6d293295d869, base d6036f206787580a4b0f6d8548b43e1579589ecf unchanged. EVIDENCE.sha256 digest 08b685cd27a2d05976a296fe6057f4852480764f88612a858d71b45a16ade4a5.

Next ask how the learning cost changes if one calibration campaign can observe more providers than a deployment campaign. Can overlapping observations identify many possible interactions in parallel?
