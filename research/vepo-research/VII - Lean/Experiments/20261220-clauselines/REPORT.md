# Compiling failed clauses into insertion and deletion costs

20 December 2026 UTC. Round 16 Possibility SHA-256 48e947695e01865b4cf47f3090cc7525fdd966213a634144ddde898183636656, verified manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02. 

Possibility asks how to derive local factors without enumerating masks in long files. Map LF records injectively to CutModel.Records.Word letters. A Residual.Site reads one free Boolean index and chooses one of two words. Identical choices model fixed text. Concatenate selected words in file order and allow a decision index to recur. The target and file boundaries are fixed. Energy is unit insertion/deletion distance, source length plus target length less twice the longest common subsequence score, certified by Alignment.costLaw. All assignments of the free indices are allowed after equating copies.

Compare [Bofill et al., Reformulation based MaxSAT robustness, §2](https://imae.udg.edu/~mbofill/Site/Miquel_Bofills_Home_Page_files/bofill-constraints13-2.pdf#page=4) on counting weighted clause violations, [Bringmann and Künnemann, Quadratic Conditional Lower Bounds for String Problems and Dynamic Time Warping](https://arxiv.org/pdf/1502.01063) on binary alignment gadgets and [Tiskin, Semi-local string comparison, chapter 4](https://arxiv.org/pdf/0707.3619#page=46) on LCS comparisons. Here the question is which integer tables can be represented exactly by one target and a sequence of single-decision binary menus, allowing a constant offset independent of the assignment. There is no size or time efficiency assumption. The earlier RecordUniversal result applies to quadratic sums over a prescribed family of files. Here arbitrary repeated decisions are permitted in one file. A one-letter realization means one distinct record type throughout. File lengths may vary. The native CLI readback in M217 tested LF content only. No claim about compiler-generated masks, repository restrictions, performance or priority. Costs unknown.

## Machine checked

Alternating.emit creates one optional a controlled by a signed literal. Repeated occurrences of an index use the same bit. A clause gets a separator b even when the clause is empty. board appends a final list of optional letters without separators. file puts each complementary literal there followed by an arbitrary list us. The original and complementary occurrences together contribute one a per original literal for every assignment. layout computes all runs, fixed gives the rendered length and charge gives the cost.

With m clauses and L occurrences this cost is L−m plus twice the number of failed clauses, plus the number of true literals in us. Each empty clause fails. With an empty formula the target is empty and only us contributes. A tautological clause always earns its extra match. A Sol challenge confirmed the complementary padding and a separate type audit checked these conventions. The control compared all 208 assignments and layouts against direct clause evaluation, record construction and prefix DP.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3608 from ab604cd3f14fe8a1a7bffc5705d4d781d0607cdb10599e62b2a9c8fd75328e93 to cfe70dcb6428732c914a3a738d6b480db1c7908404f97dab048a5ef499b6385d. Sync and all 1509 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 1,274 modules and 5,152 named theorems. Overlapping counts include propext 4,905, Classical.choice 4,450 and Quot.sound 4,659. 242 axiom-free. Seven controls passed from a fresh shared build of 117 modules. Individual scripts can also be run independently from the Slot.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 16
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-clauselines/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/clause_layout_control.py
    CHECK_CHANGED_FILES="$(vepo ls cfe70dcb6428732c914a3a738d6b480db1c7908404f97dab048a5ef499b6385d research/lean)" vepo check

    python3.13 -B research/lean/alphabet_controls.py

Next construct arbitrary truth tables at scale two.
