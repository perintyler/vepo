# A sharp adaptive lower bound for one-bit investigations

Saved 99e7a9fe9475a2849873654cc97027738536dbef04611c16ce4a6827c1348bc7, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 4c2fbfc87ad29edd70eea959aa1728355b7a724e55f21bb8482478d4fd6d3167. With F394 dimensions n≥3, charge one investigation per choice of prior and finite menu. The oracle says only whether optimal reward drops **strictly** when replacing A by B. To distinguish directional loss zero from loss ≥ε requires

    Θ_n(ε^(−(n²−n−1)))

queries in the worst case, including adaptive randomized policies with any fixed error δ<1/2 (constants can depend on δ). The same order holds for a fixed test suite estimating the loss within ε by the largest observed drop when given numerical drops. The latter is a statement about the maximum statistic. Access to arbitrary numerical responses with unrestricted reconstruction is a different problem. Compare the [finite randomization criterion](https://arxiv.org/pdf/1402.4884), which takes channel matrices as inputs.

## Upper bound

Use the normalized reward mesh of F394 and an ε-scale simplex mesh on priors with constants chosen to keep total error below ε/2. Each of the two rewards is Lipschitz in prior L1 by taking a maximum over complete policies with [0,1] payoffs. The exponent is n(n−2)+n−1.

## Enlarge the packing

Use the F394 construction with t=ε. Before normalizing, multiply c_i for i>0 by independent nearby positive coefficients a_i subject to Σ a_i=n, retaining c_0 at its original value. Strict positivity and conditioning persist on sufficiently small fixed boxes. The normalized prior p is proportional to C(a+1/n), where 1/n denotes a constant vector. Thus p gives n−1 new free coordinates. Indeed given U and p, invert C and rescale to recover a+1/n of known sum n+1. This inverse is uniformly Lipschitz on the chosen box. All ties and the loss certificate remain valid. The center contribution to BK stays bounded below so small t is admissible.

Consider one query shared by two nearby parameter choices. F396 applies with the same q in both and with W_j varying smoothly in both parameters. Hence selected columns D,E satisfy max_j ‖diag(q)(D_j−E_j)‖∞=O_n(ε max(S,S')), where S,S' are the weighted range sums. This gives |S−S'|=O_n(ε max(S,S')). Therefore the normalized vectors of weighted row ranges are O_n(ε) apart. They approximate the respective p vectors to this accuracy by F395. The normalized selected reward rows also recover the U matrices to O_n(ε). The inverse above now recovers all parameters to O_n(ε). One query can hit at most one point of a sufficiently separated grid of N=Ω_n(ε^(−(n²−n−1))) harmful pairs. The argument allows arbitrarily many unused actions. For estimation by a maximum use t=2ε to force a positive hit and include a constant zero control.

## Adaptivity

Use a harmless control splitting one reading into two equivalent outcomes to match dimensions. No query is positive. Couple the adaptive run on each harmful pair with the control by sharing the same random seed. Until a hit the transcripts are identical. Let p₀≤δ be the probability of reporting harm on the control. For each harmful pair the event of a hit on a control path that reports no harm has probability at least 1−δ−p₀. Summing shows expected queries on the control are ≥N(1−2δ). With a fixed cap Q we even have Q(1−p₀)≥N(1−δ−p₀), giving Q≥N(1−2δ)/(1−δ). Sol prior397 supplied this strengthening. The bound prices total queries even if many run concurrently.

## Evidence

Replay offline.py with Python3.13.12 -B -P using saved research/foundations on PYTHONPATH. At n=3,4,5 the exact solver recovered all twelve prescribed priors, rewards and losses. Prior matrices have rank n. Both directions of the split control give zero. 59016 units plus 28 capped solves with replay. Inference unknown. Next test whether recording numerical differences allows much shorter investigations.
