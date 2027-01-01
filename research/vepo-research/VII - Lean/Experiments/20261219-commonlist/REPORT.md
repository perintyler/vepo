# Equal forecasts need not give a reusable list

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Round 16 Foundations SHA-256 552c1b2a0b794b2d839af7e0ce43fc42b2931e5555c1b725e524a4a128f5ffe1, manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02.

## Machine checked

Take the same depth-three guaranteed-change family and fixed lists with one visible loss. Given a nonconstant assignment F of outputs to private labels, consider a family containing every permutation of its assignments. A single list must work with an assignment-specific decoder. CommonList.listLaw proves that this is equivalent to identifying the private label itself. For any two distinct labels, some permutation assigns them different values. A single swap suffices if they currently agree. Conversely compose the identifier with the required output map. Thus the graph cost is ceiling(2m/3) for m≥2. This proof works for arbitrary oracles at the list-equivalence step, with Round 2 Target.observe supplying the numeric graph bound.

CommonList.invariant proves that every permutation preserves every Round 16 ordered replacement-draw occupancy total. Even granting the full forecast sequence, allDraws gives the same worst-case common list. CommonList.samePrice shows all compatible maps have the same individual cost by occupancy recovery. For the target marking only label one, separation proves every compatible map individually costs two requests at m≥2. Already at m=4 a shared list costs three, and the difference is unbounded. A constant target admits the empty list with assignment-specific decoders, including an empty private domain.

CommonList.uniform proves that requiring a single decoder as well is possible on the permutation orbit iff the target is constant on private labels. A fixed private label gives the same transcript even if a swap changes its desired answer. The positive direction concerns the orbit only. Different constant values can have identical forecasts. Compare [function-correcting codes](https://arxiv.org/pdf/2102.03094) and the earlier histogram result. This distinguishes a common request list from equality of the scalar optima.

A Sol challenger gave the balanced four-label counterexample and the identification argument. A second Sol checked decoder order and the constant caveat. Costs unknown. The first draft Python harness retained old cost rows after changing its parser, failing at one label. Updating the Lean evaluator to emit the two required costs resolved this. commonlist_control.py checked 1,157 multisets through m=5 under independently evaluated graph replies. Disposable native tests cover parent, lexical and absence data only. The guarantee, losses and access to the assignment are hypotheses.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3339 from b4fcf8d7a71fdf5df06e4fb48ae6d53489ec8a0e88a723b110d144499cab0090 to 2483b695a424a6dac6ffbe37912972b2d696652760332baea348a3b503d9b83c. Sync and all 672 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 563 modules, 2,729 theorems. Overlapping dependencies propext 2,587, Classical.choice 2,369, Quot.sound 2,461, 140 axiom-free. Uncertainty and commonlist share a guarded revision and clean replay. Controls used fresh temporary objects, uncertainty_control.run, compilation of CommonOrbit, CommonBudget, CommonDecoder and CommonSeparation in that order, then commonlist_control.run with build=False. Separate replay commands below.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 16
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-commonlist/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/commonlist_control.py
    CHECK_CHANGED_FILES="$(vepo ls 2483b695a424a6dac6ffbe37912972b2d696652760332baea348a3b503d9b83c research/lean)" vepo check

Next allow partial targets with different domains.
