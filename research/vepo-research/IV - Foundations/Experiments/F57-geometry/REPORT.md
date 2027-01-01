# Joint geometry can dominate all the individual markers

Put d+1 blocks of n sites {a,aa} between and around d separators b. Condition on n long choices in total. A text is determined by its composition x of n. Marker i is at zero-based position in+i−1+C_i with C_i the first i counts summed. The ranges are disjoint, so testing C_i=t requires just one byte equality.

Let the observer be a fixed binary tree of unary byte predicates with arbitrary labels. Probe once per exposed unresolved prefix each wave, learning the entire path and all reachable siblings. Independently draw from a fixed positive law conditioned on the prefix. Optimize that law over mixtures of r conditioned independent site models of arbitrary positive odds, then take the worst observer for each law before minimizing. For fixed d≥1 the optimum worst mean waves are

    Θ_d(log(n+1)+n r^(−2/d)).

Thus joint coverage matters even for unary observations. F56 corresponds to d=1. Assumes unrestricted work within waves and a fixed law, with component posteriors updated for restrictions.

## Lower bound

By Newton's inequalities each log component weight equals a constant plus Σ f_i(x_i), where f_i is the log elementary symmetric coefficient in block i and forward slopes drop by at least 1/n each step. Indeed divide the coefficient by binom(n,k) for log concavity and use the binomial ratios. See [Ren, eq. 1.1](https://arxiv.org/pdf/2501.07613).

Choose one mode per component. The cumulative simplex contains a cube of side c_d n about the evenly spaced point. A volume count leaves an integer center z inside it at sup distance ≥L=c'_d n r^(−1/d) from all modes for sufficiently small c'_d. Use the inner half for centers and exclude at most r(2L+1)^d points. Assume L exceeds a large d-dependent constant, else the desired penalty is bounded.

For each mode m, compare its block counts to those at z. The cumulative discrepancy implies positive and negative total discrepancies each ≥L. Choose a surplus i and deficit j each ≥L/(d+1). Fix these two indices for this component throughout every cumulative cube B_h around z of radius h≤R=floor(L/(4(d+1))). Each count differs from that at z by ≤2R, so both discrepancies remain ≥2R.

The reverse transfer j→i at m is feasible and has nonpositive gain. Thus Δf_i(m_i)≤Δf_j(m_j−1) for forward differences. At x in B_(h−1), moving one unit i→j gains Δf_j(x_j)−Δf_i(x_i−1)≥(4R−2)/n by comparing slopes. This fixed translation is injective and lands inside B_h. Sum within each component and then mix. For 1≤h≤R,

    μ(B_(h−1)) ≤ exp(−2R/n) μ(B_h).

Make an observer that excludes values outside B_R by successive coordinate equalities and then shaves off the two outer faces of each coordinate for each h descending to 1. All equality successes terminate, the all-negative path ends at z. Infeasible successes can be omitted. Along this path each test delays discovery by one wave with probability equal to the removed mass divided by the mass still present before the test. This follows inductively since an inherited sample, conditional on following the path, has the required restricted law and so does a fresh sample. For each shell the sum of delays in expectation is at least the removed fraction relative to the initial cube by bounding denominators from above. Thus the mean is at least R(1−exp(−2R/n))=Ω_d(n r^(−2/d)). This argument sums over complete shells, avoiding a boundary ambiguity in a drift proof.

For the logarithm, sort one coordinate's marginal in descending order and query all but the last value. Each largest remaining mass is at least average. The mean wave to the final leaf is at least the harmonic sum through n+1.

## Upper construction

The quantization problem on a simplex is classical. See [Reznik, sections 2–3](https://arxiv.org/pdf/1008.3597) and [Tang on divergence covering](https://dspace.mit.edu/entities/publication/d481ffc3-246e-4968-9c3b-a416236d8b87). We need simultaneous Bernoulli bounds, a restricted history sampler and a matching lower bound by realizable unary tests.

Use every integer vector t with entries 1 through g and maximum g. There are g^(d+1)−(g−1)^(d+1)=Θ_d(g^d). Choose the largest g fitting r, capped at ceil(√n). Mix equally with long probabilities q_i=t_i²/Σ t_j² in block i, conditioning each product on the total. Split weights for redundant components.

For y=x/n round up g√(y_i/max y) to t_i, replacing zero by one. Normalization gives ||√y−√q||₂≤2√(d+1)/g since the unrounded vector has length ≥g. Moreover y_i/q_i≤d+1, hence the same bound for complements by summing. Complement square-root differences are bounded by the vector error using the reverse triangle inequality on remaining coordinates. Bound each Bernoulli divergence by (y_i−q_i)²/[q_i(1−q_i)] via log u≤u−1. For q_i≤1/2 factor the numerator as the squared difference times the squared sum of square roots. For q_i>1/2 apply this to complements. The divergence sum is O_d(1/g²).

At y_i the count is a binomial mode of probability ≥1/(n+1). At q_i it loses a factor exp(−nD(y_i||q_i)). Conditioning on the total can only increase the probability of this count vector. Including the mixture weight gives −log minimum mass O_d(log(n+1)+n r^(−2/d)). Along a fixed path the delay indicators are independent by the conditional sampling induction. Their means sum to at most log inverse leaf mass by telescoping −log(1−delay probability). Taking exponential moments at one, then summing over ≤(n+1)^d leaves gives the upper bound.

## Evidence and scope

Sol cube_challenge independently got both bounds via drift and sphere smoothing. Here a common translation per component removes multiplicity loss and exact shell sums replace drift. On six heterogeneous cases with d=2,3 the script checked the translations with a weaker rational factor 1+R/n. At n=60,d=2, two components gave 39.005 mean waves to target including 12.189 in six central shells. Seven complete grid checks passed the mass inequality. At n=20,d=2 moving from 1 to 37 components reduced log inverse minimum mass from 35.972 to 6.644. These are deterministic examples.

The final grid d=3,n=8,g=4 stopped at its pre-combination resource guard. The last unexecuted check has no outcome. See STOP.md for full accounting, 180078 admitted including reserve of 185000 limit. Replay python3.13 -B verify.py on Python 3.13.12 expects the final guard failure. No retry, timing, model cost estimate or source change. Manifest 2763648551a2c485ee5fe0ccc1b90ba524b2df12a2a15fccc7e40300a012f9f1.

Thread 01a28d3f-a562-7c10-a64b-fa6c984a0347. Owner /Users/tyler/repos/vepo, Slot /Users/tyler/.vepo/slots.noindex/vepo/slot-27, ref vfr-1219-foundations, saved 37f2a34cb6413b75a35116cfd085634ff2a8e87b272d5bf9d427bd247926665f, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP clean 2bb27f6 at launch, observed upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c, PR 73 head 525bb7d41dd6ce97710304d7ec1aea943620d320. Historical controls unchanged. Experiments are in this private program directory.

The constants depend on d. Next investigate many independently constrained fields with no dimension dependence hidden in constants.
