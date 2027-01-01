# A sharp greedy lower bound for observation groups

20 December 2026 UTC. Release checked 19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Round 2 Computation 02a2fe72beb4f432550a2ae9d9cf0ec0c2c3bed49c84b962b3dd0b02a2cd93ee and Possibility 61178e220f228c799abec650b9448eebaca0ee7383213e8db50204841552e2ea.

Round 2 Foundations F05 on linear decoding and Computation on separate acquisitions. [Edmonds (1971), sections 7–12](https://deltadbu.github.io/UCAS_algorithm_course/Lectures/Edmonds1971.pdf) gives greedy maximization over independent columns. Compare [Sidiropoulos and Bro (2000), Lemma 1](https://www.researchgate.net/profile/Rasmus-Bro/publication/239533454_On_the_Uniqueness_of_Multilinear_Decomposition_of_N-way_arrays/links/64535fd7809a53502148243f/On-the-Uniqueness-of-Multilinear-Decomposition-of-N-way-arrays.pdf) on columnwise tensor products. Here the schedule columns repeat across the tests of a group. We determine the minimum possible packed dimension from only the masks and local ranks. The proof of greedy optimality itself uses simultaneous realization of a nested family of tests. No priority claim, runtime estimate or native behavior inferred. Costs unknown.

## Machine checked

Give each mask weight equal to the rank of its local feature list. Shared.Schedule.greedy sorts by this weight and scans from high to low, accepting a mask exactly when it is outside the span of all previously accepted masks. Certifies shows every original mask lies in the span of selected masks at least as heavy. Maximal proves the sum of selected weights is maximum over all independent selections. Greedy and rank are mathematical definitions using classical choice, with no executable span decision procedure assumed.

Every realization has at least that width, by the independent packed subfamily. Tight tests whether more dimensions are needed. ExactNested proves equality if greater or equal weight always implies local span containment. Realize constructs such a family on the same domain by using a suffix of the same pooled basis for each local rank. Every other independent selection must fit in its dimension, proving maximality.

For actual tagged groups the fields include the leading constant and the availability masks, with truth included in each local rank. TaggedMinimum applies even if the competitor has a different state domain, provided its groups are valid and its fields dominate each original field by the same mask with at least as high a local rank. Matching here requires only membership. BooleanMinimum proves attainability on the original nonempty state domain with valid groups. Keep group order, masks, local ranks and the exact number of tests per group. Build a shared independent stock ending in truth from old Boolean tests. Give each group of rank r the final r−1 stock tests before truth, padding to its original size with constant true. Tests may move between groups. Actual test identities and outputs can change. This is a lower bound from partial information.

## Controls

The challenger derived a sum of layer ranks and an alternative construction with point indicators. The fresh auditor distinguished the general relabeling from the stronger Boolean realization and checked the domination hypothesis. schedule_minimum_control.py compares greedy, exhaustive independent sets, layer sums, eligibility and direct exact ranks in 1,024 layouts. The original width strictly exceeded the minimum in 14 cases. All size-preserving Boolean replacements attained it. Equal nonconstant masks with the same local rank two can carry different point indicators and need four total coordinates including global truth, above the greedy three. A draft Lean refill example needed an explicit function argument type before execution. Controls rerun.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3519 from ed55d60f6e958efeaa4e53e552cc2b83fb39d030581fc1041823106ffea565f9 to 257c071b03e0a38cc8fd604ac1c9b608900f6e5ceb32169b186275ffaff8f0ed. Sync and all 1152 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 990 modules, 4,337 theorems. Dependencies overlap, propext 4,110, Classical.choice 3,738, Quot.sound 3,910, 222 axiom-free. Both controls ran in the shared log.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-schedulegreedy/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/schedule_minimum_control.py
    CHECK_CHANGED_FILES="$(vepo ls 257c071b03e0a38cc8fd604ac1c9b608900f6e5ceb32169b186275ffaff8f0ed research/lean)" vepo check

Next document replay routes and test the scope of the schedule criterion.
