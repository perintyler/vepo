# 228. Exact cut optimization and a boundary of pair recognition

20 December 2026 UTC. Round 16 Possibility SHA-256 48e947695e01865b4cf47f3090cc7525fdd966213a634144ddde898183636656, verified manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02. 

Possibility asks how to derive local factors without enumerating masks in long files. Map LF records injectively to CutModel.Records.Word letters. A Residual.Site reads one free Boolean index and chooses one of two words. Identical choices model fixed text. Concatenate selected words in file order and allow a decision index to recur. The target and file boundaries are fixed. Energy is unit insertion/deletion distance, source length plus target length less twice the longest common subsequence score, certified by Alignment.costLaw. All assignments of the free indices are allowed after equating copies.

Compare [Kolmogorov and Zabih, What Energy Functions Can Be Minimized via Graph Cuts?, §§4–6](https://www.robots.ox.ac.uk/~cvrg/trinity2005/kolmogorov_zabih_pami04.pdf#page=6) for pairwise regularity, ternary energies and the general necessary condition. The contribution here is a certified path from ordered sites to this interface. M216 obtains the exact mixed differences through synchronized LCS rows. M217 uses those differences to split independent parts. Here we test when the file can be compiled into pairwise terms and when switches or pins suffice. A switched cut uses one XOR mask, a graph with integer capacities and an additive constant. The cost at each original assignment must equal the minimum over the auxiliary bits. This does not require the caller to choose auxiliary bits.

The tests in PAIRWISE.md use the abstract file and network semantics. M217 checked native Vepo readback separately. There is no claim of native hunk extraction, native optimization, signal about timing or priority. Costs unknown.

## Machine checked

In PairwiseOptimize, switchTest characterizes success of network by Pairwise and Switchable. networkLaw proves equality after the returned coordinate flip for every auxiliary assignment. possible characterizes search with pins D by the original Pairwise condition and switchability after each assignment to D. result proves global optimality. bestPins guarantees existence of a smallest successful signed deletion set and a minimizer for recognized inputs. Minimum counts distinct vertices with a Nodup list, as defined in CutPacking. The first Sol audit lacked that definition. The subsequent branch audit checked it. This does not give minimum pinning for arbitrary nonquadratic costs.

The fresh Sol challenge supplied the cubic contrast. Using 0 and 1 as record names, take target 001 and render the complement of x, the complement of y, z, then 00. The cost is four minus twice xyz. PairwiseBeyond.beyond proves that the changing mixed difference excludes every pair representation yet gateNet realizes this cost. With the auxiliary off one pays four. With it on one pays two plus twice the number of false inputs. Three bits suffice, and any function of at most two bits fits one table. A draft direct reduction of the distance exceeded the six-second draft limit. Rewriting by fastLaw made all eight reductions small. No change to the cost definition.

The independent table and lattice control checked 42 network decisions and 126 pin outcomes including 90 global minimizers. Both auxiliary values were minimized on each of the eight cubic inputs. Sol audited the scope of the switches and the auxiliary quantification.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3612 from cfe70dcb6428732c914a3a738d6b480db1c7908404f97dab048a5ef499b6385d to b2b1d45076aa5a56589b14004780054d08be514987547d06ade7c2cb7d799c30. Sync and all 1529 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 1,287 modules and 5,208 named theorems. Overlapping counts include propext 4,961, Classical.choice 4,496 and Quot.sound 4,709. 242 axiom-free. Five controls passed from a fresh shared dependency build of 130 modules. Individual scripts can also be run independently from the Slot. PAIRWISE.md example returned false, true, false and some 3.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 16
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-fileoptimizer/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/pairwise_opt_control.py
    CHECK_CHANGED_FILES="$(vepo ls b2b1d45076aa5a56589b14004780054d08be514987547d06ade7c2cb7d799c30 research/lean)" vepo check

    python3.13 -B research/lean/pairwise_controls.py

Next test switching beyond pairwise tables.
