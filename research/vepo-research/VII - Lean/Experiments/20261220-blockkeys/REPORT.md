# Testing one candidate class at a time

20 December 2026 UTC. Round 16 Foundations SHA-256 552c1b2a0b794b2d839af7e0ce43fc42b2931e5555c1b725e524a4a128f5ffe1, verified manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02.

Foundations ends with the cost of estimating D_(b+1)−D_b, where D_b is expected distinct output count in b independent uniform draws of balanced history positions with replacement. Compare [Mossel and Ohannessian, Definition 5 and Lemma 8](https://arxiv.org/pdf/1503.03613#page=5) on coupling distributions for relative estimation of random missing mass. The present target is deterministic expected missing mass at a specified horizon. The estimator can see exact multiplicities and occurrence identities. We use the released report's common transcript idea. No general priority or implementation claim. Costs unknown.

Compare [Asadi Kangarshahi and Guillén i Fàbregas (2023), Minimum probability of error of list M-ary hypothesis testing, §3](https://doi.org/10.1093/imaiai/iaad001) for average error when a response can select several hypotheses. Here the guarantee must hold on every candidate and the prior is not fixed. Acceptance is determined by the output. A list of hypotheses that accept an output need not range over all subsets.

Compare [Blackwell, Comparison of Experiments (1951), §4, Theorem 3](https://digicoll.lib.berkeley.edu/record/112749/files/math_s2_article-08.pdf#page=3) on preserving risks by reduction to normalized likelihoods. For common multiplicities, a sampled word has the same count among all candidates supporting it and each candidate denominator is fixed. Thus the support determines normalized likelihoods. We specialize to integral counts, finite random seeds and a Lean decision procedure.

For general count columns we test proportionality directly. Finite lists supply multiplicities. An empty list contributes zero in summed losses. A probabilistic reading requires a nonempty list and uniform occurrence sampling. Costs are in counts unless a different weighting is stated.

The deterministic part uses these verified releases. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Round 2 Computation 02a2fe72beb4f432550a2ae9d9cf0ec0c2c3bed49c84b962b3dd0b02a2cd93ee and Possibility 61178e220f228c799abec650b9448eebaca0ee7383213e8db50204841552e2ea. Round 2 Algebra supplies the scored history signature, Possibility supplies the complete key for shared decisions, Foundations supplies the row viewpoint and Computation supplies reuse under storage constraints. The statistical extension adds a second preservation requirement.

Compare the standard description of joins by transitive closure in [Avery, Moyen, Růžička and Simonsen, Chains, Antichains, and Complements in Infinite Partition Lattices, p. 5](https://www-lipn.univ-paris13.fr/~moyen/walgo/papers/AMRS-lattice.pdf#page=5). Here the partition family is constrained by exact reconstruction, a common finite uniform seed and preservation of tagged answers.

M208–213 fix a positive integer D. In Occupancy.Posterior.Combined, is lists candidate indices, obs lists report occurrences, and code gives the deterministic answers to preserve. A key is allowed when it refines code on pooled support and there is a single D-position uniform decoder per used key, preserving that key and exactly reproducing the report distribution in every population. Unused labels have no obligation. An empty observation row is vacuous. We count distinct occupied labels. No assumptions about native Vepo cache policy, runtime, encoded bytes or the cost of sampling. M205 tested marker readback and tagged processing separately. There is no corresponding native fixed-seed search here.

## Machine checked

isolate shows that keeping one whole equivalence class of an eligible key and splitting every other class into singletons is always valid. The kept conditional distribution is unchanged, and each singleton can repeat its only report D times. Equality of reports and codes is decidable for the executable blocks search. The edge theorem says two supported reports can share an eligible key exactly when some listed subset contains both. The key type may be arbitrary.

A test of two-element subsets alone is incomplete. With three equally frequent reports, constant code and D=3, merging the full triple works but splitting off one singleton makes the remaining pair impossible. refinementFails and pairsFail prove the counterexample. Empty and singleton subsets are harmless. Sol independently highlighted the opposite obstruction at D=2, where all pairs pass and the union fails. The separate type audit confirmed the support and positivity conditions across M208–210.

The control compared 125 complete subset lists against rational conditional shares, including unequal counts, zero rows and missing observations. The draft evaluation needed an explicit List Nat argument to resolve projections. The result applies to keys that preserve the decoded label. Allowing cross-label outputs changes seed costs as in M201.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3597 from 28e344d823e49d6424e83fce6513f7c2c4f25e22c7c3c96561045262e5a9afb4 to 6b9f774eaa2aab5bf10b0df4bd9e583fe76c23df1f383eb3a9b3ab26ad4bc972. Sync and all 1457 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 1,239 modules and 5,007 named theorems. Overlapping counts include propext 4,769, Classical.choice 4,337 and Quot.sound 4,540. 233 axiom-free. Six controls passed from a fresh shared dependency build. The combined pair_controls.py uses one tree. Individual scripts can also be run independently.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 16
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-blockkeys/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/joint_block_control.py
    CHECK_CHANGED_FILES="$(vepo ls 6b9f774eaa2aab5bf10b0df4bd9e583fe76c23df1f383eb3a9b3ab26ad4bc972 research/lean)" vepo check

    python3.13 -B research/lean/pair_controls.py

Next replace full partition enumeration by cuts.
