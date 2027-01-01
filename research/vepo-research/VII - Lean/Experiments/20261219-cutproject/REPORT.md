# Pairs characterize optimal continuations and ordered observations

19 December 2026. Round 16 Possibility SHA-256 48e947695e01865b4cf47f3090cc7525fdd966213a634144ddde898183636656, verified manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02. Round 16 Computation SHA-256 4f3198a708ea654140cfadc7f2929ef50a991451c60f6c7114faa1987db65b6c.

## Machine checked

CutModel.Residue.cutKey compares arbitrary energies with exact switched cut representations. Each may use its own XOR mask, auxiliary nodes and offset. PairKey records which values two named variables can take together in some global minimizer. Include repeated coordinates, so unary requirements and contradictions are recorded. Equality on any interface is equivalent to agreement on the existence of a globally optimal extension for every request over that interface, even an infinite one. The table need only be finite on a finite interface. Each infeasible request induces a residual path between two forced endpoints, possibly fixed terminals. This reduces failure to at most two requested literals. ModelChart handles minimization over hidden variables.

TraceCut uses Trace.Observer from the earlier adaptive program with binary input, response and stable output. It equates the same pair agreement with equality of log sets for every deterministic terminating adaptive observer whose reads stay inside the interface on every input. To transfer a log, impose the observed run’s actual read values. A matching assignment replays all answers, reads and final output by Trace.replay, sameReads and verdict. Conversely two direct reads realize any pair test. This statement quantifies over the observer class. One particular observer can ignore a distinguishing pair. TraceKey needs just the finite pair extension property. The proof transfers the ordered response aspect of Round 16 Computation to optimal quotient masks. It does not implement their layered byte graph or compare probabilities.

CutPooled.failure disproves pooling across tied branches. The Round 16 line-cost triangle and a constant energy agree on every pair. For any two requested positions one can flip an unrequested position among the first three to escape a monochromatic triangle. All three false is impossible at the optimum of the triangle. Sol proposed different branch relations as a warning. The counterexample here uses one released quadratic objective. A fresh Sol type audit confirmed projection and the universal observer quantifier.

## Checks and limits

cut_key_control.py imports CutTrace and runs Lean queries on all 512 subsets of nine arcs with three visible variables, an auxiliary bit and two terminals. It compares 16,384 logs with exhaustive minimization, including contradictory, duplicate, auxiliary and fixed pin requests. The optimal mask projections agree with all pair tests. The triangle control uses independently computed record distances, with prices 15 at constant assignments and 11 otherwise. Exhaustion of all 256 families on three bits finds 165 with the pair property. The Python criterion matches nonempty majority closure in each case. It also reconstructs reachable logs of an executed Lean adaptive observer with a repeat from compatible pairs on those 165 families. No native Vepo optimization, byte pipeline, probabilities, timings or complexity guarantee. Costs unknown.

[Picard and Queyranne, Theorem 1](https://publications.polymtl.ca/5993/1/EP-R-79-15_Picard.pdf) gives the classical closure criterion for minimum cuts. Compare the majority characterization of bijunctive relations in [Gopalan et al.](https://arxiv.org/pdf/cs/0609072#page=3). We derive an observer for partial assignments on arbitrary interfaces after XOR recoding and auxiliary minimization. No novelty claim.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3414 from 5ce585c2f1b63a93bea31cd1a380c21c9fbd5f61cbfd8ae16ce98f82b20c1e4b to 28890fa4476cd567a4fa60f5c3b7f8f6c197273959e9e0fad33e6c80bbc3daa2. Sync and all 890 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 760 modules, 3,429 theorems. Dependencies overlap, propext 3,233, Classical.choice 2,970, Quot.sound 3,089, 193 axiom-free.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 16
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-cutproject/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/cut_key_control.py
    CHECK_CHANGED_FILES="$(vepo ls 28890fa4476cd567a4fa60f5c3b7f8f6c197273959e9e0fad33e6c80bbc3daa2 research/lean)" vepo check

Next isolate weakest majority requirements.
