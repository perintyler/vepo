# A minimax law for a fleet of independent investigators

Saved f02b56e4a97d600e5b633bf9dcc3a19f7404e4862af6f0fe57fb86761e24f1d1, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence bb5b274ce8e254ffed10e5f8e2709e327a7052d2c8617cac731b79c6669c4be1.

## Claim

Independent tasks have iid θ∈[0,1] drawn from an unknown law of mean μ≤p≤1/4. Each has its own hidden uniform orientation. Votes are independent given all latents with means ±√θ. No covariates. Estimate μ to absolute error ε≤p/8 with failure probability ≤δ≤1/4, ε,δ>0. With h≥2 votes per task and at most b≥1 committed batches per task, the optimal hard total vote budget is of order

    [1/h + p ln(1/p) L^b(1/p)] ln(1/δ) / ε²,

with L(u)=max(1,ln u), superscripts denoting iteration and universal constants. This allows biased and nonlinear estimates, shared randomness, adaptive task selection and revisits. Independent panels in b synchronous rounds attain the order. Thus coordinated task selection cannot remove the feedback cost in this model. No statement about semantic ground truth or correlated software tasks.

## Upper

F511 provides independent unbiased scores with work ≤C D in expectation and variance ≤C(p+1/(ND)), N the largest dyadic ≤min(2h/3,1/p), K=log₂ N, D=K L^{b−1}(K). For h=2 use pair products directly. Average a sufficiently large constant times (p+1/(ND))/ε² scores per group. By Chebyshev failure is ≤1/8. Terminate that group with arbitrary output if proposed work would exceed eight times the analytic expectation bound, adding ≤1/8 by Markov. Repeat independently with median over O(ln(1/δ)) groups. Round commitments can be checked before dispatch.

## Reduction

For priors A,B the full transcript likelihood ratio is the product of likelihood ratios of all ordered observed task prefixes. The policy kernel cancels. Index tasks by discovery order up to the hard budget, unused tapes empty. For each task separately freeze the other random tapes drawn under A and the scheduler seed. Simulating all intervening actions leaves a single-task b-batch rule with T≤h, possibly T=0. Its stopped log ratio is the corresponding summand, and taking expectation then summing gives exactly full KL(A||B). Costs decompose the same way. This is the coin decomposition of [Lee and Valiant, Lemma 18 and its proof](https://arxiv.org/pdf/1904.09228), also independently checked by Sol. Here all relevant sign prefixes have positive probability.

An estimate separating means more than 2ε apart forces full KL ≥(1−2δ) ln((1−δ)/δ) by data processing. We bound local KL per unit cost twice.

## A diffuse hard pair

For small p use dyadic n=2,...,2^J with J=floor(log₂(1/p)/4). Put w_n=p n/(2J), W=∑w_n=O(p^{3/4}/J). A assigns w_n at θ=1/n and remainder at zero. B multiplies these weights by 1+r with r=6ε/p and again fills with zero. Means are p/2 and p/2+3ε. Both priors put ≥1/2 at zero.

On a fixed induced rule let c=E0 T and Z_n be the stopped likelihood of the uniform orientation at θ=1/n relative to fair signs. Local densities are f=1+H and g=1+(1+r)H where H=∑w_n Z_n−W. Then

    KL(A||B) ≤ r² E0[H²/g].

Put u=ln(1/p)/8. Split the nonnegative sum into short U and long V according as T<nu or T≥nu for each n. If the tape is never queried the difference vanishes. Otherwise c≥1 under fixed side tapes. Since g≥1/2+V, the expectation is O(W²+E0 U²+E0 V).

For each short component pad to floor(nu) signs. Conditioning the fixed likelihood on the stopped data up to that horizon gives E0[Z_n² 1_{T<nu}]≤exp(u). Hence E0 U²≤W² exp(u)=O(p^{11/8}/J²). For long components use F511's uniform weighted survival lemma,

    E0 V=(p/(2J))∑ n P_{θ=1/n}(T≥nu) ≤ C pc/(J L^{b−1}(u)).

The short terms are smaller even for b=1. Since E_A T≥c/2 and L^{b−1}(u) is comparable to L^b(1/p), this proves the claimed cost lower bound for the feedback term. For p bounded away from zero, take a fixed small positive baseline mass ≤p/2 at θ=1, increase by 3ε, and otherwise use θ=0. Observing the latent atom itself gives O(ε²) KL per queried task.

## Deadline

Only h≤1/p needs a separate bound. Take A fair and B at θ=t=3ε. The stopped orientation mixture likelihood Z is at least (1−t)^{h/2} by geometric averaging, hence bounded below. For either oriented likelihood M_s stopped by T, its fair mean-square displacement d_s from 1 satisfies

    d_s=t∑_{i≤s} E0[1_{T≥i} M_{i−1}²] ≤ 2tc+2t∑_{i≤s} d_{i−1}.

Thus d_s≤2tc exp(2th) for s≤h. The increments of Z are √t times a fresh sign times half the difference of the previous oriented likelihoods while active. Orthogonality yields E0(Z−1)²≤2t²hc exp(2th). The reverse chi-square bound now gives local KL≤C ε²hc. Summing proves the remaining term.

## Validation and scope

Python3.13.12 -B offline.py reproduces first.txt. Cost 263832 units per pass, 527664 with replay. All ordered pairs of six-sign tapes, four deterministic policies including revisits, exact rational probability and leaf checks, floating KL comparison to 1e−13. Full versus side-frozen KL agrees in every case, including 0.000279707911 when the scheduler switches after a positive sign. The deadline second moment bound passes on the induced stopping rules. The tests cover small mechanics only. The multi-scale hard pair and uniform survival bound specialize the general coin technique to hidden agreement. No priority claim. Inference unknown. Next ask if agreement itself is exceptional among interactions of several investigators.
