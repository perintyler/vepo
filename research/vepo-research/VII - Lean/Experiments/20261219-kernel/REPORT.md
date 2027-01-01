# Superexponential arity with unit edges and distance three

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

## Result

For n=2^k, k ≥ 1, let d=2n. There are two unit-edge DAG histories with d incomparable visible IDs, a common universe of 5d−1 vertex IDs and all represented path lengths at most three. The shortest distinguishing request has exactly

    V(n) = n^n + 1 + n + ... + n^(n−1)

operands, counting repetitions. Hence 2^(k n) ≤ V(n) < 2·2^(k n). This is a superexponential obstruction along the stated infinite sequence of d, with leading log₂ term (d/2)log₂ d. The edge count is quadratic in d. At d=32 even a 64-bit unsigned length is insufficient. These exact thresholds are for this family. They do not assert a global upper bound or an exponential decision cost.

KernelSharp.family, sharp, arity and raw certify the statements. Below V, every legal separated extension gives identical ordered maximal lists, raw winners and reduced winners on every visible or fresh request. At V an old request alone changes the raw ID. The obstruction survives extension tests of arbitrary size because the arity of each test is bounded. Equal scores at the boundary make lexical priority essential.

## Construction and proof map

KernelGraph starts from any m signed ternary equations A on d input counts. Use a center sink at distance two everywhere. For each equation make two later-ranked rivals with distances 2 plus and minus each coefficient. Every input has a private chain of two additional vertices. Connect its level zero, one or two directly to each sink to realize fees one, two or three. ranked and paths give a topological certificate and exact unit path semantics. KernelSinks.shallow proves the cap. A repeated single source chooses itself. Only sinks can be common to a mixed word. Omitting the center edges isolates the center and preserves every other route.

KernelLaw.kernel proves the center wins exactly on mixed nonnegative integer solutions. Every nonzero residual gives one strictly cheaper rival. All zero residuals give a tie won by the center. fullLaw lifts the resulting minimum length to the universal extension observations. This works with zero coordinates and arbitrary homogeneous ternary equations, even when the only feasible solutions use one source and cannot distinguish.

For the explicit family SignColumns.hadLaw starts at [1] and doubles the sign matrix H in blocks [H,H] above [−H,H]. It proves HᵀH=nI and that the last column is all ones. The 2n variables are x and y. KernelBlocks.block imposes

    y = Hx,
    (Hᵀy)_i = x_(i+1)   for 0 ≤ i < n−1.

These are 2n−1 ternary equations. IntSums and KernelBlocks.inverse justify exchange of sums. KernelVolume.shape forces x_(i+1)=n x_i. Orthogonality to the last column gives sum y=n x_(n−1). Thus lengthEq makes every solution length V(n) times its count x_0. Zero there forces the empty word, so the initial plan's strict positivity sink is unnecessary. KernelRequest.dominates shows each final power exceeds the sum of all lower powers. Hence with x_i=n^i every coordinate of Hx is positive. spell and prescribed construct an actual list with exactly those counts. KernelSharp.witness gives equality.

## Comparison and review

[Alon and Vũ, Anti-Hadamard matrices](https://web.math.princeton.edu/~nalon/PDFS/av1.pdf) establish inverse entries n^((1/2+o(1))n) in small-entry matrices and applications including large threshold weights. A fresh Sol independently derived the proposed inverse-column reduction. Adjoin the negative of a unit vector to an invertible binary matrix, flipping original columns so the selected inverse column becomes nonnegative. The integer kernel then forces a large multiplicity. The checked result uses a direct two-block orthogonal construction instead. It needs neither an imported existence theorem nor a primitivity hypothesis. A separate Sol inspected scope in three read-only commands, confirming the linear vertex and quadratic arc distinction. Inference costs unknown. The prior art establishes the broader large-weight phenomenon. No claim of priority for the matrix technique.

## Controls

KernelExamples runs the earlier verified feasibility algorithm on the projected sink table. It reports true with all four sources, false after removing one. It also computes counts (1,2,3,1) and the closed lengths for n=2,4,8,16,32. These evaluations are controls. No theorem depends on evaluated output.

kernel_control.py independently computes sign entries from row and column bits, checks graph distances and all sink scores at the large multiplicities, and tests one-letter perturbations. The exact lengths begin 7, 341, 19,173,961 and 19,676,527,011,956,855,057. It checks 1,111 count vectors for the smallest instance including a fresh fork. Other controls include doubled counts, priority reversal, a zero coordinate and a single-source solution.

kernel_fixture.py builds a disposable native four-input graph. It assigns sink roles in sorted order and checks their distance profiles against BFS of stored parents. Native ancestry outside those roles is present, including the shared Git base. After source alignment, BFS agreed on all 5,456 ordered words of lengths two through six. At counts (1,2,3,1), removing the special replaced it by the next-ranked rival at the same score 14. The reduced winner remained sink index 2 at seven. Both CLI compositions were clean with marker 1. This tests graph correspondence. The tool output alone does not expose the raw switch or prove Rust correctness.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3256 from 0bd206109775fd875a3e818ca832be2491e8c136dbf819cd7cb4d2a2101d7d6e to a4ee55ba865b2055703a93e784dc16b66e7816b4172735e353cc0423426f6aed. Sync and all 440 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-kernel/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/kernel_control.py
    python3.13 -B research/lean/kernel_fixture.py
    CHECK_CHANGED_FILES="$(vepo ls a4ee55ba865b2055703a93e784dc16b66e7816b4172735e353cc0423426f6aed research/lean)" vepo check

Next seek a checked matching leading exponent in the upper bound via integral determinants.
Pinned Lean 4.37.1 (6be762c4573d467cf3159beda61a8e74cc269a36), Std. Clean audit checked 1,868 theorems in 364 modules. 108 axiom free, others within propext, Classical.choice and Quot.sound.
