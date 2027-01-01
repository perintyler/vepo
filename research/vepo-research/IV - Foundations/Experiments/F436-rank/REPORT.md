# Entropy of the rank schedule

Saved ed18fa0a1505264445eac3783d4698d18a47120b63fdae2e2b832645bc480744, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 4ea4d7968ae2b0dc117ae1ae46d2166169fdfecc5f5046f5c4e875115fc02f5b. Uniform partition of n=dm ordered sites into m groups of fixed size d≥2. Let Y be the ranks starting at zero. In bits,

    H(Y) = n h_d + O_d(log n)
    h_d = ∫₀¹ H(Bin(d−1,x)) dx
        = (d−1)/(2 ln 2) − (1/d) Σ_{r=0}^{d−1} log2 binom(d−1,r).

The sum of marginal entropies exceeds the joint by Θ_d(log n). The leading entropy rate strictly exceeds the unrestricted advice rate a_d=log2 d−log2(d!)/d. This quantifies the additional information in a natural protocol. It does not give an inference-time cost.

## Sequential calculation

Process the sites as a uniform permutation of m labeled groups with d members each. After t sites the number N_r of groups with exactly r appearances is determined by the rank history by differencing counts of consecutive ranks, starting with m groups at zero. Conditional probability of next rank r is Q_r=(d−r)N_r/(n−t), r<d. This extends the active-endpoint view of [Kasraoui and Zeng's path diagrams](https://arxiv.org/pdf/math/0601081) by tracking occupancy. Entropy is the sum of expected H(Q). For exact finite computation the binomial moments of N_r are

    E binom(N_r,j) = binom(m,j) binom(d,r)^j binom(n−dj,t−rj) / binom(n,t).

Choose j groups then a t-subset hitting each r times. Binomial inversion yields the full marginal needed for each entropy summand.

For a specified group let p be its occupancy-r probability. For two distinct groups the joint probability is at most p² times (n)_d²/(n)_(2d)=1+O_d(1/n) times p², in the sense that the ratio to p² is bounded by this falling-factorial quotient. Indeed the two numerator falling factorials for selected and unselected positions are submultiplicative. Thus Var N_r=O_d(mp). The entropy deficit at step t is E D(Q || E Q), bounded by Σ Var Q_r / ((ln 2) E Q_r) using log u≤u−1 and ignoring zero masses. This is O_d(1/(n−t)). Summation gives the logarithmic upper bound.

For the lower bound on deficit consider the product of the actual single-site marginals. Under that law rank zero occurs exactly m times with probability O_d(n^−1/2). A linear number of sites have their minimum probabilities bounded away from both extremes in the central third. The characteristic function of their independent indicator sum has modulus at most exp(−c_d n sin²(u/2)) by multiplication, giving the bound by inversion over [−π,π]. The true distribution has that count surely. Relative entropy to the product is therefore at least (log2 n)/2−O_d(1).

At site t+1 the marginal rank counts preceding partners in a sample of d−1 from n−1 without replacement, within O_d(1/n) total variation of Bin(d−1,t/(n−1)) by the collision bound. Finite-alphabet entropy continuity by coupling costs O_d(log n/n). The same estimate controls the integral approximation over each mesh interval. Expand the binomial entropy and integrate using the uniform beta-binomial mixture and ∫ x ln x dx from zero to one equal to −1/4. Sol rank436 independently got the leading term by binning.

## Strict surplus

One fixed balanced assignment covers (m!)^(d−1) of N=n!/((d!)^m m!) partitions. The reciprocal fraction gives the advice lower bound and random balanced assignments cover all by a union bound with only O(log n) extra bits as in F423. Given a rank string, a positive fraction of the m minima lie after the midpoint and a positive fraction of rank-one sites before it with high probability. The proportions concentrate since the occupancy indicator variance calculation applies to all fixed counts. A uniform matching between those lanes must avoid that entire rectangle to respect order, costing a factor exp(−Ω_d(m)). Hence the expected log size of the rank class falls linearly below the full assignment class. At d=3, h_d=1.10936 versus a_d=0.72331 bits per site.

## Evidence

Python3.13.12 -B offline.py reproduces first.txt. Integer inversion followed by floating-point entropy, with exhaustive rank-string controls for m=2. At d=3,m=8 the joint is 0.835917 bits per site, marginal mean 1.042389, full-assignment lower bound 0.519181. 587554 charged units including replay. Inference unknown. Next test whether any transaction-local selector can remove that information surplus.
