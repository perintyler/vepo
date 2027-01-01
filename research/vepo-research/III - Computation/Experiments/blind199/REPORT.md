# Exact worst-case cost of blind class discovery

Vepo reference be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. Inspired by the failed and successful automatic198 attempts. This theorem concerns an opaque batch interface. It does not assume the physical observer already implements constant-price discovery.

Let any finite number of demands have unit native cost. All must finish and deadlines are absent. One probe at a label costs B≥1 and either identifies and fully serves its entire hidden class, or flags just this label as unsupported without serving it. A class can be served from any member. Native service gives no information about membership. Unknown outputs require service. Compare against the informed cost OPT, one per unsupported demand plus min(B,s) per size-s class. Worst-case expectation is against an instance fixed before policy randomness. Give the policy even the class histogram, including unsupported count.

## Theorem

Put A=B if unsupported rows are allowed and A=B−1 if all serviceable. The best ratio uniform over batch sizes is

    1 + min_{0≤p≤1} max{A p, sup_{integer s>B} (s/B−1)(1−p)^s}.

For A=0 probe all. Otherwise use the unique crossing. At interior p the heavy envelope has a finite maximizer, one of the adjacent integers at B−1/log(1−p) above B, by unimodality. The envelope decreases continuously from infinity to zero. Independently mark with probability p, probe marked rows skipping already served classes, and finish remaining work natively. Only the marking is nonadaptive. A probe costs B once per hit class. For s≤B relative excess is (B/s−1)(1−(1−p)^s)≤(B−1)p by the union bound. Above B excess is the displayed heavy term. Unsupported excess is Bp. Average with informed-cost weights. This finite expectation identity and the DP below are Lean candidates.

For optimality take an active heavy size m at the crossing p*, n nuisance rows (unsupported or successful singleton as appropriate), and L heavy classes. Uniformly hide membership. As L grows take n/L approaching m(m−B)(1−p*)^(m−1)/A. Then

    [n A p + L (m−B)(1−p)^m] / (n+B L)

has limiting minimum A p* by convexity and zero limiting derivative at p*. Both terms individually have that relative excess there.

Postpone native work, simulating uninformative service and omitting any service made redundant. Use instances with opaque outputs and no incidental side channels. Ignore repeated probes. Extend after stopping through exhaustion. Conditional on the transcript any unexposed label has the same chance to be nuisance or heavy, since remaining assignments are uniform. Thus the whole extended sequence of types has the law of scanning iid uniform row priorities, retaining just the first per class. Every realized stopping cost dominates the least cost over every prefix of that sequence. No independence of stop time is assumed.

At priority p the realized excess uses the actual nuisance fraction probed and actual heavy fraction unhit in place of p and (1−p)^m in the display. Both converge uniformly in probability to their means. Apply the law of large numbers at a fixed finite grid using independence across classes, interpolate by monotonicity and shrink the mesh by continuity. Hence even the least prefix converges after normalization to the limiting minimum in expectation by boundedness at fixed B,m. Some fixed assignment costs at least the distributional average. Sol independently derived this lower bound, flagging the distinction from a fixed-N optimum.

With p=c/B the heavy term is at most max over x≥1 of (x−1)exp(−cx)=exp(−1−c)/c. Equality in the limit follows by taking s/B approaching 1+1/c. The two variants therefore have the same sharp universal excess c≈0.4776700623 solving c² exp(c)=1/e, by bracketing the crossings. A giant class defeats pure native service while all unsupported defeats pure probing for large B. The guarantee can fail completely if only one special representative can reveal the class.

## Finite check and relation to prior work

With known n,L the exact optimal expected excess under uniform hiding satisfies

    V(n,L)=min{(m−B)L, [n(A+V(n−1,L))+mL V(n,L−1)]/(n+mL)}

with zero boundaries. These are the only undominated actions, stop or sample an exchangeable row. Uniform label randomization makes this optimal also for the worst assignment of this histogram. At B=2 with unsupported allowed, m=6 and (n,L)=(3,1), optimal ratio 1.171429 beats independent marking 1.443821. At (219,64) it is 1.438306. The gain in absolute units appears bounded along the hard ray, left open. Replay nice -n 15 python3.13 -B test.py all. Python 3.13.12, 352779 rational table cells, 135454 scalar checks including floating envelope evaluation. No native timings.

[Black, Mazumdar and Saha](https://arxiv.org/pdf/2505.05009) learn partitions using limited pair and subset queries. Here probing one label reveals its full class and native fallback removes the need to learn the full partition. [Chugg and Maehara](https://arxiv.org/pdf/1810.01730) study priced probing with activity probabilities and submodular gains. Here activity and class are adversarial, the objective is mandatory completion and the benchmark knows every membership. The synthesis is the sharp adaptive ratio under these specific service semantics. Next charge real per-target work and variable native costs.
Evidence manifest SHA-256 c1ac620fb5405ba17433a5462f5c94d0534c80758f968a291dea427e717356a6.
