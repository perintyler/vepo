# When one fewer exact batch forecast loses information

19 December 2026. Verified Round 16 Foundations, One oracle call, XP histogram argument and occupancy definition. foundations.md SHA-256 552c1b2a0b794b2d839af7e0ce43fc42b2931e5555c1b725e524a4a128f5ffe1, manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02.

## Decision

Take a known population of T>0 equally likely indexed histories. Every output occurs at most k times. Let D_b be the expected number of distinct outputs in b independent draws with replacement. Write h_i for the number of outputs of multiplicity i. All the following results concern exact values.

* D_1 through D_k determine the entire positive-multiplicity histogram, and conversely. D_1 is always one. For k=1 the total already determines the histogram.
* With k≥2, D_1 through D_(k−1) suffice for every such population **iff T < k·2^(k−2)**. At and above the threshold, two populations agree through size k−1 and disagree at size k. This is a boundary for that initial sequence of forecasts, leaving open what other batch sizes suffice.
* Every ambiguity between histograms f and g is of the form f_i−g_i=(#outputs of g−#outputs of f)·(−1)^i·binom(k,i). Knowing the number of distinct outputs closes the gap.
* The sharp threshold persists with two distinct nonempty binary words per site, T sites and one common target length in the two instances. Each site has the one-bit word 0 and a single longer word. The length difference is shared across sites and chosen as part of the instance. It can be large. There is no claim for prescribed small length differences or fixed menus.

At k=3 and T=6 an example is the pair of multiplicity lists (2,2,2) and (3,1,1,1). They agree on D₂=5/3. At k=4 and T=16 compare (2,2,2,2,2,2,4) and (1,1,1,1,3,3,3,3). The k-th forecast distinguishes them. The released pair (3,3) versus (4,1,1) instead agrees just through size two. That pair obeys the bound four.

## Machine-checked proof

All sources use namespace Occupancy, with Batch and BinaryMenu subnamespaces. Forecast.forecast uses the integer numerator T^b D_b, summing h_i times T^b−(T−i)^b. Match includes the uninformative b=0 equation. Same ignores the zero bin and all entries beyond k. Theorems comparing populations require a common T. Forecast.center puts minus the distinct count at index zero. With this convention equality of numerator forecasts becomes vanishing of ordinary shifted moments of the centered difference.

Moments.injective eliminates the highest index by multiplying coefficients by n−i, reducing the needed degree by one. PascalRow uses the binomial implementation from the fixed-query library. OccupancyKernel.invisible proves cancellation for the alternating row through degree k−1 using its index-weighted derivative. kernel subtracts a multiple fixing the zero bin and applies injectivity to the remaining k entries. Forecast.recovery, ambiguity and withSize prove the information statements. This is an exact integer form of moment matching. [Wu and Yang](https://arxiv.org/abs/1504.01227) use moment matching and polynomial approximation to study support estimation from samples. Here the data are exact finite-batch expectations and the integer constraint supplies the first population that can collide. No priority claim.

MassFloor.floorMass bounds the sum of the two population sizes below by the absolute index-weighted binomial row sum k·2^(k−1) whenever the multiple is nonzero. FirstCollision.tight splits the row into its positive and negative parts, each with half that mass. Equal singleton padding realizes every larger population. firstCollision is the exact iff, using the Lean parameter k+2 for the multiplicity bound. This distinction matters for the exponent.

Draws.draws expands all ordered batches with multiplicity. CountKeys.occupancy sums the length of the earlier Cache.pack id list, identifying equal outputs. inclusion counts missed keys and interchanges two finite sums. Histogram.matchesDraws links this total to the forecast formula. tableLaw handles any common decidable label type. RealizeRow.realize constructs natural-number labeled lists by adding fresh keys with prescribed multiplicity. TableBoundary.cutoff thereby gives an existence equivalence for actual tables.

BalancedMenu.all lists every choice occurrence. run filters by exact length. MarkerCode.representation spells any finite list of natural labels in order, including duplicates. Bound both lists by W. At zero-based site i with label x, choose either 0 or a word with T−i+x zeros, a 1, then i+1+W−x zeros. Each long word has length T+W+2. Length 2T+W+1 forces exactly one long choice and puts the marker after T+x zeros. RenameKeys.transfer preserves occupancy under injective naming. MenuCutoff.precise proves the two-sided restricted threshold. No identification of different native encodings is assumed. This is a model of occurrence-labeled lists and binary concatenation.

## Tests and scope

Fresh Sol independently obtained the alternating ambiguity, sharp total and known-support refinement. Separate Sol audited the histogram theorem, population model and menu specialization. Costs unknown. occupancy_control.py checked 11,487 integer histograms with T from 1 through 22 and bounds 1 through 8. It tested constructed collisions at threshold and seven above for k=2 through 14, and directly enumerated every menu choice and every batch through k for the threshold cases k=2,3,4. Exact D₃ for the released pair is 7/4 versus 65/36. A rescaling control gives the same D₂ for two singleton keys versus two doubleton keys at different T. Unknown scale, nonuniform sampling, label-specific recovery, estimation guarantees and complexity reductions remain outside this proof. The key interpretation concerns distinct outputs in the sample, with no acquisition failures, bypasses or evictions. No native occupancy interface assumed.

## Replay

Slot 29, owner ~/repos/vepo, Git d6036f206787580a4b0f6d8548b43e1579589ecf, clean CLI/MCP 2bb27f6 at launch. Guarded vfr-1219-lean op 3176 from d06b9131082d877e8d448c103b0743eff196c74caf8fb4438528976f820042f8 to 3e731bbf386ebbb30e7cf90b6d32ba74b673ec0cca4fc99c1672e551e12974ac. 189 paths verified by mode, bytes and full revision. Scoped cargo fmt passed with inherited host lock advisory. No Rust tests selected.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 16
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-occupancy/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/occupancy_control.py
    CHECK_CHANGED_FILES="$(vepo ls 3e731bbf386ebbb30e7cf90b6d32ba74b673ec0cca4fc99c1672e551e12974ac research/lean)" vepo check

Lean 4.37.1 replay checked 151 modules and 848 named theorems. 76 axiom-free. Overlapping counts propext 771, Quot.sound 711, Classical.choice 662. Main results use these standard axioms. Next ask whether a single sufficiently large exact forecast can identify the entire histogram and how much precision that requires.
