# Four replies require a genuinely randomized design

Saved d8206f57212fea1cdbdf2c89e49644ceb815d502a3ac37c5547538556dc519df, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 9d074d9f7e937c142afd9652c45ef0af5df888d61b6cdabdf260a647646abde4. In F501 with h=4 the minimum product of fair charge and variance is (18+8√2)/49. The best deterministic stopping tree attains 3/5. Randomization strictly helps even if ordered replies can guide every decision.

Always take two replies. On agreement take both remaining replies. On a tie continue for both with probability (4√2−5)/7, otherwise stop. Write A for the sum of observed pair products, B for the fourfold product if all observed and zero otherwise. Return

    (A + y B)/(8−2√2),   y=2−2√2.

## Proof

The path likelihood relative to fair is 1+x² A+x⁴ B for equal-prior orientation. Thus unbiasedness requires correlations (0,1,0) with (1,A,B) under fair replies. Write λ=9/2−2√2. Every procedure satisfies E(A+yB)²≤λ E T. To see this use martingale increments of A+yB. Their conditional squared gains at the four steps are zero, one, the squared two-vote sum, and the square of the three-vote sum plus y times the triple product (square the entire expression).

At the last step the gain is (1−y)²=2λ after a mixed triple and (3+y)²>λ after a unanimous one. Thus continuing dominates. At two replies a tie gives expected additional gain 2λ across two steps, exactly their price. On agreement the third step alone earns four and the last has positive surplus. Through the first two steps, the forced full tree has gain 6+y²=4λ and its conditional future value after either first sign is identical. Hence taking both initially is optimal at this price, proving the inequality. Cauchy–Schwarz now gives product ≥1/λ. This is the directional bound in [c-optimal design](https://arxiv.org/pdf/0911.3801).

With tie stopping probability p, E AB=p/2 and E B²=1−p/2, so y=−2p/(2−p) is exactly the orthogonalizing coefficient at the stated choice. Then E A(A+yB)=8−2√2. This proves unbiasedness and equality. Sol four502 supplied an independent concavity proof. A positive-length deterministic policy could only attain equality by the same agreement and mixed-triple decisions and an aggregate stopping probability p at the two ordered tie prefixes. Its p belongs to {0,1/2,1}, excluding equality. A lottery allowing a zero-length branch can rescale cost and variance reciprocally.

## Exact test

Python3.13.12 -B offline.py reproduces first.txt. Enumerates 677 binary trees including immediate stop. Tests the dual inequality in the quadratic field by integer comparisons. Exactly four positive-length trees attain the directional bound. For every deterministic tree project A off B to get its best nuisance-adjusted information per unit price. The maximum is 5/3, attained by stopping on both ties. Charged 26372 cells including replay. Inference unknown. Next obtain comparable bounds without enumerating the trees.
