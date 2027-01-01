# Executable exact optimization after pinning

19 December 2026. Round 16 Possibility SHA-256 48e947695e01865b4cf47f3090cc7525fdd966213a634144ddde898183636656, verified manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02.

## Machine checked

CutModel.optimize takes the quotient file list and a supplied list D of pins. It tests one restriction for representability. Failure occurs iff deleting D leaves an unbalanced interaction graph, by failure and the value independence proved in pinLaw. This is failure of the chosen representation. All unrestricted finite price instances still have an optimum.

On success every assignment to D gives a prepared network. Solve it, decode by XOR and restore the pins. BranchLaw compares this candidate with every original input having those pins. Choose takes a least candidate by the original summed cost, so different offsets between branches are harmless. Optimum proves global minimization over all input assignments. BranchesCount is 2^length(D) list entries even with repeated pins. OptimalPins proves existence of a smallest balancing list giving a successful optimum. The caller still supplies D. No algorithm for selecting a minimum list, all-minimizer representation or runtime bound is included in this result.

## Controls and review

cut_flow_control.py compares Lean output with brute force. All 4,096 simple directed unit networks on source, sink, one visible and one auxiliary vertex match minimum and attaining cut. The final residual price plus steps equals the original price at all four assignments per case. An ordered example forces a path through both intermediate nodes and needs the reverse of the middle arc to reach value two. A separate case adds parallel arcs, a loop, a zero weight and a larger capacity. Both check all costs after one augmentation as well. The optimizer agrees with exhaustive mask tests in 2,924 cases, with 2,371 successful outputs. All 729 signed four-variable patterns and signed asymmetric, loop and triangle controls use pin lists [], [0], [1,1], [0,1]. The last triangle solution costs eleven by direct LF-record distances. The two single-table controls use weights 0,1,2,8,32.

Sol challenged parallel occurrence handling and suggested the reversal control. Separate Sol review confirmed the optimum and failure scope but suggested that a single directed crossing of weight W forces W steps. The finite tests and Stress.weights disprove that example. The disagreement charge does force W steps under this compiler. A further independent Sol review checked these exact types and the binary-weight interpretation. No paid resource request, costs unknown. Correspondence is limited to the concrete LF-record objective and small synthetic networks. There is no claim about a native solver, compiler extraction or measured performance.

The residual labeling method is from [Ford and Fulkerson, A Simple Algorithm for Finding Maximal Network Flows](https://web.eecs.umich.edu/~pettie/matching/Ford-Fulkerson-hitchcock-problem-1957.pdf#page=3). The proof here specializes to integral unit augmentation with arc occurrences, conserving all cut values up to a common offset. It implements a decoder for the preceding file-price compilation. No novelty claim.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3410 from 5130ecda9abcab37c8c6ae3759a19fbba13daf67beb0735f5d74cae42f02e0c8 to 5ce585c2f1b63a93bea31cd1a380c21c9fbd5f61cbfd8ae16ce98f82b20c1e4b. Sync and all 877 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 748 modules, 3,386 theorems. Dependencies overlap, propext 3,197, Classical.choice 2,945, Quot.sound 3,057, 186 axiom-free.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 16
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-cutoptimum/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/cut_flow_control.py
    CHECK_CHANGED_FILES="$(vepo ls 5ce585c2f1b63a93bea31cd1a380c21c9fbd5f61cbfd8ae16ce98f82b20c1e4b research/lean)" vepo check

Next characterize optimal extensions without resolving.
