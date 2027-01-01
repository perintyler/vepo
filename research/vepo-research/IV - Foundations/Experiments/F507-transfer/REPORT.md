# A sharp asymptotic price despite the failure at 24

Saved d8206f57212fea1cdbdf2c89e49644ceb815d502a3ac37c5547538556dc519df, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence e0dd9012f75cca8927b8d1af38de83bb4cd677849edbd112ebd01f40394e4c92. Consider independent replies conditional on a common signed mean ±x with the two signs equally likely. Design a randomized bounded stopping rule and a score Y on one log satisfying E_x Y=x² for every x∈[0,1]. Let I_h be the reciprocal of the minimum product E₀T E₀Y² at fair replies, with at most h observations. Then

    I_h / h → π/2−1.

Thus optimal stopping and exact unbiased scoring improve the fair information per reply by a factor tending to π−2 over always taking h votes. This is smaller than the known-direction gain in F500. The proof combines [local optimal design](https://arxiv.org/pdf/0911.3801), the [folded normal](https://stat.cmu.edu/technometrics/59-69/VOL-03-04/v0304543.pdf) and the F506 intensity. The model and the criterion are specific. Charges and variance outside the fair reference can differ.

## Converse

Use even h first. Write a=√(2/π), v=1−a², γ=v/a and k=v/a². Let V_r(s)=Var |s+S_r|. For nonnegative integer s, V_r(s+2)≥V_r(s). To prove this take U=S_r+s+1. The difference of variances is the covariance of |U+1|−|U−1| with |U+1|+|U−1|. The latter is increasing in |U| in the weak sense, while the former equals twice the sign, including zero. Conditional expected sign is nondecreasing in the magnitude. Indeed at positive magnitude z the ratio of the two masses is p_r(z−s−1)/p_r(z+s+1), increasing by the consecutive binomial ratios along the parity lattice, with missing negative partners giving infinite ratio. This proves the inequality.

For r even the smallest variance on admissible shifts is V_r(0). For r odd it is V_r(1)=V_{r+1}(0) by symmetry of the extra vote. For even r, E|S_r|=r binom(r,r/2)/2^r by telescoping. Stirling gives V_r(0)=v r+1/π+O(1/r) for r≥2. Consequently, at any T≥1,

    E [ E(|S_h|−E|S_h| | log)² ] ≤ V_h(0) − E V_{h−T}(S_T)
                                             ≤ (v+O(1/h)) E T.

On T≤h/2 the common correction 1/π cancels, with O(1/h) error. On the rest the error is bounded and P(T>h/2)≤2 E T/h. Sol transfer507 independently handled the short stopping issue by an early checkpoint.

The pair coefficient α of the centered absolute sum is E[|S_h|(S_h²−h)]/[h(h−1)]~a/√h by the normal limit and bounded fourth moments. Unbiasedness implies E₀[Y(|S_h|−E|S_h|)]=α by F505. Cauchy–Schwarz gives limsup I_h/h≤v/a².

## Attainability

Normalize the walk endpoint Z_h=S_h/√h. The complete-data target W_h=Z_h²−1 has expectation (h−1)x². We will first use a score whose conditional projection nearly equals W_h, then remove the residual exactly. All projections and norms below use fair replies. Symmetric endpoint functions suffice by F501.

Use the positive measure w from F506. For fixed small ε>0 restrict it to [ε,1−ε] and write w_ε for that restriction. Put η=ε+w((1−ε,1)), M=k+η+w_ε((0,1)). Use probabilities w_ε/M of stopping early and remaining probability (k+η)/M at completion. The duration fraction should approach

    (k+η+∫ t w_ε(dt))/M = (1+o_ε(1))/M,

where o_ε tends to zero as ε decreases. On the retained interval the availability inequality of F506 now has slack at least ε before dividing by M. Removing earlier contributions can only help there since their integrands are negative. The removed late contributions are covered by η.

### Realization on the walk

Round retained mass to nearby even times j, with probabilities b_j. At every assigned j check

    b_j ≤ p_j(0)−Σ_{i<j} b_i p_{j−i}(0).

Dividing by p_j(0) gives the continuum inequality uniformly up to o_h(1) for fixed ε. To see this, the density is bounded on the retained compact interval so b_i=O_ε(1/h). Away from i=j the ratios converge uniformly to (1−i/j)^(−1/2) by the central binomial estimate, giving uniform Riemann convergence. The part with 0<j−i≤δh is O_ε(√δ) uniformly by summing the inverse square roots, also for the integral. The left side divided by p_j(0) is O_ε(1/√h). End cells displaced by O(1/h) obey the same bounds by continuity from the retained side. Hence for large h the slack enforces feasibility. Use the prescribed probability divided by available tie probability as in F505.

### Projection and variance

Let D_h be the conditional mean of |Z_h|−E|Z_h| at the stop. For early stops on ties the conditional variance of |Z_h| is V_{h−j}(0)/h. Hence for fixed ε and large h,

    E D_h² = v E(T/h) + O(1/h).

Given endpoint z=s/√h, projection of D_h is |z|−E|Z_h| minus

    Σ_j b_j [|z|−E|S_{h−j}|/√h] p_{h−j}(s)/p_h(s).

This follows by completing the walk independently after the stop. The ratios converge uniformly on bounded z and retained j/h to the Gaussian density ratio in G_t from F506. This is the local binomial estimate on the common parity lattice. The ratios are uniformly bounded by a constant depending on ε even in the tails, since each is maximal at zero by consecutive binomial ratios. Uniform fourth moments therefore give convergence of squared projection errors after averaging over endpoints. Equivalently the limiting function for M times the projection is

    (k+η)F + ∫(F−G_t) w_ε(dt),

with F(z)=|z|−a. By F506 this tends in Gaussian L² to γ(z²−1) as ε decreases.

### Exact correction

Scale D_h by M/γ to obtain Z, and write R_h=W_h−E[Z | S_h]. For fixed ε followed by large h, the fair L² norm of R_h tends to a quantity δ_ε→0. Independently choose a complete panel with probability ρ=(δ_ε+ε)/M, otherwise use the tie policy. Return R_h/ρ on the complete branch and Z/(1−ρ) on the tie branch. The conditional projection on S_h is exactly W_h for each sufficiently large finite h. Conditional ordered paths at fixed count and independent random seeds have the same distribution under every x, so division by h−1 gives the required exactly unbiased score. Averaging within stopped strata can only reduce reference variance.

In the iterated limit the cost fraction is (1+o_ε(1))/M. The second moment before dividing by h−1 is at most M[v/γ²+o_ε(1)] since the correction contributes asymptotically M δ_ε²/(δ_ε+ε). Thus limsup h times the optimal product is at most v/γ²=1/k. This proves the claimed equivalent along even horizons. Monotonicity of I_h between its even neighbors handles odd horizons.

## Diagnostics

Python3.13.12 -B corrected.py reproduces second.txt. Original normalization omitted the integer scaling of the pair coefficient. AMEND.md records this correction and an added full-panel lower control. Initial charge 256707, successful run and replay 513414. Exact Bellman tests include all admissible shifts at selected horizons through 192. For odd h use the conditional value of the next even payoff. At h=192 the absolute-value certificate gives I_h/h≤0.568920 rounded upwards, close to the limit 0.570796. The finite checks support the converse and do not simulate the singular measure. Inference unknown. Next turn the finite mixture solver into a usable design and score generator, with independent replay certificates.
