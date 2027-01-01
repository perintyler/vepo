# The automatic constant in a tagged extension

20 December 2026 UTC. Release checked 19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Round 2 Computation 02a2fe72beb4f432550a2ae9d9cf0ec0c2c3bed49c84b962b3dd0b02a2cd93ee and Possibility 61178e220f228c799abec650b9448eebaca0ee7383213e8db50204841552e2ea.

Round 2 Foundations F05 asks about linear decoding. Computation separates acquisition outcomes from successful reads. Here price is exact rational column rank over the full state × schedule product. Compare [Sidiropoulos and Bro (2000), Lemma 1](https://www.researchgate.net/profile/Rasmus-Bro/publication/239533454_On_the_Uniqueness_of_Multilinear_Decomposition_of_N-way_arrays/links/64535fd7809a53502148243f/On-the-Uniqueness-of-Multilinear-Decomposition-of-N-way-arrays.pdf) on columnwise tensor products. This follow-up asks for a uniform criterion for an extension to cost zero. No claim of priority, finite enumeration complexity or Rust behavior. Costs unknown.

## Machine checked

Shared.Schedule.taggedBoundary. Each old Boolean availability mask controls a nonempty list of Boolean tests. Each answer contributes three indicator columns for failure, ready false and ready true. Valid baselines have at least one group. For another such group, consider eligibility among fields, which begin with a constant mask supporting just constant local functions. The test for no increase in rank is whether eligible masks span the new mask. For nonempty X it works for every valid baseline assignment and every new group iff X has at most two elements or the nonzero old group masks are independent. Leave the automatic constant out of this independence check. An always-ready group still counts.

Centering at one state removes the intercept. A nonconstant new test then identifies the mask. Constant requests can use the intercept. The three-state obstruction in MaskTaggedLaw uses one Boolean test per old group and a single union test in the added group, sharpening the initial two-test proposal. For empty X every addition is free. Shared.Schedule.emptyBoundary says that the rule then holds uniformly iff the old mask list is empty or truth and the masks span every Boolean mask.

Sol challenged the scope and a fresh Sol checked the final statements. tag_boundary_control.py reconstructed one-hot matrices for 684 additions and found the predicted 39 combinations with discrepancies. Its draft mistakenly accepted an all-zero local shortcut for empty X, inherited from the general rational rule. An assertion failed. Corrected the eligibility test before saving and passed all 84 empty-state checks plus Lean outputs. These are mathematical controls only.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3525 from 257c071b03e0a38cc8fd604ac1c9b608900f6e5ceb32169b186275ffaff8f0ed to 49ea804d2ede3e34c873f33c8633f6817269f934d14209ea1b33aedd33a983eb. Sync and all 1168 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 1,001 modules, 4,374 theorems. Dependencies overlap, propext 4147, Classical.choice 3775, Quot.sound 3947, 222 axiom-free. All three controls ran in shared logs.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-tagboundary/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/tag_boundary_control.py
    CHECK_CHANGED_FILES="$(vepo ls 49ea804d2ede3e34c873f33c8633f6817269f934d14209ea1b33aedd33a983eb research/lean)" vepo check

Next test the full-product domain assumption on legal acquisition pairs.
