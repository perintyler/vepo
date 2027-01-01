# When exact batch forecasts determine worst-case acquisition cost

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Round 16 Foundations SHA-256 552c1b2a0b794b2d839af7e0ce43fc42b2931e5555c1b725e524a4a128f5ffe1, manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02.

## Machine checked

Consider m indexed private states and a target output per state. Each value has multiplicity at most k. Round 16 Foundations conditions on a finite uniform population and samples with replacement. Occupancy.Batch.occupancy totals distinct target outputs over all ordered b-tuples of indices. For m>0 this equals m^b times D_b, the expected distinct count. We transfer that population model to the Round 2 depth-three private-state family. The meanings of the outputs are arbitrary. The acquisition cost is the minimum fixed list of legal separated Target.observe requests admitting a decoder after at most one visible whole-reply erasure. Zero is excluded from the private states.

For k≥4 on equal length lists agreeing at every b<k, Price.finalDraw proves equality of the costs iff the k-th forecasts agree. Thus an exact cost and the prefix together determine the whole histogram by tableLaw. Price.sharp proves existence of two Nat-valued tasks with such a common prefix but different feasible graph budgets iff m≥k·2^(k−2). This includes all larger sizes. For m=0 only the integer statement is interpreted. The claim concerns comparisons across targets, with separate query lists. It is silent about fewer forecasts below threshold.

Price.balance rewrites the frequency sum of floors of half-counts as a histogram linear functional. Price.stable includes the peak using support, so equal histograms have equal cost. Price.change applies this functional to the alternating binomial difference in the earlier occupancy theorem. Pair counts differ by 2^(k−2) times the signed difference in distinct counts, with the order reversed. The factor comes from 4 floor(i/2)=2i−1+(−1)^i. Any nonzero collision forces m≥3k, so skipping cannot beat the packing expression. A difference of at least four in pair count survives ceiling division by three. The previously proved cutoff constructs the two lists and tabulate realizes them as targets. For k=4, six doubletons and a quadruple versus four singletons and four triples give costs eight and ten at m=16.

[Wu and Yang](https://arxiv.org/abs/1504.01227) study moment matching for support estimation. [Function-correcting codes](https://arxiv.org/pdf/2102.03094) motivate imposing separation only between unequal outputs. This connects exact, finite occupancy information to a constrained worst-case cost. No approximation, sampling guarantee, native forecast API, novelty or computational hardness claim.

A fresh Sol derived the parity construction and flagged k=2,3. Its description of the k=2 prefix as empty omits the uninformative b=0,1 equations, which Lean retains. A different Sol confirmed scope, normalization and that the exact signed identity is about pair count. Costs unknown. The draft evaluator required explicit pair types and a qualified credit definition. forecastcost_control.py compared 2,685 profiles over 120 choices of size and bound. It exhausts partitions through m=18 and k=1 through 6, adding binomial examples at bounds 5 and 6 with zero to two padding labels. Native tests check disposable parent data and returned absence. The forecast and erasure experiments use synthetic inputs.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3335 from dd3052c5caa73e3257cf0203219908c2f9edc5db42214081bf7d61f33691da25 to b4fcf8d7a71fdf5df06e4fb48ae6d53489ec8a0e88a723b110d144499cab0090. Sync and all 660 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 553 modules, 2,695 theorems. Overlapping dependencies propext 2,554, Classical.choice 2,338, Quot.sound 2,430, 139 axiom-free. Forecastcost and smallforecast share a guarded revision, a fresh forecastcost_control.run and a clean replay.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 16
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-forecastcost/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/forecastcost_control.py
    CHECK_CHANGED_FILES="$(vepo ls b4fcf8d7a71fdf5df06e4fb48ae6d53489ec8a0e88a723b110d144499cab0090 research/lean)" vepo check

Next determine small multiplicity exceptions.
