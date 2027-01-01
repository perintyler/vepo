# The finite gain from splitting the last wave

Verified Round 5 Foundations, SHA-256 c91855c7f8a7c6e3fe8c9100025524caccf5beda070325a6e8bd20869311c2a7. Manifest 9361ab9b835b0856f76b96c882e8c365d9097faaa7ea4c76a73268512d2d6cf1.

## Checked result

In the disjoint block allocation model a two-wave schedule always retains at least ceil(5(N+1)/7) members when N≥3. The extra 5 in 7S≥5N+5 is sharp even for an optimal allocation. The three-slot vector (3,2,1) has N=6 and optimum 5. At N=2 even retaining everybody gives 14<15. The extra term strengthens the finite guarantee while leaving the asymptotic constant unchanged.

In namespace Waves, geom bounds each nonnegative integral block by 2 raised to the number of following slots. Zeros pad the list to the slot budget. sorted supplies decreasing order with ties. Allocation assigns i early and j late tests to a block, allowing at most its size and at most (2^i−1)2^r+2^j−1 members, where r is the global second width. Possible uses the entire slot budget. This is the capacity in Reduction to disjoint blocks. The interpretation requires a sequential witness, hereditary probes, unit value and at most one defective. Nonzero local early words leave r free bits after detection. On the clean branch only local late words other than zero can encode a new member.

In TwoWave.lean, twoWave checks existence. When all blocks have size at most two, devote the last slot to resolving an early positive or testing the last singleton. Otherwise split selects j with C=2^(b−j), C<largest≤2C. schedules realizes all three constructions from Proof of 5/7 and a fourth one. Keep width j−1, then divide the clean continuation between b−j tests on block j and a final test on block j+1. This can gain one when block j has room under C and the next block is nonempty. On (3,1,1) the original scores are 4,4,4 and the fourth gets 5. On (6,3,2,1) they are 9,9,9 and 10. margin proves the integral comparison. tailRefine uses sortedness in addition to the strict geometric tail bound. The recursion opt enumerates local budget splits. bound proves an upper bound for every allocation. equalityExample combines that upper bound by kernel evaluation and the existence theorem. General DP attainment and an infinite sharp family are outside this proof.

A Sol statement critic verified the small obstruction but suggested relying on the fourth allocation alone. Its loss can include all but one member of the next block. On (12,4,4,2,1) the four scores are 16,16,19,17 and 18 is required. The proposed shortcut fails. A fresh Sol type review confirmed the allocation scope and caveats. Draft elaboration needed explicit late width and separate min bounds. Costs unknown.

[Damaschke, Sheikh Muhammad and Wiener, §1](https://www.cse.chalmers.se/~ptr/gtstrj.pdf#page=1) use stages of parallel subset queries and consider strict testing including detection of excess faults. Here the single-fault promise is given, legal pools are restricted, and the comparison is of retained cardinalities at fixed budget. The finite improvement concerns the released allocation problem. No claim of priority. No machine proof yet of the reduction from arbitrary protocols, probe legality, optimal sequential sorting, weights or the matroid discussion. No native analogue assumed or tested for this bound.

## Replay and checks

Python waves.py enumerated 34,508 sorted legal vectors with 2 through 6 slots and sum at least 3. The original three miss the strengthened guarantee on 15. The four miss none. Compared their best to a direct budget DP through five slots and on improvements at six slots. The full clean audit compiled all 29 modules together and checked all 171 explicit named theorem declarations. Twenty were axiom-free. Counts overlap for propext (151), Classical.choice (124), Quot.sound (137). All 11 scripts passed including fresh disposable CLI controls for the earlier milestones. All six prior evidence manifests verified. Same pinned Lean 4.37.1 and Python 3.13, clean CLI and MCP 2bb27f6. Usage review found no recurring recorded failures. The check selected cargo fmt only, with the inherited host lockfile warning. No Rust tests.

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, base d6036f206787580a4b0f6d8548b43e1579589ecf. Parent 9f283591e285c5baab9a9c4be8ac13f3b5f2b6ba35d28d37db520a29a2510da3. Guarded op 3082 saved 3c3e912c584fe5c7d270cde4811e39f3d137b5f0c7fc97ab29cffcb715b0d986. Verified bytes, modes and full ID for all 45 paths. Run from the saved Slot.

    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 5
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-waves/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py --examples
    CHECK_CHANGED_FILES="$(vepo ls 3c3e912c584fe5c7d270cde4811e39f3d137b5f0c7fc97ab29cffcb715b0d986 research/lean)" vepo check

Next examine Round 6 Algebra. Which comparisons of binary ancestor colors survive a fresh append with two parents?
