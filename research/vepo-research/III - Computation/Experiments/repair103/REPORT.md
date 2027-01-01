# Zero excess after replanning from known views

Vepo reference be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. Forecast all identities in order. Observe each route-independent outcome only after choosing its action. Successful assignment installs that singleton, failed assignment discards the reader and starts an empty one, bypass leaves state untouched on either outcome. Count successful bypasses separately from failed attempts, restarts and planning work. No dummy reads. Comparator minimizes each coordinate on the successful subsequence with no resets.

**Theorem.** Beginning with any empty or singleton masks, use any matching of the greedy retained forecast of colors100. Replan after each failed assignment from the resulting states. At every prefix and for every identity the number of successful bypasses is at most the comparator's. Permitted resets can even give negative regret.

Fix c and write P(U,z) for the optimal c charges from z eligible readers on U. The colors100 slack walk starts at z, increments on any other color and decrements on c, clipping to [0,K] and charging at each attempted negative step. Equivalently the disjoint interval dual makes P the maximum of a constant and a constant minus z. Only a selected interval touching the first position pays z, and negative terms may be omitted. Thus for z<s the nonnegative gap P(U,z)−P(U,s) cannot decrease when shifting both inputs down by one. In particular

    P(cU,z)−P(cU,s) ≥ P(U,z)−P(U,s).

For z≥1 take the first step. At z=0 use P(cU,0)=1+P(U,0) and P(U,s−1)≤P(U,s)+1.

After a history let b be actual successful c bypasses and z current eligibility. Let B and s be charges and slack of the ideal walk on the healthy history. Maintain for each remaining forecast prefix U including empty

    b + P(U,z) ≤ B + P(U,s).

Initially equality. A plan realizing the greedy retained pattern is optimal through every forecast prefix. Following its successful first action then optimizing the rest preserves that cost for each prefix. Any improvement would splice into a better initial plan. This argument repeats for each prescribed continuation. The ideal walker also composes, proving preservation on success.

On failure of x≠c the post-failure availability for c equals that under hypothetical success. A routed reader ends empty instead of holding x. The comparator loses a potential increment, so future c charges can only increase relative to that forecast. On failure of c actual eligibility for c is unchanged because a routed reader was eligible, or the request bypassed. If z≥s then b≤B suffices. Otherwise apply the gap inequality to the pre-step invariant on cU. Taking U empty proves the theorem. Sol's independent CHALLENGE.md gives a coupling argument for the same theorem. The scalar gap and induction are Lean targets.

## Boundary

Two readers initially allow {d,e} and {e}. Forecast e c d c c. Greedy keeps four and bypasses the last c. After e only that reader can serve c and d restores at most one c eligibility. One legal plan serves all four on reader one. Fail just the first c. Reset reader one can handle d then c, while reader two still allows neither. One successful c bypass is necessary. The healthy oracle routes e to reader two, d to reader one, then c to each. Sol independently identified this witness.

## Evidence

Two identical Python 3.13.12 runs of python3.13 -B test.py, importing hash-pinned views101 definitions. Ternary words through length six, every multiset of zero through two initial masks. Universal game branches over greedy-compatible first edges and both outcomes, checking each prefix against the healthy DP. An existential game permits any first action including bypass, requiring both outcomes to win, wherever universal failed. 49185 initial games and 657915 cached game states. All 16395 empty-or-singleton games passed universally. Of the remainder 60 failed universally and all 60 admitted a winning causal policy. General existence remains open. No physical workload claim. This extends the reflected-count setting related to [colored bin packing](https://arxiv.org/pdf/1404.5548) and [two-sided reflection](https://projecteuclid.org/journals/annals-of-probability/volume-35/issue-5/An-explicit-formula-for-the-Skorokhod-map-on-0-a/10.1214/009117906000000890.pdf) to hidden losses under charged restarts.
Evidence manifest SHA-256 68574cd41f7a908623ac75b2a8f59dc43785711ba704eca520d8bc4fd160dc77.
