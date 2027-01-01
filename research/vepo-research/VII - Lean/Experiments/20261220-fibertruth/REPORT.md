# A single anchor suffices for tagged answers

20 December 2026 UTC. Release checked 19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Round 2 Computation 02a2fe72beb4f432550a2ae9d9cf0ec0c2c3bed49c84b962b3dd0b02a2cd93ee and Possibility 61178e220f228c799abec650b9448eebaca0ee7383213e8db50204841552e2ea.

Follow-up to Round 2 F05. Computation's allowed acquisitions may correlate with the state. A legal relation r on state X and schedule S describes the pairs whose response rows matter. Compare [Lenth (2015), p. 198](https://journal.r-project.org/articles/RJ-2015-016/RJ-2015-016.pdf) on estimability via row span. We use rational linear combinations, arbitrary domains, finite generating lists and exact homogeneous width. The question is whether restricting the rows can lower that width for any choice of tests at fixed masks. Neither a priority claim nor a claim about which pairs Vepo realizes. Costs unknown.

## Machine checked

Shared.Schedule.correlated in FiberCorrelated takes a nonempty ordered list of Boolean readiness masks on S. Each mask controls a finite nonempty list of Boolean tests on X. Each answer has one column for each of failure, ready false and ready true. Rank on legal pairs equals rank on all pairs for **every** choice of those tests iff

1. For each state, restriction to its legal schedules preserves the rank of the readiness masks.
2. If X is inhabited, at least one state preserves rank also for the mask list augmented by truth.

The second condition needs one state because the constant column shared across the groups has just one coefficient. Centering at that state removes it. Necessity is more subtle. With local preservation but no anchor, truth lies outside the mask span globally while at each fiber some mask combination equals one. States with the same set of legal mask patterns share this combination. There are finitely many such signatures. Gating the combinations by signature indicators gives an allowed column combination matching truth only on the legal pairs.

oneFamily in FiberSelectors proves that one fixed assignment suffices to decide universal preservation. Give each group the same list, one test per subset of the Boolean pattern cube, selecting states with exactly that set of legal patterns. The list may have 2^(2^m) entries for m masks. The definition uses classical existence and provides no efficient procedure for an arbitrary relation. maximalLaw in FiberMaximum, for inhabited X, characterizes the stronger requirement of always reaching the sum of local ranks plus one. This adds independence of the globally augmented masks.

## Controls and limits

Fresh Sol challenge and separate type audit. fiber_tag_control.py rebuilt the three indicators by exact fractions. Of 256 relations on two states and two bits, 55 passed using selectors of realized signatures. With fibers {10,01} and {10,11} on three schedules local ranks are full yet the constant costs one dimension globally and none on restriction. With one mask, fibers {0,1} and {1} retain rank three for the separating test despite only one anchor. An untyped Boolean binder in the draft Lean pattern evaluation failed elaboration and was annotated before saving.

A Sol suggestion used four states. I removed the fourth state and schedule 111. On six schedules, take fibers {100,010,001}, {110,010,001} and {110,101,011}. Each has mask rank three. The first mask's coefficients in the local representations of truth are 1, 0 and 1/2. One Boolean test plus a constant can provide only two values. All 512 singleton assignments indeed preserved rank. Giving group one the first and third state indicators and the other two groups just the third state indicator drops rank from eight to seven. This last finite obstruction is an exact executable check. The general theorems do not depend on the enumeration.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3530 from 49ea804d2ede3e34c873f33c8633f6817269f934d14209ea1b33aedd33a983eb to d928fd66593db316d066832822a320596bd937ec57bee8346d53c970a083b71b. Sync and all 1180 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 1,011 modules and 4,405 named theorems. Overlapping axiom counts propext 4178, Classical.choice 3805, Quot.sound 3978. 222 axiom-free. Both controls passed in shared logs.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-fibertruth/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/fiber_tag_control.py
    CHECK_CHANGED_FILES="$(vepo ls d928fd66593db316d066832822a320596bd937ec57bee8346d53c970a083b71b research/lean)" vepo check

Next quantify how much rank can be lost.
