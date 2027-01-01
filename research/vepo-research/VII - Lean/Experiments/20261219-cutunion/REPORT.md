# Small infeasibility witnesses across optimal branches

19 December 2026. Round 16 Possibility SHA-256 48e947695e01865b4cf47f3090cc7525fdd966213a634144ddde898183636656, verified manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02. Round 16 Computation SHA-256 4f3198a708ea654140cfadc7f2929ef50a991451c60f6c7114faa1987db65b6c.

## Machine checked

CutModel.Residue.bound gives Width 2^(k+1) for global minimizers of any finite list of two-bit integer prices when the signed aggregate interactions become balanced on deleting the supplied list of length k. Width counts a finite subrequest witnessing failure, for every failing request including contradictory and infinite ones. Fix k=0 for a single switched cut. Repeated deleted variables may overcount.

Residue.part restricts the original optima to each fixing. Some parts are empty, including any with a higher branch minimum. Any nonempty part is obtained by restoring the pins on optimal assignments to the residual objective. Free requests pull back and pinned ones must agree. Its failure has a witness of at most two entries by the single-cut theorem. For a union, concatenate a witness per part. This proves the upper bound with no need to compute the optimum branches in advance.

KeyWidth equates agreement on all lists of up to w pin entries over an interface with equality of reachable response logs across all terminating adaptive Boolean observers reading only that interface, when both families have Width w. A nonadaptive scan recovers feasibility of any list. For sufficiency a difference on a larger request would already show up on a bounded subrequest. Replaying an actual path then transfers its log. The comparison is existential, with no probability requirement.

Sol challenged the decomposition and a second Sol checked the distinction between witness size, full input size and query count. See cutselector for tightness.

## Tests and limits

selector_control.py exports all tables from Lean for k=0 through 4, up to 32 visible variables and 176 files. The full pattern produces all true answers under scan. Flipping each single coordinate and lifting through its own selector produces a price of −1 and one false answer. An independent parity propagation check validates deletion of the selectors and exhausts smaller deletions through k=3. Python exhausts the 1,060 fixed-selector visible assignments at k=0,1,2, minimizing the two local hidden bits per block directly. Each projection lacks exactly one pattern.

The original combined driver in attempt.py was interrupted before returning output. This saved bounded retry executes optimize at k=0,1. Suspected repeated evaluation of the parity state is investigated separately in cutcache. The independent assignment check at k=2 does not use that optimizer. Integer file tables are explicit inputs here. There is no implementation or Rust certification, runtime bound or restriction to the three-copy line family. Costs unknown.

Compare [Amenta’s Helly-type result](https://link.springer.com/content/pdf/10.1007/BF02711517.pdf) for boundedly many convex pieces of intersections. Our simple union argument counts obstruction witnesses over a fixed decomposition of Boolean assignments, with no convexity or disjointness premise. [Picard and Queyranne, Theorem 1](https://publications.polymtl.ca/5993/1/EP-R-79-15_Picard.pdf) gives the classical closure criterion for minimum cuts. Compare the majority characterization of bijunctive relations in [Gopalan et al.](https://arxiv.org/pdf/cs/0609072#page=3). We derive an observer for partial assignments on arbitrary interfaces after XOR recoding and auxiliary minimization. No novelty claim.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3418 from 28890fa4476cd567a4fa60f5c3b7f8f6c197273959e9e0fad33e6c80bbc3daa2 to ed9d192d5ec2a9d4548fc92ebb4e3789b88cf88f533e44ebe19b9280f4b5a7b7. Sync and all 901 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 770 modules, 3,473 theorems. Dependencies overlap, propext 3,277, Classical.choice 3,008, Quot.sound 3,129, 193 axiom-free.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 16
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-cutunion/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/selector_control.py
    CHECK_CHANGED_FILES="$(vepo ls ed9d192d5ec2a9d4548fc92ebb4e3789b88cf88f533e44ebe19b9280f4b5a7b7 research/lean)" vepo check

Next prove matching lower bound.
