# Adaptive pooled observations change the cost of learning

Saved a5b72af9cf9de0262daf3da8d8404d04566e2ddc07d6da04543efe14a954b9e6, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence b7674b741d69215aed383fd713b1d70284e405006790092204d07bf52db4e150.

For the named choice in F583, each training observation can now report whether any site in a specified pool of at most b out of m flags. One task per report. At fixed sufficiently small expected regret, minimax expected reports are

    Θ(m(m/b + log m)),    1≤b≤m, m≥2.

Queries may interleave tasks, randomize and stop adaptively. [Tan and Scarlett](https://arxiv.org/pdf/2004.03119) study size-constrained group testing for identifying a defective set. Here training targets a decision across a population. No support bound on the set per task is required. Charges for constructing ORs and fitting the decision remain separate.

## Upper

At fixed tolerance choose a constant L. Partition each task into blocks of ≤b. Test each block and split a positive block by binary search to locate a flag, remove that flag and repeat in the remainder. On detecting the (L+1)st return dense. Cost per task ≤ceil(m/b)+L(1+ceil(log₂ b)). Use O_ε(m) independent tasks and fit F583 with dense tasks charged zero miss. The optimistic population objective lower-bounds the original. Empirical minimization attains small expected regret for it by the same bounded concentration argument. Finally add every omitted site independently with small probability α, charging at most α in expected normalized cost. A dense task misses with probability at most (1−α)^(L+1), uniformly. Thus the original regret adds at most α+5(1−α)^(L+1), arbitrarily small at fixed constants. Every report can be produced by scanning the requested flags. Splitting geometrically through a block costs O(b) incidences per located hit, hence O_ε(m²) total contributing site checks.

## Lower

Simulate each OR with ≤b membership reports and invoke F583 for Ω(m²/b). For the logarithmic term fix the even-m F583 family with δ=1/2. Use neighboring orientations differing on one pair. Each useful report on a task specifies a binary restriction on its single outcome in {empty,1,...,m}. Condition on all learner coins and truncate after a finite number of reports. Every transcript is a rectangle of restrictions on independent tasks. Its log likelihood ratio against a neighbor is the sum over tasks of log ratios of masses of their allowed outcome sets.

Take the expectation of each summand by freezing the other outcomes under the true orientation. The task now induces a binary tree of its own answers, including all revisits, with other decisions deterministic from those answers. Each nonempty leaf has exactly the local restriction set of its transcript. Thus each expected term is ordinary leaf-distribution divergence averaged over those frozen outcomes. A leaf with s site outcomes changes mass by 1/(5m) for at most s neighboring flips, and its comparison probability is ≥s/(10m). Its summed contribution to the chi-square upper bounds is ≤0.4/m, zero for an empty-only leaf.

For L'≥2 nonempty leaves the expected local depth D is ≥1 and ≥L' log₂ L'/(10m), since every leaf has mass ≥1/(10m) and uniform average depth obeys Kraft. If L'<√m then L'/m≤1/√m, otherwise use the second bound. Thus summed neighboring divergence is O(D/log m) in either case. A single leaf contributes none. Sum and average over coins. By binary testing the mean pair error under uniform orientations is at least half of one minus mean neighboring total variation. F583's regret reduction requires pair error bounded strictly below half, so Pinsker and Jensen force Ω(m) summed divergence on average. Therefore Ω(m log m) reports. For finite expected length the truncated controller's fallback probability tends to zero. For odd m use an inert extra site. Sol independently confirmed the rectangle and prefix argument.

Python3.13.12 -B offline.py checks all orientations of a two-task interleaved tree with exact masses and floating KL to 1e−12, plus all sets at m=8 for the capped adaptive splitting algorithm. 1100800 inclusive units. Inference unknown. Next quantify the value of just one extra round.
