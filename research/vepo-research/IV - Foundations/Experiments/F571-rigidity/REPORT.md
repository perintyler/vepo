# Worst-case deadlines determine whether learning helps

Saved e2d7977a77ed11ee43c97a58c8a50834fbd2963cfeedb1abbe1f79fc0f609379, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence d740202669760e9d3e94139ace5a05a5c06e4d0a3aff415ee890a15b4a4e5dba.

Let n=3q−s with s=0,1,2 and q>s. Require arbitrary-input correctness within two batches and n+q singleton reads, the best worst-case price. Given m independent full tapes from an unknown distribution, choose a policy minimizing expected reads on a fresh tape. Compare with the best policy at that same cap. Normalized expected regret divides the excess by n and averages over data and learner randomness.

For s=0 the optimal policy needs no examples. For s=1 or 2 minimax regret is Θ(min(1,sqrt(log n/m))) for sufficiently large q. This is a full-feedback result. It does not assume the deployment transcript reveals the training data. Sol independently obtained the fixed-accuracy lower via a list version of [information-theoretic recovery](https://arxiv.org/pdf/1901.00555). The exact slack and the event-cost reduction below give the rate at all accuracies.

## The surviving openings

Use the F570 necessary and sufficient price. Let p=q−u and t=q−v be the purchased B prefix and A suffix lengths. They cannot overlap. Then u,v are nonnegative and

    u+v + A purchases in prefix + B purchases in suffix ≤ s.

Outside those runs at most v further A and u further B sites can be bought. The best continuation takes exactly pivotal sites. Thus no other decision needs learning. The number of admissible openings is respectively 1, 2q+1, and (2q+2)(2q+1)/2. To see it, set h=q−s+u+v. Each extra A is either among p opposite sites or h−1 middle sites (exclude the adjacent site that extends the suffix). Likewise B among t or h−1. Opposite choices spend the remaining s−u−v. For s=1 both unit deficits give q choices each besides zero deficit. For s=2 total deficit zero gives one, one gives 2(2q−1), two gives twice [1+(q−1)+binom(q−1,2)] plus q². Direct empirical minimization thus gives the upper rate by bounded differences for each mean and a union bound integrated over the tail. For example the normalized loss lies in [0,2], so the probability of regret above z is at most twice the class size times exp(−m z²/8).

## A single useful investigation hidden among many

Use zero-based indices. Mark B0 alone on B. Only A coordinates in I=[q,n−q) can mark, independently fair except for one unknown J of mean 1/2+δ, 0<δ≤1/4. Every legal opening buys B0. It tests a list of at most s coordinates in I. On any hit stop. On a miss every unseen A is pivotal. For opening a,b the expected cost is therefore

    |a|+|b| + (n−|a|) P(miss).

A benchmark buys all q prefix B and q−s suffix A sites plus s sites of I including J. Its expectation is 2q+(n−q)(1−2δ)2^(−s). For q large enough that |I|≥s and n−q≥s·2^s, any policy omitting J costs at least 2q+(n−q)2^(−s). Indeed a full list forces both purchase counts to q, and a shorter list saves at most s first reads while doubling the lower bound on miss probability.

Draw J uniformly. Under the all-fair reference data independent of J, list success is at most s/|I|. The likelihood ratio for m tapes has second moment (1+4δ²)^m, by multiplying independent factors 1±2δ at J. Cauchy-Schwarz bounds actual list success by sqrt((s/|I|)(1+4δ²)^m). Choose δ=min(1/4,sqrt(log(|I|/(4s))/(4m))) for |I|>4s, using 1/4 when m=0. Then success is at most half. The expected normalized gap is at least (1−q/n)δ·2^(−s), proving the lower rate. Correctness must hold off support, even for this hard family.

Python3.13.12 -B offline.py checks small cap-filtered masks, count and list constraints, and larger arithmetic examples. 457282 inclusive units. Inference unknown. Next turn the exact small class into a learner and quantify the difference between full information and censored inspection logs.
