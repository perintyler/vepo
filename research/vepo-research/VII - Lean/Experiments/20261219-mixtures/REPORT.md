# The arithmetic of equivalent history mixtures

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

## Checked claims

Take bounded substitutable old rows H and G in the Round 2 model. On each jointly reachable cell form the rational mean of their shortest costs with fixed nonnegative natural weights p,q of positive total. Above permits any natural output costs at least that mean and permits deletion. Both endpoints must have a finite entry wherever the output does, even at weight zero. The result concerns existence of equivalent rows. In particular the two reduced endpoint weights always work by restricting to the shared cells.

* Mixture.history characterizes an individual bounded result satisfying Above. It is substitutable iff visible reach is preserved and every cell used by a winning word remains present with shortest cost exactly the weighted mean.
* Mixture.existence and ceilLaw show that some equivalent result exists iff p+q divides every weighted numerator on those cells. The smallest allowed integral distances, rounding jointly reachable cells up, suffice. The formal ceiling relation admits all greater path lengths too. blendLaw computes its shortest distances directly from the endpoint tables.
* Mixture.characterization reduces the test for coprime weights to one divisor test. Compute D as the gcd of absolute gaps of the two shortest costs over the cells used by baseline winners. Then p+q must divide D. Repeated cells do not affect the test. D=0 for no gaps or all zero gaps, and every positive denominator divides zero.
* Mixture.share and commonLaw show that a bounded equivalent common worsening exists exactly when D=0. The pointwise maximum, treating absence as infinity, is a witness. Neither existence test promises an actual unit-edge DAG or a native rewrite.

The individual test needs only Above, common Bound, endpoint substitution and positive total weight. The executable gcd form additionally takes valid endpoint cost and reach tables, a Correct feasibility query and Listed baseline presentation. Listed covers common targets of every eligible word. Marking uses the previous verified active-input computation. It is unnecessary to know a witness word for every mixture.

## Reason and limits

Every surviving competitor is available in both endpoints. Weighted comparison against the same winning score preserves weak inequalities, with a strict gap for any competitor that would beat that label on a tie. For a winning word, upward slack is a sum of nonnegative changes. It can vanish only if each occurrence is tight. Conversely, tight cells realize the old answer. Divisibility of p·a+q·b by p+q is equivalent for reduced weights to divisibility of |a−b|. This explains why larger costs in a never-used cell, including fractional means there, need not disturb any answer.

Round 2 Algebra uses lexical minimum scores on repeated pure words, with Foundations' visible reach and raw, reduced and maximal observations under legal separated extensions. Compare [Ahuja and Orlin's inverse optimization](https://pubsonline.informs.org/doi/10.1287/opre.49.5.771.10607) for preserving a designated optimum under cost perturbations. Here the entire family of ranked optima and their attained totals is fixed, and the question is integral feasibility above a segment. The columns can be missing and the support is endogenous. No novelty claim.

## Counterexample and controls

MixTie uses the earlier checked Tie.identical tables. The top-ranked balanced column changes from (3,3) to (2,4), with rival profiles (1,5) and (5,1) and visible diagonals. Both answers on [3,4] give target zero at total six. The unit gap at a marked cell forbids every strictly interior rational mixture, even if the output may increase other entries without limit or drop them. A common equivalent worsening is impossible. Sol independently supplied the same obstruction with shifted profiles. A second Sol reviewed the hypotheses, endpoint convention and distinction between existence and acceptance of particular outputs. Costs unknown.

mix_control.py tests every pair of five balanced profiles (i,8−i), i from 2 to 6, and every reduced split through denominator eight. Direct lexical evaluation on the balanced pair, the gcd, the predicate and the verified full history decision agree on 575 trials. 175 pass and 400 fail. The disposable Vepo chain is reconstructed from stored parents. Raising a dominated older base by one gives a fractional midpoint on unused cells, which rounds up safely. Omitting it also passes. These are changes to the extracted tables only. No universal correspondence of Vepo code is inferred.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3280 from 9b6e0cf7b49fbda1da4cdea4f15d524fa9e725751fa76ddbaf01667342a7c5d6 to 635d57f69199e10da8527bfd5d4a0a88d55d36f56e229f555a45122be5ed2727. Sync and all 500 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 417 modules, 2,148 theorems. Dependencies overlap, propext 2,019, Classical.choice 1,826, Quot.sound 1,908, 127 axiom-free.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-mixtures/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/mix_control.py
    CHECK_CHANGED_FILES="$(vepo ls 635d57f69199e10da8527bfd5d4a0a88d55d36f56e229f555a45122be5ed2727 research/lean)" vepo check

Next classify shortest paths of single-cell edits through a history equivalence class.
