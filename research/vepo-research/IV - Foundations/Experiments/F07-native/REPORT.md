# Equal scalar reads diverge after clean composition

Foundations F07, 2026-12-19. This independently replays the one-coordinate witness from released algebra.md (round one SHA-256 e8daf8f7a57c45d2faf32bcb3c00d4efa291cd566c3c820a53830f2b2299cb08) on the pinned CLI and tests the F05 mixed-difference prediction. No access to the Algebra candidate or its private evidence. [SafeMerge](https://arxiv.org/pdf/1802.06551) relates program behavior across a base, variants and candidate. This narrower test concerns when equality of current file measurements can substitute for future history-sensitive observations.

## Native result

Work from Git d6036f206787580a4b0f6d8548b43e1579589ecf. A and B independently append the same comment to vepo.toml. C forks A and restores the original text. Measure the difference in UTF-8 length from the original divided by the known append length, and check against native grep for the appended literal. Every observed text also had to equal the entire original or entire edited text. This two-state observer gave

| History | Read directly | Join C |
|---|---:|---:|
| A | 1 | 0 |
| B | 1 | 1 |

Left grouping gave 0, right grouping 1, flat A,B,C 1. All six compositions ran with conflict refusal. Both fast-forward ID equalities held. The four fresh temporary stores gave the same scalar table. The most complete receipt final.log records all full generated IDs and selected history output, including C continuing A and the recorded AB and BC compose messages. It also checks the nonexecutable bit and path on all nine pairs of named and immutable reads. The grep control required an absence exit of one and a positive exit of zero.

Under a history bit x selecting B and a continuation bit y selecting C, this exact table is 1−y+xy. Thus a linear measurement of bytes on the two allowed states acquires a second-order term when pulled back through composition. The zero, first and second singleton measurements would predict 0 at the joint point under an affine promise. Native observation is 1. Padding with one unused choice realizes the missed isolated target of F01 at n=3, d=r=1. The recommendation is to retain histories until the continuation is selected, or prove equality of the whole required residual. A passing syntax check or a common present byte string alone cannot justify the substitution.

## Scope and verification

One nonexecutable UTF-8 file on one baseline and one clean CLI. Neither arbitrary binary projection, all modes, atomic snapshots, native failure injection, universal merge laws nor the other candidate implementations were tested. CLI history output does not expose every internal planner step. Temporary refs were isolated and discarded. Receipts preserve generated IDs, which change on replay. No Git commit, primary edit, production change or remote action was needed.

Fresh Sol inspection of checked.py and its receipt identified the limitations of testing a literal through the same JSON content and of relying on a short build marker. The final replay added a separate grep operation, history read and full executable hash. The reviewer did not execute the fixture. Python 3.13.12, CLI 0.1.0 (2bb27f6, clean), SHA-256 b617c102c754cc0fbef32deb6acfd5fa5ad96a3eb0ccc7239f01d3f78b4c66a6. Source Slot vfr-1219-foundations 576b0422202e751e05e6706fedef85f3e2cd4a0bf59c0fbbbfffbd72b1d4dc4a. This test uses Git base objects via a read-only alternate in an isolated disposable store. 52 child commands in the final attempt including the Slot HEAD read. No random seed.

In the assigned Slot run

    D="$HOME/repos/vepo-research/IV - Foundations/Experiments/F07-native"
    (cd "$D" && shasum -a 256 -c EVIDENCE.sha256)
    python3.13 -B "$D/final.py"

Manifest SHA-256 a7c716c429b2b8a213c48228bdec12509bebfaec40367050fac123d93d19cda2. Inherited Delta configured check exit 101. Formatting and Clippy passed. 62+2+1+7+6 passed then 20 passed and three failed in capture_off_isolation. Two explicit nested sandbox denials and one missing file. Later tests unrun. No Rust edits. Direct proofs and Python checks separate. The separate G01-direct record covers later direct tests. Next test would interleave an explicitly controlled missing read in an isolated observer and keep unavailability separate from scalar zero.
