# 231. Specialize a file before testing the residual

20 December 2026 UTC. Round 16 Possibility SHA-256 48e947695e01865b4cf47f3090cc7525fdd966213a634144ddde898183636656, verified manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02. 

Possibility asks how to derive local factors without enumerating masks in long files. Map LF records injectively to CutModel.Records.Word letters. A Residual.Site reads one free Boolean index and chooses one of two words. Identical choices model fixed text. Concatenate selected words in file order and allow a decision index to recur. The target and file boundaries are fixed. Energy is unit insertion/deletion distance, source length plus target length less twice the longest common subsequence score, certified by Alignment.costLaw. All assignments of the free indices are allowed after equating copies.

Compare [Kolmogorov and Zabih, What Energy Functions Can Be Minimized via Graph Cuts?, §§4–6](https://www.robots.ox.ac.uk/~cvrg/trinity2005/kolmogorov_zabih_pami04.pdf#page=6) for pairwise regularity, ternary energies and the general necessary condition. The contribution here is a certified path from ordered sites to this interface. M216 obtains the exact mixed differences through synchronized LCS rows. M217 uses those differences to split independent parts. Here we test when the file can be compiled into pairwise terms and when switches or pins suffice. A switched cut uses one XOR mask, a graph with integer capacities and an additive constant. The cost at each original assignment must equal the minimum over the auxiliary bits. This does not require the caller to choose auxiliary bits.

The tests in PAIRWISE.md use the abstract file and network semantics. M217 checked native Vepo readback separately. There is no claim of native hunk extraction, native optimization, signal about timing or priority. Costs unknown.

## Machine checked

In PairwiseFrozen, frozen replaces both outputs of every affected occurrence with its selected word. The index stays in the site list. frozenLaw proves equality of rendered words under force and energyLaw gives the corresponding residual identity. Ready means both Pairwise and Switchable. All f D requires Ready separately under every assignment to D. The executable enabled enumerates sufficient representatives even if D repeats a label.

solveFileLaw in PairwiseBranches characterizes success exactly by All. solveFileBest proves that restoring each branch assignment to its cut minimizer and taking the cheapest result gives a global minimum. allBits ensures eventual success by allowing the full list of site indices. This may enumerate the entire cube. Success places no restriction on the original energy, and failure belongs to this supplied list and this particular leaf test.

A fresh Sol challenge examined pinning and the adaptive extension. A separate Sol type audit checked success, global optimality and the scope of the earlier deletion result. Independent enumeration over 168 file and pin choices, including duplicate labels and empty sets, produced 148 minima. Of these, 28 were for initially nonpairwise costs. The conflicting-flip file of M230 achieved three. PAIRWISE.md records worked examples for engineers.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3612 from cfe70dcb6428732c914a3a738d6b480db1c7908404f97dab048a5ef499b6385d to b2b1d45076aa5a56589b14004780054d08be514987547d06ade7c2cb7d799c30. Sync and all 1529 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 1,287 modules and 5,208 named theorems. Overlapping counts include propext 4,961, Classical.choice 4,496 and Quot.sound 4,709. 242 axiom-free. Five controls passed from a fresh shared dependency build of 130 modules. Individual scripts can also be run independently from the Slot. PAIRWISE.md example returned false, true, false and some 3.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 16
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-filebranches/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/pairwise_branch_control.py
    CHECK_CHANGED_FILES="$(vepo ls b2b1d45076aa5a56589b14004780054d08be514987547d06ade7c2cb7d799c30 research/lean)" vepo check

    python3.13 -B research/lean/pairwise_controls.py

Next compare adaptive pin depth to fixed pin sets.
