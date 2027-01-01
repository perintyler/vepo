# Maximum loss under correlated acquisition

20 December 2026 UTC. Release checked 19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Round 2 Computation 02a2fe72beb4f432550a2ae9d9cf0ec0c2c3bed49c84b962b3dd0b02a2cd93ee and Possibility 61178e220f228c799abec650b9448eebaca0ee7383213e8db50204841552e2ea.

Round 2 Foundations F05 and Computation. We quantify how much rational homogeneous width changes when only a subset of state and acquisition outcomes is possible. Compare the rank inequality for matroid perspectives in [Las Vergnas (1999), p. 977](https://www.numdam.org/article/AIF_1999__49_3_973_0.pdf#page=6). The increment inequality for column lists is standard. Here we use arbitrary span inclusion and characterize equality for joint schedule restrictions. No priority or Vepo behavior claim. Costs unknown.

## Machine checked

Fix a duplicate-free enumeration of states X and a nonempty finite ordered list of Boolean masks on arbitrary schedules S. Each mask gets a finite nonempty list of Boolean tests and each test contributes indicators of failure, ready false and ready true. On a relation R let value be the sum over states x of mask ranks restricted to R_x, plus one if at least one fiber cannot express its own constant using the restricted masks. This counts the intercept at most once. Empty X, empty S, empty fibers, duplicates and inactive masks are covered.

In Shared.Schedule.Deficit, valueLaw and valueFull compute the rank of the column family comprising every state singleton times every mask, with truth. worstLaw says that the maximum possible full rank minus rank on R is bounded above by value on all pairs minus value on R. A test assignment attains equality precisely when it spans every function in this larger family’s span vanishing on R. realizeWorst gives a valid maximizer. For n states the same max(1,n−1) Boolean tests in each group suffice. Use all singleton indicators except one and recover the omitted one by subtraction, or use one constant if the tail is empty.

The budget is universally sharp. With a single Boolean availability bit, allow failures at every state but successes only at a chosen state. Both projections are onto. rareWorst gives maximum gap n−1 for nonempty X. two proves a lower bound of two on restricted width for any valid choice. sharp combines it with the full width bound to force at least max(1,n−1) tests. Any valid group needs one test even with zero states. Individual relations can require fewer tests than the universal budget.

Sol predicted the intercept rule independently. A separate Sol audit confirmed equality and sharpness, including that the width upper bound extends to invalid lists. maximum_loss_control.py checked 4096 assignments on all relations from two states to four schedules, finding 2008 maximizers. Summing augmented deficits separately overstates the maximum on 175 relations. The script checked 280 assignments below the claimed sharp budget through four states and Lean flag values. All these are mathematical controls.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3536 from d928fd66593db316d066832822a320596bd937ec57bee8346d53c970a083b71b to d702a548091e122a6498a53d6d231b599c7b39ee33f5598ba071c666b7093939. Sync and all 1197 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 1,026 modules and 4,448 named theorems. Overlapping counts propext 4220, Classical.choice 3847, Quot.sound 4020. 223 axiom-free. Both controls passed in shared logs.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-worst/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/maximum_loss_control.py
    CHECK_CHANGED_FILES="$(vepo ls d702a548091e122a6498a53d6d231b599c7b39ee33f5598ba071c666b7093939 research/lean)" vepo check

Next find the minimum number of additional pairs restoring full rank.
