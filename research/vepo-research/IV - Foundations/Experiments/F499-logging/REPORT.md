# Which logs preserve every future price?

Saved d8206f57212fea1cdbdf2c89e49644ceb815d502a3ac37c5547538556dc519df, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 3eb1afb4e9e49b6e483a01b4bd6f3065eb58ed5cd777d537154cf89f514566ea. F491 with randomized logging, maximum h≥2. At q=1/2 charge expected replies b∈[0,h] allowing zero. Let S_h be the sum of fair independent correctness signs with labels, raw signs otherwise. Take all centered functions f(S_h) of variance one, restricted to even functions without labels. Measure a design by the minimum over f of

    E [ E(f | stopped log)² ].

This is a smallest-eigenvalue criterion of the [E-optimal design](https://arxiv.org/abs/1403.3805) kind. Its maximum is min(1,b/C_h), where C_h=h except when h is odd and labels are absent, in which case

    C_h=h−Pr(S_{h−1}=0).

Buy a full calibration panel on that fraction of tasks, skipping the last vote after a tie in the exceptional case. Stop immediately on the rest. This preserves all functions on selected tasks by F491. The result prices expected charges at the fair law. No assertion about operational value at all accuracies.

## Dual meaning

Conditional expectation K maps the centered full space into the log space. For any centered target f, the constraint that a log statistic g reproduce its mean at every q is K* g=f. Indeed the full likelihoods relative to fair span the complete count space with labels, or the symmetric subspace otherwise, by F491. With labels the truth is independent of correctness, and policies may depend on raw sign orientation. Without labels the likelihood depends on the absolute margin. Conditioning a terminal score on the count and projecting to this space yields the adjoint. Hence the worst minimum fair variance for unbiased prices is the reciprocal of the criterion by diagonalizing K* K, infinite for zero minimum. The cost class consists of all linear count prices, a stronger requirement than one preselected decision.

## Sharp upper bound

For labeled logs and even h unverified logs take the product of all h signs. Its conditional expectation vanishes if any vote is missing. Retention is at most P(T=h)≤b/h with T the number paid. Full ordered prefixes, private randomization and truth when available only strengthen the logger.

For odd h without labels take the highest even [Krawtchouk](https://arxiv.org/abs/1603.00196) mode, the sum of the h products omitting one sign each, divided by √h. It is centered and has variance one by orthogonality. Its square at completion is S_h²/h. With t replies observed its conditional expectation is zero before h−1 and has square 1/h at h−1.

Write p=P(S_{h−1}=0). At a prefix with t≤h−2 and sum s the conditional loss from stopping is (s²+h−t)/h. Relative to completing except at a tie the conditional expected charge saved is h−t−p_s, where p_s is the chance of a tie at h−1 from this prefix. The loss is at least the saving divided by h−p because

    (h−p)s² + h p_s ≥ (h−t)p.

For s≠0 use h−p≥hp for h≥3. For s=0 use p_s≥p since the remaining even walk is shorter. At h−1 a tie makes stopping free, and otherwise the loss s²/h exceeds 1/(h−p) since |s|≥2. Equivalently replace any final tie query by an independent fair draw for the fair retention calculation. Summing the prefix inequalities gives the desired bound. Sol logging499 identified this prefix comparison and checked different witnesses through five.

## Check

Python3.13.12 -B offline.py reproduces first.txt. Enumerated all 5,26,677 stop/continue binary trees through depths two to four. Exact net-reward dynamic programming through selected h≤64 agrees on the highest mode. A single preselected quadratic mode permits a strict improvement at h=4. It need not price all future decisions. Charged 13148 cells including replay. Inference unknown. Next determine the maximal gain for that specialized direction.
