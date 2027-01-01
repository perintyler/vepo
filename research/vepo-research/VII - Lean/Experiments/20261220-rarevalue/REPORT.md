# Late marginal returns at bounded ambiguity

20 December 2026 UTC. Round 16 Foundations SHA-256 552c1b2a0b794b2d839af7e0ce43fc42b2931e5555c1b725e524a4a128f5ffe1, verified manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02.

Foundations ends with the cost of estimating D_(b+1)−D_b, where D_b is expected distinct output count in b independent uniform draws of balanced history positions with replacement. Compare [Mossel and Ohannessian, Definition 5 and Lemma 8](https://arxiv.org/pdf/1503.03613#page=5) on coupling distributions for relative estimation of random missing mass. The present target is deterministic expected missing mass at a specified horizon. The estimator can see exact multiplicities and occurrence identities. We use the released report's common transcript idea. No general priority or implementation claim. Costs unknown.

## Machine checked

Occupancy.Marginal.report annotates each list position with its output, zero-based index and count in that list. sampleLaw uses the fact that a common prefix disjoint in labels from each tail yields identical reports on the prefix. Independent seeds are uniform over a finite nonempty list. A common sample-only estimator returns a rational in units scaled by T^(b+1).

For T=2m+10 use m common pairs and append either multiplicities (2,2,2,4) or (1,3,3,3) on the same four labels. Both tails have sum of squares 28. The total collision numerator, distinct support, population size and cap four agree. The actual maximum is three on the second side. On all lists with multiplicity cap three, small uses the previously checked histogram recovery with known support size. T, support size and collision numerator already determine every marginal. This proves sharpness for these statistics.

For any j with 2T≤2^j and b≥(T−1)j, largeRatio shows (T−1)^b≥2T(T−2)^b. All terms on the first side have multiplicity at least two, while the one singleton on the second side suffices to separate the 25% intervals. hard proves T≤30n if both have success at least 2/3. For comparison, the released statistical bound on total return stays independent of T at fixed accuracy, confidence and ambiguity. This contrast is under sample access. The marginal can be tiny.

Rare.menuHard and sameInfo transfer to binary menus with two different nonempty choices per site, using a common output length and injective marker code. Here IDs index the filtered output list. The proof does not grant access to the raw menus, other lengths, chosen indices, or an uncapped sampling rule. The common side statistics may be hard-coded. A fresh Sol challenge and independent type audit agreed. rare_value_control.py checked 33 pairs at late horizons, exhaustively expanded eight menus through 16 sites and compared 20 Lean record multiplicities. No CLI behavior is inferred.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3547 from 8a9eff77993ba914f0c41720e003fbf854c7d9bbc118a7f05532f4859e352121 to 76c720f5d68e4c65455aff8bdbfc440a628251c64e0eea786e05af65fc699339. Sync and all 1243 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 1,066 modules and 4,561 named theorems. Overlapping counts propext 4332, Classical.choice 3945, Quot.sound 4123. 224 axiom-free. All three controls passed in shared logs.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 16
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-rarevalue/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/rare_value_control.py
    CHECK_CHANGED_FILES="$(vepo ls 76c720f5d68e4c65455aff8bdbfc440a628251c64e0eea786e05af65fc699339 research/lean)" vepo check

Next seek a matching worst-case upper bound.
