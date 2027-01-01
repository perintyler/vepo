# How locality scales with the number of independent proposals

k≥2 aligned proposals, n≥4 even stable named paths per proposal, D=n−1. As in F93 each has two unrestricted calls, no reply sharing, shared advance randomness, exactness through one fault and maximum singleton savings summed over paths. Require that for **every** subset of s proposals and every fixed choice of larger fault sets the probability all s fail is at most p^s, p=n/(2D). Define alignment A as the mean over pairs of (4 E overlap/n)−1 for opening sets.

**Theorem.** The maximum alignment satisfies

    1/D ≤ A_max ≤ min(1/√D, 1/D + B/(k−1)),
    u = 1+(k−1)/D,    B²(u+B) = k(k−1)(D−1)/D²,    B≥0.

Thus for fixed panel size and unbounded team the reuse gain over independent draws tends to n/(4D) common paths per pair. This limit holds even with only pairwise joint risk constraints. With triple risk constraints, once k≫√D the gain is little-o of the two-panel scale in growing dimension. With three proposals the F93 lattice maximum is unattainable at large n, but its leading constant is attainable along powers of four.

## Unlimited team construction

Draw one uniform name and exclude it from every opening. Each proposal independently opens a uniform half of the full n among the other D names, conditional on this anchor. Stop on one hit, otherwise complete the scan. For any larger input there are r≥1 faults outside the anchor. The conditional one-hit probability is r C(D−r,n/2−1)/C(D,n/2), which equals p at r=1,2 and decreases thereafter by the consecutive ratio. Thus every subteam is protected, even conditional on the shared anchor. Marginal work is fair. Expected pair overlap is (n/2)²/D.

## Moment upper bounds

For each proposal let z_i be its balanced opening sign vector divided by √n. Use coordinates in the D-dimensional space orthogonal to constants. As in F93, for any list of doubles on distinct proposals, separation events have joint probability exactly p^s, by averaging and the fact each split forces failure. Therefore with P_i=z_i z_iᵀ,

    E ⊗_(i in S) P_i = ⊗_(i in S) (I/D).

Indeed each entry is constant or affine in a separation indicator in the original name basis. The expected projector in those coordinates is the orthogonal projection off the constants divided by D. This gives E(z_i·z_j)²=1/D and E(z_i·z_j)(z_j·z_l)(z_l·z_i)=1/D² for distinct indices.

Set M=Σ P_i, with top eigenvalue L. The Gram matrix has the same positive spectrum. Its all-ones Rayleigh quotient implies 1+(k−1)A≤E L. For the pair-only assertion,

    E tr(M/k−I/D)²=(1−1/D)/k,

so E L/k≤1/D+√((1−1/D)/k), sufficient for the limit. For the stronger assertion, tr M=k, E tr M²=ku and

    E tr M³=k+3k(k−1)/D+k(k−1)(k−2)/D².

Consequently E tr M(M−uI)²=k(k−1)(D−1)/D². This bounds E L(L−u)_+² from above. Jensen gives the claimed cubic since x(x−u)_+² is convex for x≥0. Sol team_bound independently confirmed the cubic trace method with a different center, and flagged the failure of a fourth moment shortcut. Separated repeats introduce E tr(P_i P_j) tr(P_i P_l), outside the multilinear constraint. Compare [Haikin et al.](https://arxiv.org/pdf/1801.04548) on frame moments with erasures. Here the moments are forced by simultaneous fault guarantees and bound setup reuse.

## Three proposals

Exact pair optimality would force all three dot products into the two adjacent F93 lattice values divided by n. Their product would be at least (1/√D−4/n)³, larger than 1/D² for sufficiently large n. The following construction gives alignment (1−o(1))/√D despite this obstruction.

Let n be a sufficiently large power of four. Choose signs x,y,z jointly on n names by randomly permuting a table with counts

    n [1+t(xy+yz+zx)+w xyz]/8       for each sign triple.

Thus single signs have mean zero and every normalized pair correlation is t. Choose random t,w on multiples of 8/n with

    E t²=1/D,    E t³=1/D²,    E w²=(D−1)/D².

For w mix zero with the next multiple above 1/√n (E w²<1/n). For each h in {1/√n,1/√n−8/n}, mix h and −1/4 with probability of the negative value (1/D−h²)/(1/16−h²). The resulting third moments are respectively (1+o(1))n^(−3/2) and (−3+o(1))n^(−3/2), so interpolate the laws to obtain the target. Counts are nonnegative integers, with the negative value occurring with probability O(n^(−3/2)). Mean alignment is 1/√n+O(1/n).

These moments give the exact double constraints. Independent uniform balanced columns have the same three required moments, using independent-projector products for the triangle and the off-diagonal mean −1/D cubed for the squared triple mean. For any subset of the columns, mark two name positions per column and take the product of marked signs. Given the equality pattern of the positions, average over distinct row assignments. Inclusion-exclusion on coincident rows reduces to sums over unconstrained assignments for each coarser pattern. Each row contributes n times a moment of its odd-multiplicity columns. Singleton moments vanish. Each column occurs at most twice and with even total parity. The only surviving nonconstant products are two copies of a pair, a triangle of three pairs, or two copies of the triple. Hence the expectations agree, and expanding separation indicators proves the assertion.

If any set has at least seven faults, its marginal one-hit probability is at most the seven-fault value tending to 7/128<1/8. Otherwise at most 18 names matter. Sampling their table rows without replacement differs from independent row draws in total variation by at most 153/n. The table law converges in expected total variation to three independent fair signs, since t,w tend to zero in probability. For independent fair signs each double has hit probability 1/2 and each larger set at most 3/8. The smallest margin to the limiting product cap for a subteam with a nondouble is 1/32. Uniform convergence proves feasibility for all sufficiently large displayed panels.

## Evidence

Python 3.13.12, replay only python3.13 -B corrected.py. The initial verify.py run was manually interrupted at n=2^24 during a central binomial coefficient. Its structural budget overlooked integer size. The corrected version uses seven factors and retains the interrupted evidence. Anchor checks through n=80, 20 equality profiles and exact table arithmetic at six powers of two. The TV certificate did not close at exponents 10,14. It closed at 20,24,30,40. At 20 the normalized alignment was 0.998037 of the RMS bound. Corrected charge 14043, initial prefix bounded by the same count under 180000. Manifest 646caa13e95a8fa23fa68d56e64dc002812c9bd342ad5716d8e7e8dd8b3afa48. No timing or inference comparison. Thread 01a28d3f-a562-7c10-a64b-fa6c984a0347. Owner /Users/tyler/repos/vepo, Slot /Users/tyler/.vepo/slots.noindex/vepo/slot-27, ref vfr-1219-foundations, saved 4f65fc42da56f52d057c12b96bdc0e4122d29f4585b4cd6cc451685af65f02de, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP clean 2bb27f6 at launch, observed upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c, PR 73 head 525bb7d41dd6ce97710304d7ec1aea943620d320. Historical controls unchanged. Experiments are in this private program directory.

What is the cost of coordinating these audits when many teams need access to their own draws?

