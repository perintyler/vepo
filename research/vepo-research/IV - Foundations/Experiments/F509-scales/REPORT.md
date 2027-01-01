# The price of discovering agreement across unknown difficulties

Saved f02b56e4a97d600e5b633bf9dcc3a19f7404e4862af6f0fe57fb86761e24f1d1, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 5383dc528a4ddb87b223b4fd493f419a415d57fae3f1cddc48de9d35d2c2c47b.

## Theorem

A task has a hidden bias magnitude √θ in [0,1] and an independent uniform orientation. Replies conditional on both are independent signs of that oriented mean. Draw tasks independently. Choose a randomized rule on one task, 1≤T≤h replies, with real score Y satisfying EθY=θ everywhere. Fix a design mean 0<p≤1/4. Over populations with Eθ=p, minimize worst E T Var Y (product of population averages with variance across tasks). Up to universal constants, for every h≥2 this is

    1/h + p log(1/p).

The p supplied to the designer can equally be an upper bound on the mean by the upper proof. It does not authorize simply returning p. This prices a reusable conditionally valid measure of excess pair agreement. Fixed n completion has unique symmetrized minimum variance score U_n=(S_n²−n)/(n(n−1)), by conditioning on counts, reflection and polynomial uniqueness. Its worst product is (1−p)(np+2/(n−1)), by counting pairs with two, one or zero shared indices and maximizing Eθ² at p. Thus even optimally choosing n loses a divergent factor at large h as p decreases.

## Lower bound

Let R be worst product, c=E0 T. For the population with mass p/θ at θ≥2p and remainder at zero, cost ≥c/2. Population variance ≥p(θ−p) by conditional unbiasedness. Taking θ=1 shows R≥3cp/8. Consequently E0Y²≤4R/c and EθY²≤C Rθ/(pc) (add p² to variance then restrict to this atom).

The fair score of the transcript for θ at zero is A_T=∑_{j≤T} S_{j−1} X_j by expanding the two oriented likelihoods. Thus 1=E0 Y A_T. Orthogonality and stopped random walk isometry give E0 A_T²≤∑_{j≤h} E0 S_{(j−1)∧T}²≤hc. Hence R≥1/(4h).

Write M=max_{j≤T}|S_j|. At θ=1/n for dyadic n≥2 the likelihood up to time t is at most exp(|S_t|/√n). On M<√n the contribution to EθY is at most √(4eR/c) in magnitude. On hitting √n change measure at the first crossing, with overshoot at most one, giving Pθ(hit)≤e² P0(hit). This uses the independent reviewer's crossing argument. For θ≥2p and θ≥4√(eR/c), Cauchy on the crossing event now gives

    n P0(M²≥n) ≥ const · pc/R.

If R≥√p the required result already follows. Otherwise c≥1 gives order log(1/p) such scales for small p. Their sum is ≤2E0 M²≤8c by Doob. Cancel c. The bounded range of larger p follows from the endpoint. This part works even for unbounded almost surely finite stopping with finite costs and second moments since each stopped-path likelihood is valid.

## Construction

Choose N=2^K the largest power ≤min(2h/3,1/p), using U_2 directly if h=2. Sample n=2,4,...,N with probabilities q_n proportional to 1/n+K/N, whose normalizer lies between 1/2 and 2. Let k=log₂(N/n). A gate G_n accepts iff |S_{jn}|≥3j√n at each j=1,...,k, rejecting on the first failure. G_N=1 and G_1=0. Use disjoint panels for G_n, G_{n/2}, and U_n. Only buy U_n if the gates differ. Return

    Y=(G_n−G_{n/2}) U_n/q_n.

Independence conditional on orientation and magnitude and telescoping give exact unbiasedness. The cap is ≤3n(k+1)/2≤3N/2. With nθ≤1/4, Hoeffding gives pass probability through j ≤2 exp(−25j/8), hence expected gate work O(n). Always gate cost ≤kn. Under any population of mean ≤p the extra expected work costs O(∑ q_n k n²p)=O(K) by Markov and geometric summation, including the previous gate by the same bound with k+1. Baseline work O(∑ q_n n)=O(K).

Write d_n for conditional disagreement probability. Conditional U_n second moment is O(θ²+1/n²) by the same pair counts. For nθ≤1/4, d_n≤4(n/N)^4 including the terminal. Summing d_n Eθ U_n²/q_n over this region costs O(1/(NK)) using q_n≥K/(2N). For nθ≥72 both gates accept except with probability O(exp(−nθ/16)) by summing the wrong-side Hoeffding bounds from j=1 upward. Together with the bounded number of intermediate levels and q_n≥1/(2n), the rest contributes O(θ) by geometric spacing. Integrate then multiply by cost to get O(1/N+pK), as required.

## Position and evidence

[Vihola, Example 9](https://arxiv.org/pdf/1512.01022) gives the random single term method. [Lee and Valiant](https://arxiv.org/pdf/1904.09228) give adaptive coin population estimates for separated classes. The result here combines a crossing lower bound across a continuum, sequential gates with independent correction and a terminal weight floor for an exact moment with a deadline. No novelty priority asserted.

Python3.13.12 -B offline.py reproduces first.txt, 566372 charged block transitions and level units per pass, 1132744 including replay. Floating propagation checks conditional identities, cap and loose envelopes, with fair, intermediate and deterministic controls. Columns N, fair work, fair second moment times NK, maximum sampled two-atom product times N/K and optimized fixed comparator on n≤N in those units at p=1/N. The conservative construction loses badly through N=512 (56.40 versus 7.21 on this grid). Rate superiority is asymptotic. Inference unknown. Next decide if randomizing length independently of replies can already obtain this rate, then reduce the constants.
