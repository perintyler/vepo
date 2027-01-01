# The exact worst-case number of pins

19 December 2026. Round 16 Possibility SHA-256 48e947695e01865b4cf47f3090cc7525fdd966213a634144ddde898183636656, verified manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02. Round 16 Computation SHA-256 4f3198a708ea654140cfadc7f2929ef50a991451c60f6c7114faa1987db65b6c.

## Machine checked

CutModel.Selector.sharp constructs for every k a list of two-bit integer files with minimum balancing deletion size exactly k and least Width exactly 2^(k+1). In the projection, one coherent demand of that size is impossible while every coherent request missing a coordinate extends. Short and distinguish show that tests with fewer entries agree with the zero objective, including on repeated and contradictory tests, yet some deterministic observation separates them. Its scan tests the forbidden pattern one coordinate at a time. The interface excludes the k selectors and the hidden bits. Different scopes of visibility can yield smaller witnesses. Incoherent demands can fail on two entries.

For each k-bit word take visible x,y and private a,b. Let d count selector mismatches with this word. The block costs

    x − 1 + a(1−x) − ay + b(1−x) + d(1+a−b).

Each mismatch term is a sum of two two-bit prices. At an unmatched block the minimum is zero, attained with a=0,b=1. At a match the minimum is −1 unless x=1 and y=0, when it is zero. At most one block can match. To complete an assignment avoiding the forbidden global pattern choose any good block and set the selectors to its word, use a=xy,b=0 there and use the unmatched choices elsewhere. The optimum is −1. The interface pattern x=1,y=0 in every block is impossible. Removing a coordinate permits completion. Pinning the selectors leaves nonpositive mixed differences. The width upper bound rules out any smaller balancing deletion.

Sol checked the original equivalent expression before adding d−1 per block, and suggested disjoint unbalanced cycles. The proof uses the upper bound for minimality. Separate Sol type review confirmed the complete and narrow hypotheses and that (3+2k)2^k explicit tables already appear. The exponential dependence on k concerns pin entries. It does not imply exponential cost in serialized input size.

## Tests and limits

selector_control.py exports all tables from Lean for k=0 through 4, up to 32 visible variables and 176 files. The full pattern produces all true answers under scan. Flipping each single coordinate and lifting through its own selector produces a price of −1 and one false answer. An independent parity propagation check validates deletion of the selectors and exhausts smaller deletions through k=3. Python exhausts the 1,060 fixed-selector visible assignments at k=0,1,2, minimizing the two local hidden bits per block directly. Each projection lacks exactly one pattern.

The original combined driver in attempt.py was interrupted before returning output. This saved bounded retry executes optimize at k=0,1. Suspected repeated evaluation of the parity state is investigated separately in cutcache. The independent assignment check at k=2 does not use that optimizer. Integer file tables are explicit inputs here. There is no implementation or Rust certification, runtime bound or restriction to the three-copy line family. Costs unknown.

Compare [Amenta’s Helly-type result](https://link.springer.com/content/pdf/10.1007/BF02711517.pdf) for boundedly many convex pieces of intersections. Our simple union argument counts obstruction witnesses over a fixed decomposition of Boolean assignments, with no convexity or disjointness premise. [Picard and Queyranne, Theorem 1](https://publications.polymtl.ca/5993/1/EP-R-79-15_Picard.pdf) gives the classical closure criterion for minimum cuts. Compare the majority characterization of bijunctive relations in [Gopalan et al.](https://arxiv.org/pdf/cs/0609072#page=3). We derive an observer for partial assignments on arbitrary interfaces after XOR recoding and auxiliary minimization. No novelty claim.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3418 from 28890fa4476cd567a4fa60f5c3b7f8f6c197273959e9e0fad33e6c80bbc3daa2 to ed9d192d5ec2a9d4548fc92ebb4e3789b88cf88f533e44ebe19b9280f4b5a7b7. Sync and all 901 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 770 modules, 3,473 theorems. Dependencies overlap, propext 3,277, Classical.choice 3,008, Quot.sound 3,129, 193 axiom-free.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 16
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-cutselector/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/selector_control.py
    CHECK_CHANGED_FILES="$(vepo ls ed9d192d5ec2a9d4548fc92ebb4e3789b88cf88f533e44ebe19b9280f4b5a7b7 research/lean)" vepo check

Next avoid repeated representative lookups in the optimizer.
