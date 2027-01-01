# Adaptive progress with a menu of verification depths

Let T be required progress in cumulative hazard units. An extension of length d costs d and survives independently with probability exp(−d). A failed ancestor spoils its whole subtree. In each of m fixed waves start from the deepest certified sound state. Dispatch independent components consisting of arbitrary trees of the F107 kind, with one common remaining depth per component. Different components can aim at different depths. At wave end learn whether each reached its target. Only certified successes can seed work in later waves. The total work along every outcome is at most B. Checks are free. The requirement is to reach progress T in at most m waves. A zero advance preserves the current state.

**Theorem.** Let κ≈0.306334912665 be the limiting normalized exponent per work in F107. If z=(κB/m)^m exp(−T) tends to a finite positive value as T→∞, the optimal success probability tends to

    V_m(z)=1−exp(−t) Σ_{i=0}^{m−1} t^i/i!,    t=(m! z)^(1/m).

Use equal work per wave. The distribution of target depths matters. For m=2 the best single common target per wave gives only (1−exp(−√z))², strictly below the displayed limit. A menu of depths with equal intensity increments suffices to approach the optimum. For fixed success probability in (0,1) the required work is asymptotic to m z^(1/m) exp(T/m)/κ by strict monotonicity.

## Ideal one-wave operator

V_m(0)=0 and V_m′(z)=exp(−(m!z)^(1/m)). For m≥2 suppose independent targets at u>0 have failure exponents given by a positive measure ν. The largest successful target Y, or zero on complete failure, satisfies P(Y>u)=1−exp(−H(u)), H(u)=ν((u,∞)). With ∫u dν=∫H≤z,

    E V_(m−1)(Y) = ∫ V_(m−1)′(u) (1−exp(−H(u))) du ≤ V_m(z).

Indeed for multiplier exp(−t) the pointwise optimum after subtracting exp(−t)H is

    H(u)=[t−((m−1)!u)^(1/(m−1))]_+.

This is decreasing. Its integral is t^m/m!=z, by integrating the lengths of its horizontal slices. With r=((m−1)!u)^(1/(m−1)), direct integration gives V_m(z). The integrand is strictly concave in H. Thus a single positive step cannot give the same value. A finite menu approximates the optimum by dividing [0,t] into N equal intervals, taking one atom per interval of mass t/N at the interval average of u(r)=r^(m−1)/(m−1)!. This preserves the budget and converges by bounded convergence.

## From actual trees to the operator

Fix K>κ. By F107 there is a finite d₀ such that every equal-height component of height d≥d₀, work c and failure exponent w has w exp(d)≤Kc. No such bound is needed at small depths. We may cap targets at remaining progress T by truncating arcs. Define P_m(B,T) as optimal probability, allowing any smaller budget. For fixed m one has

    P_m(B,T) ≤ V_m((KB/m)^m exp(−T)) + O_{m,K}((1+B)^(m−1) exp(−T))

uniformly for B,T≥0. At m=1 only components reaching T matter. For T<d₀ use the error term. Now condition on the first-wave plan with cost C and maximum successful advance D, zero if none. Set

    a=(K(B−C)/(m−1))^(m−1) exp(−T).

The inductive main term is V_(m−1)(a exp(D)). Short advances and no success contribute at most a exp(d₀) beyond the term obtained by considering only successful long components and taking zero if none. This uses V_j(u)≤u. Long components at targets u=a exp(d) have ∫u dν≤aKC. The ideal operator therefore gives V_m(aKC)≤V_m((KB/m)^m exp(−T)), by AM-GM. The case a=0 has zero main term. The inductive error has the claimed order since

    E exp(D) ≤ exp(d₀)+Σ_long exp(d) w ≤ exp(d₀)+KC.

This also covers early completion and continued work after failed waves. Sending K down to κ proves the upper bound. Sol adaptive_limit independently derived the ideal recursion and discarded short winning histories by bounding the chance of any unusually long successful step.

## Constructive limit

For a long target d and c exp(−d) tending to any positive finite constant, the attainable exponent tends to κ c exp(−d) in the sense of vanishing absolute error. Use complete groups from F108 with k=2^floor(d/(3 ln 2)) leaves, bottom mass b₀, adjusted stem and independent replication. Work per group is O(k) and unused final work is negligible. This proves the m=1 case.

Spend C=B/m. For m≥2 use the finite menu with a as above using K=κ. For atom u of mass h choose length d=ln(u/a) and allocate h exp(d)/κ. These costs sum to C, since aκC=z. For fixed N each d=T/m+O(1), so lengths are feasible and the preceding group construction realizes exponents tending to h. For a varying z use the corresponding continuous rescaling of the menu. After a success take the largest realized target. The remaining normalized resource equals that target exactly. Apply the induction hypothesis on the finitely many branches and allow failure if none succeeds. Then let N increase. This proves the lower bound with a hard budget.

For m=2 and just one target depth, its intensity h and conditional continuation resource u have hu≤z in the ideal limit. Their joint success (1−exp(−h))(1−exp(−u)) is maximized at h=u=√z by strict concavity of log(1−exp(−exp(x))) in x. The same inductive bound applies with a one-atom menu and the same negligible errors. Equal depths T/2 and equal work attain the limit.

## Checks and scope

Python 3.13.12, python3.13 -B verify.py. Menus with 1 through 256 atoms at shapes 2,3,4,8 and z=0.2,1,10 approached the predicted bounds. The one-atom column uses the interval average, not the separately optimized single target. At m=2,z=1 the best single target gives 0.3995764 versus 0.4130643. With 48 targets, direct finite trees gave 0.4042465 at T=32 and 0.4130515 at T=100, versus the ideal menu 0.4130518. Group repetition counts at very large scales use floating point with budget tolerance, for illustration only. Charged 96868 under 180000. Inference costs unknown. Manifest 24fb38c18da0c7e7aa1ec1af66875a404b3f94cf2fc401a8a44b8beb714c359d. Thread 01a28d3f-a562-7c10-a64b-fa6c984a0347. Owner /Users/tyler/repos/vepo, Slot /Users/tyler/.vepo/slots.noindex/vepo/slot-27, ref vfr-1219-foundations, saved 412a8c4caa2bc73bd71d8bd9bda8bf7f0557b03960ab12cb08bec88c4308ba0d, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP clean 2bb27f6 at launch, observed upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c, PR 73 head 525bb7d41dd6ce97710304d7ec1aea943620d320. Historical controls unchanged. Experiments are in this private program directory.

[Gallego and Segev](https://arxiv.org/abs/2210.07556) study adaptive probing to maximize the best value among a finite collection of independent variables. Here the probes themselves are designed, subject to a cost tied to their success exponent. Certified progress changes the remaining target geometrically. No optimality claim for real software or for mixed-depth targets sharing arcs within one wave. Can such sharing break the derived limit?
