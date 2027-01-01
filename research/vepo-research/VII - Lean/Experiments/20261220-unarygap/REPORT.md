# A sharp offset and the smallest alphabet separation

20 December 2026 UTC. Round 16 Possibility SHA-256 48e947695e01865b4cf47f3090cc7525fdd966213a634144ddde898183636656, verified manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02. 

Possibility asks how to derive local factors without enumerating masks in long files. Map LF records injectively to CutModel.Records.Word letters. A Residual.Site reads one free Boolean index and chooses one of two words. Identical choices model fixed text. Concatenate selected words in file order and allow a decision index to recur. The target and file boundaries are fixed. Energy is unit insertion/deletion distance, source length plus target length less twice the longest common subsequence score, certified by Alignment.costLaw. All assignments of the free indices are allowed after equating copies.

Compare [Bofill et al., Reformulation based MaxSAT robustness, §2](https://imae.udg.edu/~mbofill/Site/Miquel_Bofills_Home_Page_files/bofill-constraints13-2.pdf#page=4) on counting weighted clause violations, [Bringmann and Künnemann, Quadratic Conditional Lower Bounds for String Problems and Dynamic Time Warping](https://arxiv.org/pdf/1502.01063) on binary alignment gadgets and [Tiskin, Semi-local string comparison, chapter 4](https://arxiv.org/pdf/0707.3619#page=46) on LCS comparisons. Here the question is which integer tables can be represented exactly by one target and a sequence of single-decision binary menus, allowing a constant offset independent of the assignment. There is no size or time efficiency assumption. The earlier RecordUniversal result applies to quadratic sums over a prescribed family of files. Here arbitrary repeated decisions are permitted in one file. A one-letter realization means one distinct record type throughout. File lengths may vary. The native CLI readback in M217 tested LF content only. No claim about compiler-generated masks, repository restrictions, performance or priority. Costs unknown.

## Machine checked

Unary.three uses the affine square identity. With three equal magnitudes u, the fourth is u or 3u. forced and hit prove that the table with three values −M and one M for M positive is realizable at exactly offset 2M. impossible excludes every offset for a table with three equal positive values and one zero. In separate the positive value is two. A target ab and two variable single records suffice. In false-before-true enumeration the four words are ba, aa, bb and ab up to the order of the middle two. The zero is placed at the all-true assignment. Reversing both input choices moves it to the all-false assignment. singleton proves that every function supported on one bit works up to a constant. This gives minimal decision count for separating the alphabets.

The fresh Sol challenge improved the original three-bit proposal to this two-bit example. A separate Sol audit reviewed the lower bound and offsets. noTriple retains the original doubled three-way conjunction obstruction via the certified unary test. M222 covers it at scale two applied to the conjunction. The draft had the opposite orientation for the two choices, detected by concrete reduction. A loop binder in the control needed a qualified Nat.testBit call. Nine sharpness and separation probes including zero matched. The example code in ALPHABET.md returned false, true, false and [6].

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3608 from ab604cd3f14fe8a1a7bffc5705d4d781d0607cdb10599e62b2a9c8fd75328e93 to cfe70dcb6428732c914a3a738d6b480db1c7908404f97dab048a5ef499b6385d. Sync and all 1509 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 1,274 modules and 5,152 named theorems. Overlapping counts include propext 4,905, Classical.choice 4,450 and Quot.sound 4,659. 242 axiom-free. Seven controls passed from a fresh shared build of 117 modules. Individual scripts can also be run independently from the Slot.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 16
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-unarygap/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/unary_gap_control.py
    CHECK_CHANGED_FILES="$(vepo ls cfe70dcb6428732c914a3a738d6b480db1c7908404f97dab048a5ef499b6385d research/lean)" vepo check

    python3.13 -B research/lean/alphabet_controls.py

Next recognize pairwise costs and connect them to the switched cut optimizer.
