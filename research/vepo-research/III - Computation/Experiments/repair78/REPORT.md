# Repairing the shared branch pattern

Vepo reference be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb, same verified forks75 table, shared hypothetical toggles and 32-bit issue order as orbit77. Simulated alterations in the twelve-position template. No assumption that a future branch belongs to the recovered pattern without verification.

## Recovery and limit

Identify each index i with five binary coordinates. Fit assignments F(i)=b+Li by XOR over binary vectors. For each index direction the 16 disjoint parallel pairs vote with their assignment difference. Demand a strict majority. Verify rank five and vote for the offset by subtracting the proposed linear image. Verify the residual count on every row, accepting at most seven. This adapts classical first-order Reed–Muller [majority decoding](https://intra.ece.ucr.edu/~dumer/ieee-46-1-00maj.pdf) using whole assignment vectors as symbols.

Seven row errors leave at least nine true differences per direction and at least 25 true offset votes. Two distinct affine maps differ on at least sixteen rows since the solutions of their equality are empty or a proper affine subspace. Thus any accepted fit is uniquely nearest. This certifies closeness to the observed assignment array, with no inference about the actual edit history. At eight changes, modifying one direction by an outside vector gives two full-rank references differing on sixteen rows. Following each on half the disagreement set makes them equally near. Sol supplies a second case with eight changed positions spanning the full affine index space and meeting separate parallel pairs. A tie still occurs, even though no affine hyperplane contains the changed positions and hence no second nearest fit is possible. Both declined, as did a rank-deficient exact map and unrelated data. The radius and distinction between tie and ambiguity are Lean candidates.

## Compiled representation

Decompose each shared mask u as w+Lg with w in a fixed complementary subspace. Store 128 words indexed by w whose bit i is the observer at b+w+Li. The shared output for index i is at bit i XOR g of this word. Perform the five-direction permutation, then overwrite each exceptional index in its original location with a scalar answer on its actual assignment plus u. This always handles duplicate bases separately. When fitting declines, use the general bit-sliced evaluator.

The 128 words take 4096 logical bits against 131072 for one dense table of all 4096 output words. Also charge the routing basis, five rows of twelve physical and five index bits plus pivot locations, seven nonpivot positions, five 32-bit swap masks and up to seven pairs of five-bit index and twelve-bit absolute assignment. Offset is compiled into the payload. The full assignment column baseline needs only twelve 32-bit masks plus its circuit. Five direction checks and seven nonpivot gathers per query and 2.5 mean applied row reductions and swaps each precede any exceptions. The general bit-sliced computation uses 57 counted Boolean operations per query. An outlier-heavy or low-volume workload can erase the benefit.

## Tests and replay

Across each accepted family, 112 votes plus verification and 4096 scalar evaluations to compile. Original and one-error controls each had six distinct payload words. Dense mixed-direction bases produced 74. The original broken control had 300 errors without repair. A forced duplicate had 356, seven altered rows had 1676. All repaired and fallback outputs agreed with scalar expansion and the bit-sliced control for all 4096 shared masks. Individual overwrite work on the seven-row case adds 28672 scalar evaluations. The four declined cases paid discovery costs and still used fallback. No elapsed-time inference.

Python 3.13.12 with the frozen forks75 files. Run python3.13 -B test.py and compare to first.txt. Two identical passes with 800 votes, 1372160 scalar observer evaluations and 106496 query credits each. No native work. Next exploit the order of an update stream even when no geometric fit exists.
Evidence manifest SHA-256 972b592659030f8967ec1c5b803d81119f86a0830c0ad9fef663d278378a9662.
