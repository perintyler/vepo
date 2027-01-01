# Which extensions make rank loss worse?

20 December 2026 UTC. Release checked 19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Round 2 Computation 02a2fe72beb4f432550a2ae9d9cf0ec0c2c3bed49c84b962b3dd0b02a2cd93ee and Possibility 61178e220f228c799abec650b9448eebaca0ee7383213e8db50204841552e2ea.

Round 2 Foundations F05 and Computation. We quantify how much rational homogeneous width changes when only a subset of state and acquisition outcomes is possible. Compare the rank inequality for matroid perspectives in [Las Vergnas (1999), p. 977](https://www.numdam.org/article/AIF_1999__49_3_973_0.pdf#page=6). The increment inequality for column lists is standard. Here we use arbitrary span inclusion and characterize equality for joint schedule restrictions. No priority or Vepo behavior claim. Costs unknown.

## Machine checked

Shared.Schedule.Deficit.loss subtracts rational rank after pullback by h from original rank for a finite list of columns. The map is arbitrary and the source and target can be infinite or empty. In DeficitStep, adding one column increases loss by one exactly if the new column is independent of the old globally but in the old span after pullback. In DeficitGrow and DeficitLaw, grow, equality and gapLaw transfer this to any inclusion of spans and to predicate restrictions. Rank loss is monotone in the column span. It stays equal iff every function in the larger span vanishing on the sampled points already belongs to the smaller span.

A fresh Sol challenged the statement, then an independent Sol reviewed the types. Strict inclusions need not increase loss, even on a proper nonempty subset. On two points observe the first. The second point indicator alone and both indicators lose one dimension. deficit_control.py checks this and the step criterion with exact fractions over 4096 extensions of two binary columns on three points, all subsets. 1453 increase loss. Another 1003 increase full rank at unchanged loss. The script checks the Lean pullback values separately. No fixture mapping of arbitrary domains is assumed.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3536 from d928fd66593db316d066832822a320596bd937ec57bee8346d53c970a083b71b to d702a548091e122a6498a53d6d231b599c7b39ee33f5598ba071c666b7093939. Sync and all 1197 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 1,026 modules and 4,448 named theorems. Overlapping counts propext 4220, Classical.choice 3847, Quot.sound 4020. 223 axiom-free. Both controls passed in shared logs.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-deficit/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/deficit_control.py
    CHECK_CHANGED_FILES="$(vepo ls d702a548091e122a6498a53d6d231b599c7b39ee33f5598ba071c666b7093939 research/lean)" vepo check

Next compute the largest possible loss for fixed readiness masks.
