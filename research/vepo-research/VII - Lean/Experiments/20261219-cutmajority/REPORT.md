# Exact hypotheses for using only pairs

19 December 2026. Round 16 Possibility SHA-256 48e947695e01865b4cf47f3090cc7525fdd966213a634144ddde898183636656, verified manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02. Round 16 Computation SHA-256 4f3198a708ea654140cfadc7f2929ef50a991451c60f6c7114faa1987db65b6c.

## Machine checked

CutModel.Residue.shortLaw and fullLaw isolate the assumptions behind cutproject. A family is an arbitrary predicate on infinite Boolean sequences indexed by natural numbers. Small tests finite lists, including the empty list. Local tests arbitrary request predicates. Pairwise compatibility includes repeated coordinates. A witness always implies pair feasibility.

For finite requests, Small is equivalent to nonemptiness and Approx. Given any three family members, every finite observation of their coordinatewise majority must be realizable by some member. For unrestricted requests Local is equivalent to nonemptiness, actual ternary majority closure and Compact. Compact means a common witness exists whenever every finite subrequest has one. For necessity the empty request forces nonemptiness. Any pair of majority values has at least one common supporting input among the three. For sufficiency take witnesses omitting each of three entries in turn. Their majority satisfies the entire list. Approx suffices to replace it on the requested coordinates. Compact handles the infinite extension.

The initial finite-only conjecture shared by Sol incorrectly required actual majority closure. CutDense.fails adds two sequences, all true except at index zero or at index one respectively, to the eventually-false family. Every finite request compatible with some sequence can be realized. The majority of those two sequences and zero is missing. Infinite shows even the eventually-false family itself has actual majority closure and still fails Compact on the all-true request. The empty family separately shows why pair compatibility alone cannot settle empty input. A separate Sol type review confirmed the corrected domain split and counterexamples.

## Checks and limits

cut_key_control.py imports CutTrace and runs Lean queries on all 512 subsets of nine arcs with three visible variables, an auxiliary bit and two terminals. It compares 16,384 logs with exhaustive minimization, including contradictory, duplicate, auxiliary and fixed pin requests. The optimal mask projections agree with all pair tests. The triangle control uses independently computed record distances, with prices 15 at constant assignments and 11 otherwise. Exhaustion of all 256 families on three bits finds 165 with the pair property. The Python criterion matches nonempty majority closure in each case. It also reconstructs reachable logs of an executed Lean adaptive observer with a repeat from compatible pairs on those 165 families. No native Vepo optimization, byte pipeline, probabilities, timings or complexity guarantee. Costs unknown.

[Picard and Queyranne, Theorem 1](https://publications.polymtl.ca/5993/1/EP-R-79-15_Picard.pdf) gives the classical closure criterion for minimum cuts. Compare the majority characterization of bijunctive relations in [Gopalan et al.](https://arxiv.org/pdf/cs/0609072#page=3). We derive an observer for partial assignments on arbitrary interfaces after XOR recoding and auxiliary minimization. No novelty claim.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3414 from 5ce585c2f1b63a93bea31cd1a380c21c9fbd5f61cbfd8ae16ce98f82b20c1e4b to 28890fa4476cd567a4fa60f5c3b7f8f6c197273959e9e0fad33e6c80bbc3daa2. Sync and all 890 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 760 modules, 3,429 theorems. Dependencies overlap, propext 3,233, Classical.choice 2,970, Quot.sound 3,089, 193 axiom-free.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 16
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-cutmajority/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/cut_key_control.py
    CHECK_CHANGED_FILES="$(vepo ls 28890fa4476cd567a4fa60f5c3b7f8f6c197273959e9e0fad33e6c80bbc3daa2 research/lean)" vepo check

Next bound joint pin width for tied branches.
