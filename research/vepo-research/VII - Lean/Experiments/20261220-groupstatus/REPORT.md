# When coupled availability saves rational features

20 December 2026 UTC. Release checked 19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Round 2 Computation 02a2fe72beb4f432550a2ae9d9cf0ec0c2c3bed49c84b962b3dd0b02a2cd93ee and Possibility 61178e220f228c799abec650b9448eebaca0ee7383213e8db50204841552e2ea.

Round 2 Foundations F05 on linear decoders and failed acquisition, Computation on separate acquisition per request. [Sidiropoulos and Bro (2000), Lemma 1](https://www.researchgate.net/profile/Rasmus-Bro/publication/239533454_On_the_Uniqueness_of_Multilinear_Decomposition_of_N-way_arrays/links/64535fd7809a53502148243f/On-the-Uniqueness-of-Multilinear-Decomposition-of-N-way-arrays.pdf) treat independence bounds for columnwise tensor products. Our specialization allows a whole local span per repeated schedule indicator. It gives an exact equality test using a shared constant in each span. No novelty or native implementation claim. Costs unknown.

## Machine checked

Shared.Schedule.rank is the length of a basis. Price proves this equals the minimum number of arbitrary rational features linearly decoding every listed column, with no free intercept. X and S need not be finite. Each packed block uses one rational function on S multiplying each local feature on X, over the **entire product**. Ceiling bounds rank by the sum of the local ranks. With X nonempty and each local span containing one, exactRank proves equality iff the mask functions are linearly independent. Compress each block separately. Evaluate a dependence at fixed x to isolate the coefficient attached to each independent mask. Conversely every mask dependence lifts using local constants. The exchange lemma and basis construction use only finite feature lists and bundled Std.

Groups model a Boolean availability function on S and a nonempty list of Boolean requests on X. For at least one group, taggedLaw and saving characterize the exact condition for spending fewer than one plus the sum of the local ranks. Each local rank includes truth. Output columns are the three indicators for failed, ready false and ready true, for each request. These span the global constant, availability per group, and the products of successful test with availability. Full cost holds exactly when the constant and the availability functions are independent. A strict saving is possible exactly on dependence. The theorem does not quantify its size. S may be empty, which gives zero output rank. Empty request groups would hide their own masks. Binary availability represents one failure label only. No independence in probability, timing claim or cache-size interpretation.

## Checks

The Sol challenge independently supplied the augmented mask criterion, including the example 00,10,11 with correlated but affinely spanning masks. A fresh Sol type audit confirmed the unital, nonempty and product assumptions. schedule_control.py uses exact fractions on every subset of masks for one to three groups under four fixed test layouts. Of 1,104 cases, 476 had a strict saving, exactly on dependence. Repeated or constant tests are allowed. The four elementary flag cases agree with Lean evaluation. In the joint table with all masks independent the rank is eight. Restricting them all to coincide leaves five. Treating that schedule as a single group recovers five directly.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3514 from 31f2311f699c61b04bf0f1f48cda6cb713b558873bed69e98ee5783987cbfb16 to ed55d60f6e958efeaa4e53e552cc2b83fb39d030581fc1041823106ffea565f9. Sync and all 1140 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 980 modules, 4,297 theorems. Dependencies overlap, propext 4,070, Classical.choice 3,699, Quot.sound 3,871, 222 axiom-free. Both controls ran in the shared log.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-groupstatus/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/schedule_control.py
    CHECK_CHANGED_FILES="$(vepo ls ed55d60f6e958efeaa4e53e552cc2b83fb39d030581fc1041823106ffea565f9 research/lean)" vepo check

Next apply the criterion to the joint history and literal fixture.
