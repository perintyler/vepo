# Sufficiency under repeated sampling

20 December 2026 UTC. Round 16 Foundations SHA-256 552c1b2a0b794b2d839af7e0ce43fc42b2931e5555c1b725e524a4a128f5ffe1, verified manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02.

Foundations ends with the cost of estimating D_(b+1)−D_b, where D_b is expected distinct output count in b independent uniform draws of balanced history positions with replacement. Compare [Mossel and Ohannessian, Definition 5 and Lemma 8](https://arxiv.org/pdf/1503.03613#page=5) on coupling distributions for relative estimation of random missing mass. The present target is deterministic expected missing mass at a specified horizon. The estimator can see exact multiplicities and occurrence identities. We use the released report's common transcript idea. No general priority or implementation claim. Costs unknown.

Compare [Asadi Kangarshahi and Guillén i Fàbregas (2023), Minimum probability of error of list M-ary hypothesis testing, §3](https://doi.org/10.1093/imaiai/iaad001) for average error when a response can select several hypotheses. Here the guarantee must hold on every candidate and the prior is not fixed. Acceptance is determined by the output. A list of hypotheses that accept an output need not range over all subsets.

Compare [Blackwell, Comparison of Experiments (1951), §4, Theorem 3](https://digicoll.lib.berkeley.edu/record/112749/files/math_s2_article-08.pdf#page=3) on preserving risks by reduction to normalized likelihoods. For common multiplicities, a sampled word has the same count among all candidates supporting it and each candidate denominator is fixed. Thus the support determines normalized likelihoods. We specialize to integral counts, finite random seeds and a Lean decision procedure.

For general count columns we test proportionality directly. Finite lists supply multiplicities. An empty list contributes zero in summed losses. A probabilistic reading requires a nonempty list and uniform occurrence sampling. Costs are in counts unless a different weighting is stated.

## Machine checked

Occupancy.Posterior.Restore.productLaw. Take n ordered independent draws with replacement from one candidate and apply the same key to each coordinate. Preservation of universal count risk for the sample is equivalent to zero draws or preservation for a single draw. M198 specifies the full comparison over multiset priors and integer losses. No positivity or common total size of the lists is needed for the count statement. A probability interpretation uses only positive volumes.

The tensor identity computes every word frequency, including zero when a required report is absent. Equal key tuples give coordinatewise vanishing minors, so multiplying the cross products gives the same condition on words. In reverse, repeated words force equality of nth powers and positive powers are injective. The proof does not apply to sampling without replacement.

Sol independently identified the repeated-key argument. Fresh type review confirmed the product hypothesis. product_key_control.py checked 486 decisions through two draws under constant and separating keys. 386 preserved risk. No claim about native acquisition independence.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3591 from 8fbacee05a36077bda19de246c3d358a31a419312e5c2023efa6a16fa20b261f to 28e344d823e49d6424e83fce6513f7c2c4f25e22c7c3c96561045262e5a9afb4. Sync and all 1434 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 1,223 modules and 4,954 named theorems. Overlapping counts include propext 4,718, Classical.choice 4,294 and Quot.sound 4,491. 231 axiom-free. Eleven controls passed from a fresh shared dependency build. The combined decision_controls.py uses one tree. Individual scripts can also be run independently.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 16
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-productkeys/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/product_key_control.py
    CHECK_CHANGED_FILES="$(vepo ls 28e344d823e49d6424e83fce6513f7c2c4f25e22c7c3c96561045262e5a9afb4 research/lean)" vepo check

    python3.13 -B research/lean/decision_controls.py

Next derive the exact repeated-sample seed cost.
