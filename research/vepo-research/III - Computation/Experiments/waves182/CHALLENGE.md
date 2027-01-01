# Independent paper challenge

2026-12-19T20:24:49Z. Paper only. Inference cost unknown.

For fixed allowance density 0 < ρ < 1, the four-row group gives an Ω(log M) lower bound on the maximum number of simultaneous-feedback calls needed for O(√M) worst-case expected regret. Allow arbitrary combinations of row paths in one call. Set p = √ρ and draw the two connector bits independently with probability p. Both leaf rows are always live. A group is complete when both connectors are live and accepted when both leaf rows acquire their endpoints as packed seeds.

A complete group has ordinary spanning-tree weight 12, from two leaf rows of weight 4 and two connector rows of weight 2. The zero-extra solution adds seed bonus 4. Taking two leaf seeds drops a connector of weight 2 and adds another seed bonus of 4. The saving is 2 for one extra. Without both leaf seeds, all seed bonuses total at most 4, since any connector seed has zero bonus. In an incomplete group the two leaf seeds can coexist with all live ordinary edges at zero extras, attaining the unconstrained optimum. If B groups are complete and Y complete groups are accepted, the offline saving is 2 min(s,B) and regret is at least 2(min(s,B) − Y).

For analysis, assign each group's connector bits in order of first inspection. Independent identical laws give the same distribution for the original controller on fixed masks, including adaptive side choice. Break same-call ties by a fixed rule. Grant all first bits at the start in this ordered-token experiment, and grant a group's remaining bit after its acceptance call. The original controller ignores the grants. First-bit-dead groups cannot use an extra through acceptance. Every unexposed second bit among first-bit-live groups remains independent Bernoulli(p).

A first-bit-live group cannot reveal a live second bit before its acceptance call while keeping both leaf seeds possible. A live connector visited before its incident portal is seeded acquires that portal irrevocably. For the group to stay eligible after inspecting its first live connector, it therefore needed to seed the incident portal by that visit. The other connector touches the opposite portal, so a live reply on that row either spoils the opposite seed or finds it already acquired as a seed. This also covers queries in the same call. If the controller secures both seeds in that call, the requests had to be chosen before receiving its replies. A previously revealed dead connector makes the group definitely incomplete.

Let Y_j count complete groups accepted through call j. Given the history including the grants and controller tape, let x count new risky acceptances in the chosen call. Each has an unseen second bit. All x bits can be live simultaneously, with the same submitted requests, so the hard cap requires x ≤ s − Y_j. The realized complete mask already determines the excess from each accepted pair, even if the controller has not yet inspected its connectivity. The conditional expected increase is p x. Thus E[s − Y_{j+1}] ≥ (1−p) E[s − Y_j]. Pad stopped histories with empty calls. After r calls E[s − Y_r] ≥ s(1−p)^r.

Here B is binomial with mean ρM and E[(s−B)_+] ≤ √(Mρ(1−ρ)). Consequently the expected regret is at least

    2 s (1−p)^r − 2 √(Mρ(1−ρ)).

The bound survives averaging over controller tapes, so some fixed mask incurs at least this much expected regret. For a uniform O(√M) bound, r ≥ log(M)/(2 log(1/(1−p))) − O(1), with constants depending on ρ and the regret constant. One can also take p² > ρ, in which case the shortage correction is exponentially small by binomial concentration. This proves necessity for a bounded call budget. It leaves the expected-stopping-time variant and general matching upper bound open.
