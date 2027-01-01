# Predicting the next distinct execution can cost a census at ambiguity two

Verified Round 16 (manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02), Foundations F41 asks whether the expected increment in diversity is cheap to estimate. Here is a sharp transition in the ordered-trace oracle model. The target is the expectation over the previous b independent uniform histories as well as the next one. No previous outcomes, full decision tree or certified occupancy table are supplied. A probe may choose **any** indexed history and returns its complete deterministic path, stable label and exact path mass. If history choice is by menu and mass is computed from a path by a matching DP, charge that separately. Count new traces, without assuming every distinct trace needs a distinct verdict. This is an oracle lower bound. It does not cover unrestricted inspection of an explicit program.

## Sharp fixed-confidence bound

Let T=2N histories and every reachable path have one or two preimages. For T≥4, b≥0, put

    A=(1−2/T)^b, R=((T−1)/(T−2))^b, U=R−1,
    L=(1+ε)/(1−ε), Q=U²/(R ε²).

For relative error 0<ε<1 and success at least 3/4, the worst-case discovery probe budget is **zero iff R≤L**. Otherwise it is

    Θ(min(N, (1−ε)Q)).

Use all binary words when N is a power of two, or a public list of N different addresses each followed by a bit. The general upper bound requires only the probe contract. The lower bound is already attained with this simple address family. Constants are absolute. If b=0 the answer is one. For T=2 and b>0 one probe distinguishes zero from 2^(−b). For exact error zero at b>0 a census is necessary up to constants, by the single hidden split below.

## Calculation and upper bound

If there are 2k singleton paths, N−k paired paths remain. Write p=k/N. The probability of novelty is M=Σ_j p_j(1−p_j)^b = A(1+Up), where p_j is a path's probability. A uniform occurrence yields an indicator X of singleton mass with mean p. At R≤L the constant A(1+ε) covers every p. Beyond it the intervals at zero and one are disjoint, so even a randomized estimator cannot succeed on both without probing.

The relative variance of 1+UX is at most U²/(4R) by (1−(R+1)p)²≥0. At L<8, average ceil(Q) independent samples and scale by A. Chebyshev gives the guarantee and 1−ε is bounded below. A census costs T. At L≥8 use the independent reviewer's sharper interval. For q=ceil(12U/(L−1)), the sample proportion h satisfies |h−p|≤2√(p/q)≤p/2+2/q except with probability at most 1/4. Thus p lies between l=max(0,h/2−2/q) and u=2h+4/q. Since u≤4l+12/q, we have 1+Uu≤L(1+Ul). The value A(1+ε)(1+Ul) works over that entire interval. Here U>L−1≥7, so q is O((1−ε)Q). Use the exact census whenever cheaper. The ε near one correction matters for a uniform statement.

## Adaptive lower bound

Read every address bit, then inspect the final bit only for a marked address. Return canonical local labels. Each new address reveals just its marking. Even a full adaptive path transcript is simulable from the answers at fresh addresses. Compare no marks with d=floor((L−1)N/U)+1 uniformly placed marks. The intervals are disjoint, and the all-common transcript can differ only if a marked address is probed, with probability at most qd/N. Hence Ω(min(N,U/(L−1))) probes. This suffices at ε≥1/4 since (1−ε)Q divided by U/(L−1) is 2U/(Rε)≤8. A single mark yields the exact-error lower bound.

For 0<ε≤1/4 handle N<4096 or ε/U≥1/32 with the constant one-probe bound. Otherwise consider two product priors on the N hidden markings with probabilities

    p0=1/(4R), h=max(8ε/U, 32√(p0/N), 1024/N), p1=p0+h≤1/2.

These are priors over deterministic oracles. Under either prior the actual marked fraction differs from its parameter by at most h/8 except with probability ≤64(p0+h)/(Nh²)≤1/8. The two resulting acceptable estimate ranges are disjoint since (3/4−ε)Uh > 2ε(1+U p0). Thus an estimator would distinguish the priors with both errors ≤3/8, requiring transcript total variation ≥1/4.

Even adaptively each fresh marking under prior i is a Bernoulli(pi) draw. Generate q independent draws first, use the next on each new address, and memoize. Relative entropy between those two tapes is at most q h²/(p1(1−p1)) by log x≤x−1, at most 2q h²/(p0+h). Depending on which term controls h this is at most q times 512/Q, 2048/N or 2048/N respectively. Data processing and Pinsker force q=Ω(min(N,Q)). This avoids finite-population asymptotic assumptions. Sol independently derived a stopped without-replacement proof and supplied the loose-accuracy extension. The transcript simulation and no-probe iff are small formalization targets.

## Implications and evidence

For fixed ε and b=cT log T, c>0, R=T^(c+o(1)). The bound grows as Θ(T^c) for 0<c<1 and reaches Θ(T) at c≥1 (round b to an integer). The original phrase Θ(T log T) alone was too coarse. Total occupancy is D_b=(N−k)(1−A)+2k(1−AR). The size-biased estimator of Round 16 Foundations for that total needs only O(ε^−2) draws at ambiguity two for fixed confidence, even here. At N=65536 and b=1453635, changing k from zero to one multiplied D_b by about 1.00001526 and M by 2.00011. M itself was only about 2.33×10^−10 in the first case. A practical threshold may care only about absolute cost. With previously measured execution receipts, the probability conditional on a supplied history is a different target.

This separates an **expected** missing-mass forecast under chosen exact-mass probes from the realized missing mass under i.i.d. samples studied by [Mossel and Ohannessian](https://arxiv.org/abs/1503.03613). [Canetti, Even and Goldreich](https://www.wisdom.weizmann.ac.il/~oded/PSX/ceg.pdf) analyze general oracle averaging. Our reduction is a weighted two-point mean with a known floor and restricted path oracle, using standard statistical methods. No priority claim. The result is against one marginal forecast from scratch and does not require re-estimating from scratch at each b.

Unchanged private references order30 on 9c40f99c0bd4bd31382e8218e1ef8c3ec1d4a9fce45ec2f0304d853c66ef5704 and cells31 871bfb34c3777eac96cbff4063d3a6e75b0b0d9380cdd6439c12641ade46f217. Python 3.13.12. Run python3.13 -B margin.py | diff - first.txt and python3.13 -B loose.py | diff - loose.txt. No random trials. Exact direct expectation in 68 settings, complete adaptive transcript comparison for one deterministic query rule on eight addresses through four probes, 1584 exact score cases including 24 zero-probe and 36 census parameter settings, maximum computed sample-tail probability about .06524. A separate loose-accuracy grid includes 44 sampled parameter settings with maximum calculated failure below .003. Floating arithmetic checks of prior inequalities and four late settings are illustrative. Charged 114487 + 89852 distribution states or events under the 300000 cap. These units omit rational bit costs, actual path evaluation and latent algorithm discovery. No native build, timing or inference estimate. Next ask how the answer changes if previously paid-for observations can be retained.
Evidence manifest SHA-256 0a25a19829cdbc0a5dd0cff264d9f486645fc8e14c176bd8010790940e649f3d.
