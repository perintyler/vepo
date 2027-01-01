# The number of early investigations worth buying

Saved c6aaea289e6b30ca1661fea50c8fcfc3d2c4580fcab516c9ac12c6b3615c7bfb, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence ac219f24b628a0f8124ed411299fbdd443490f67e06251ddfa905cbfb9c42429.

Give m separate eight-position chains one shared decision. Block reuse on a conflict in any chain. Demand arbitrary-bit correctness in two batches within 11m reads. Give each chain only B0 marked on B and only A4 capable of marking on A, independently with probability U conditional on a common random environment U. The distribution prices decisions but never licenses skipping correctness checks. This differs from independent tests in [stochastic Boolean function evaluation](https://arxiv.org/pdf/2208.03810). The hard deadline creates a mandatory baseline, and a single observed conflict can terminate the entire second batch.

## Exact optimum

For each opening the global worst price is the sum of local worst prices. Take a noncertifying first reply attaining each local maximum. Each admits a safe completion, so every local pivot remains pivotal globally with the others completed safely. Such maxima exist by F570. Thus all chains must attain their own minimax 11. All seven legal openings buy B0 and at most three A sites. The first batch costs ≥5 per chain and ≥6 on the k chains inspecting A4. If none of those k hits, every unread A is pivotal because of B0. This costs ≥5m more with probability t_k=E[(1−U)^k], t_0=1. Both lower bounds are attained together by F573 openings (208,7) on k chains and (224,3) elsewhere. Therefore optimum is

    5m + min_{k=0..m} [ k + 5m t_k ].

Buy the next early investigation when 5m E[U(1−U)^k]>1. Marginal gain decreases. Counts k concern one discretionary early probe per selected chain, not the number of running agents. Here randomization cannot improve a known-prior optimum.

## Pairwise agreement, three different growth laws

Take the uniform distribution on [0,1], the two-point law with masses 3/4 at 1/3 and 1/4 at 1, or masses 1/4 at 0 and 3/4 at 2/3. All have first moment 1/2 and second 1/3. Every one- and two-chain observation therefore has the same law. Yet for k≥1 the miss terms are 1/(k+1), (3/4)(2/3)^k, and 1/4+(3/4)(1/3)^k. The optimum surplus over 5m grows as 2√(5m)+O(1), Θ(log m), and 5m/4+Θ(log m), respectively. Every single-chain optimizer buys the early probe. Copying it to all m chains spends a linear avoidable amount in each model.

## Checks

Python3.13.12 -B -P offline.py with saved research/foundations on PYTHONPATH verifies F573 dispatch, every opening portfolio and support tape through four chains and exact rational optimization to m=1000 at selected sizes. At 1000 the minimum k values are 70,18,8 in this order. Sol initially overcounted dominated B probes, then verified the reduction on clarification. 924604 inclusive units. Inference unknown. Next find the observation order required for small regret across all hidden environments.
