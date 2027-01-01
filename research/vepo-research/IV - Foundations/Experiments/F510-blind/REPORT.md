# The cost of buying an entire randomized panel before seeing any votes

Saved f02b56e4a97d600e5b633bf9dcc3a19f7404e4862af6f0fe57fb86761e24f1d1, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence a42164001afed97036f4fc171e97f767d9aa4b2fdeec91eaa959746837ddb057.

Same one-task experiment as F509. Conditional on θ∈[0,1] choose a uniform orientation, then independent signs of mean ±√θ. Here choose 1≤T≤h independently of all signs, parameters and orientation. Require EθY=θ everywhere. For 0<p≤1/4 the infimum of E T times worst population variance over Eθ=p is of order

    1/h + p log²(1/p).

## Converse

The finite cap bound 1/(4h) follows from the fair stopped pair score as in F509. For the other term use Sol's integrated version of the truncated likelihood argument. Let V be worst variance. The endpoint mixture gives V≥p(1−p), E0Y²≤2V. Mixtures on {0,θ} give EθY²≤2θV/p when θ≥p. Assume V<√p for small p as otherwise done. Put L=ln(1/V), θ∈[V^{1/4},1]. Conditional on length m and all internal randomness the sign likelihood ratio has second moment ((1+θ)^m+(1−θ)^m)/2 under fair replies. Thus for t=L/(4θ),

    |Eθ[Y 1_{T≤t}]| ≤ √(2V exp(tθ)) ≤ θ/2

for sufficiently small p. By Cauchy and unbiasedness, P(T>t)≥pθ/(8V). Integrating this survivor lower bound over [L/4,L/(4V^{1/4})] yields E T ≥ p L²/(128V). For p bounded away from zero use the endpoint. This applies even if cost and score randomization share a seed.

## Matching design

N=2^K, largest power ≤min(1/p,2h/3), with U_2 for h=2. Random n=2,4,...,N has mass q_n proportional to 1/n+K²/N, a bounded normalizer above and away from zero. k=log₂(N/n). Gate G_n checks |S_{kn}|≥3k√n with G_N=1 and G_1=0. Buy G_n,G_{n/2},U_n on disjoint samples simultaneously. U_n=(S_n²−n)/(n(n−1)). Return (G_n−G_{n/2})U_n/q_n. As in F509 this telescopes and uses ≤3N/2 signs. Expected cost is O(∑ q_n n(k+1))=O(K²). When nθ≤1/4 disagreement probability ≤4(n/N)^4 by Hoeffding, and when nθ≥72 it is O(exp(−nθ/16)). In between there are O(1) levels. Conditional second moments of U_n are O(θ²+n^−2). On small levels use q_n≥const K²/N for a total O(1/(NK²)) after importance weighting. On others use q_n≥const/n for a total O(θ). Multiply by expected cost and integrate.

## Evidence

[Lee and Valiant, Theorem 3 and discussion](https://arxiv.org/pdf/1904.09228) study adaptive versus predetermined sampling for estimating separated class masses. Here a continuum of signal strengths is charged by integrating a single task's survivor function, giving a logarithmic separation from adaptive panels for a quadratic moment. Single term sampling follows [Vihola](https://arxiv.org/pdf/1512.01022). No priority claim.

Python3.13.12 -B offline.py reproduces first.txt, 281472 binomial, level and pair units per pass, 562944 including replay. Floating sweep including endpoints and all bracketing pairs from the grid at p=1/N. Columns N, work/K², fair second moment times NK² and sampled worst product times N/K². At N=4096 the latter is 69.29. Assertion work≤6K² is a grid check only, the analytic bound uses an unspecified constant. Large constants remain. Inference unknown. Next quantify b batches with data-dependent lengths.
