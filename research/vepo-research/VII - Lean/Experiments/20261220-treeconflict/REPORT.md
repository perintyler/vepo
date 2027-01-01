# 258. A Boolean function with incompatible depth and leaf optima

20 December 2026 UTC. Round 16 Possibility SHA-256 48e947695e01865b4cf47f3090cc7525fdd966213a634144ddde898183636656, verified manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02. 

Possibility asks how to derive local factors without enumerating masks in long files. Map LF records injectively to CutModel.Records.Word letters. A Residual.Site reads one free Boolean index and chooses one of two words. Identical choices model fixed text. Concatenate selected words in file order and allow a decision index to recur. The target and file boundaries are fixed. Energy is unit insertion/deletion distance, source length plus target length less twice the longest common subsequence score, certified by Alignment.costLaw. All assignments of the free indices are allowed after equating copies.

After the first cut attempt, a solver may specialize decisions and try again. PairwiseCost.Ready is the base class. A leaf needs a sum of integer tables of two original variables and a switched cut. M227–231 prove the executable criterion. The input is one such modeled file with arbitrary shared choices. For an engineer-facing account see ADAPTIVE.md.

Compare [Backdoors to Tractable Valued CSP, §3](https://arxiv.org/pdf/1612.05733#page=6) for strong backdoors and bounded branching, and [Kolmogorov and Zabih, §§4–6](https://www.robots.ox.ac.uk/~cvrg/trinity2005/kolmogorov_zabih_pami04.pdf#page=6) for the graph-cut criterion. The base class here tests the complete cost after pinning. Interactions across different sites may cancel. A single file may use an arbitrary number of choices. Compare [Samer and Szeider on backdoor trees](https://ac.tuwien.ac.at/files/pub/SamerSzeider08b.pdf) for counting leaves in SAT. Compare [Demirović et al., MurTree](https://arxiv.org/abs/2007.12652) for simultaneous depth and node constraints in optimal classification. A binary tree has one more leaf than internal nodes. Here classification of an entire table must be exact. Its joint budget region is transferred to semantic tests of switched pairwise residuals on a single ordered file. See GUARDS.md.

Finite checks below concern model data, including an explicit small alignment in M260. M242 separately exercised LF readback. No inference of file size optimality, timing, priority or native solver behavior. Fresh Sol challenge and independent Sol type audit cover M258–263. Costs unknown.

## Machine checked

The output on input x is bit x of 2010131199, indexing inputs by five bits with coordinate zero least significant. GuardConflict.conflict proves an iff for all upper budgets d,k. Either d≥4 and k≥12 or d≥5 and k≥11. GuardTable.upper checks two explicit plans. GuardLower.lower supplies the complementary inequalities. GuardScore uses a 32-bit active-row mask. Empty and constant regions score one. Exhausted depth at a mixed region costs 33, otherwise minimize summed child costs. GuardSample proves that projected samples agree after pinning. GuardActive keeps a list of possibly varying coordinates and GuardBound skips fixed ones. The invariant in sound only requires the score depth to bound the smaller of tree depth and remaining list length. This covers arbitrary repeated and irrelevant tests. Lean checked both numerical identities by kernel reduction.

Independent search in first.py found no conflict on all Boolean tables through four inputs. This is finite evidence alone for minimality. Random ternary trials on three and four inputs found none. A first seeded generator in second.py allocated a single entry for a constant subtable, causing an indexing error. seeded.py fixes its length. Depth-three random five-input trees gave no conflict. Depth four gave this witness at zero-based index 99. tree.py reconstructs both plans. The independent control repeats the exhaustive small check. The reviewer confirmed the five-input minimum is outside the theorem.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3624 from 75fa4ef8706f4bcbec0a8dc7c8f6d66e404836d65bdb037f427cce36ce7a4475 to cd3142a3be09cdba6f9dc9098adfdff101bcb6b5b0ca4f9fdbe1364f8fd1a44d. Sync and all 1662 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 1,376 modules and 5,545 named theorems. Overlapping counts include propext 5,293, Classical.choice 4,796 and Quot.sound 5,030. 247 axiom-free. All six controls passed a fresh 219-module dependency build. GUARDS.md returned [4,12,5,11], [12,11] and [true,true].

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 16
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-treeconflict/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/guard_table_control.py
    CHECK_CHANGED_FILES="$(vepo ls cd3142a3be09cdba6f9dc9098adfdff101bcb6b5b0ca4f9fdbe1364f8fd1a44d research/lean)" vepo check

    python3.13 -B research/lean/guard_controls.py

Next detect table variation with quadratic pairs.
