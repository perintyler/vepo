# The joint reliability dual with asymmetric diagnostics and shared resources

Saved 7ecf843dc7e93673e915b732af7d8a3d3eaaa37cf0035a47b61cc422f90faa20, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence c794d26394c7732ddc97a283729f53d50a5b7562448c4d15515ce7599b5ebf0f. For finitely many regimes let P_i be positive diagnostic laws on a common finite alphabet. In regime i, conditional execution reliability has rate I_i(x_i), continuous convex nondecreasing on [0,1]. Shares x are nonnegative, with sum ≤1 within each resource group e of a covering hypergraph. A single group recovers F381. Assume the type reduction applies, so the exponent of interest is

    E = min_q max_x min_i [α D(q||P_i) + I_i(x_i)].

**Theorem.** For each nonempty S contained in some group, let Δ_S be its probability simplex. Then E is the minimum over such S of

    max_(λ in Δ_S) [−α log Σ_z Π_(i in S) P_i(z)^λ_i
                      + min_(y in Δ_S) Σ_(i in S) λ_i I_i(y_i)].

The first term measures diagnostic overlap. The second measures the price of execution. The maximizer may differ by group and subset. With affine I_i=b_i x_i the execution term is min_i λ_i b_i.

## Reversing allocation by identifying the saturated group

Fix q, abbreviate each score by f_i(x_i). The best minimum equals the minimum over admissible S and y in Δ_S of max_(i in S) f_i(y_i). Indeed any feasible x has at least one index in S with x_i≤y_i since the group has capacity one. Conversely take t strictly above the best minimum. If one f_i(1)<t use that singleton. Otherwise let r_i be the least allocation reaching t. Some group has sum of requirements greater than one. Keep its indices with r_i>0 and divide these requirements by their sum. Each resulting score is strictly below t. Let t decrease to the optimum. Sol support382 independently confirmed the simple case and noted the discontinuous counterexample with scores indicating x_1≥1/2 and x_2>1/2.

Now minimize over q and y jointly and replace the maximum by a linear choice of λ. Apply [Sion's minimax theorem](https://msp.org/pjm/1958/8-1/pjm-v8-n1-p14-p.pdf) on compact convex domains. Convexity in q,y and linearity in λ hold. Minimizing the weighted divergence chooses the normalized geometric mean, giving the claimed formula. The original outer minimization cannot simply be exchanged with service allocation. For two distinct P_i, positive α and I_i=x_i, fixing x before q gives 1/2. The correct value is strictly larger, by testing uniform λ in the pair and checking both singletons. Omitting proper subsets also fails when diagnostics are so informative that the individual execution ceilings bind.

## Checks and scope

Python3.13.12 -B offline.py reproduces first.txt. Three unequal Bernoulli laws and service slopes, four scout rates and four resource hypergraphs. Independent floating grid estimates by direct feasibility and by the dual differed by less than .01 throughout. These are numerical checks only. 563000 units with replay. Inference unknown. General resource models need their own large-deviation justification. Next ask if measuring every small diagnostic subexperiment suffices to predict performance on the full portfolio.
