# Small symbolic recovery scores, a real incremental baseline and a costly fallback

Reference Vepo be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb op3194. Same standalone C runtime, scope and conditional soundness requirements as cost58 b2dca38e56df2cd76d79142619fa35cf4ba38052838ea6fe06f0d28d00286718. This experiment reduces the representation cost and measures generated lexer steps across *all* controls. The admitted set is favorable. The overall fresh fallback strategy loses against both incremental baselines.

## Bit arithmetic

For 64 slots store two words per score encoding per-position multiplicities 0 through 3 of the skipped-line charge 30. Row differences require the subtracted support to be contained in the first. Addition uses parallel binary full adders, refusing carry out including 3+1. Let M(A,X) = 30 times the population of A's low plane restricted to X plus 60 times that of the high plane. On LF assignment x with baseline b, the predicted score is its concrete unsigned value plus M(A,x)−M(A,b). To compare A with B, translate both to the all-space intercept. Determine the word G where A's high bit exceeds B's, or high bits agree and A's low bit exceeds B's. Evaluate their difference on G for the maximum, and the complement for the minimum. Each coordinate maximizes independently. Equal coordinates contribute zero to the difference. This is an exact constant-word kernel under the multiplicity and support guards. It retains the dense guard against unsigned overflow, including threshold tests. The restriction can introduce additional refusals on other workloads.

The first executable failed before any parser call. It selected a signed set of flips then applied unsigned masses to it. On an originally LF site where only B has multiplicity one, removing LF *increases* A−B by 30. The failed code decreased it. The corrected intercept method passed the two-slot cross product of 1024 paired score and polarity cases, plus overflow, signed reversal of support, top bit and threshold controls. Sol independently checked the extrema and carry requirements. See the retained failures and amendments.

## Measurements

Each successful pass made 54 symbolic calls and 495 unmodified oracle calls, as in cost58. The same 33 passes were admitted, all 1221 comparisons matched. All shadow rows except layout sizes and all score operation totals matched dense cost58 bytewise. Measured heap subtree sizes 80 bytes original, 112 with point instrumentation, 632 dense and 136 with two word planes. Plane operations still pay additional masks and population counts. The dense and packed versions each made 9671 score operations excluding the separate kernel tests (5126 counted operations). The 64-slot cap remains. No end-to-end time or peak-memory claim.

The extra controls spent 1485 actual parser calls. Compare three methods with the same inputs, same alternating base and same diagnostic projection, one base call each. Fresh parses every vector. Star copies and edits the common old tree from the base. Chain copies and edits the immediate predecessor. Each edit uses the shortest covering single span, with start, old end and new end points in their corresponding documents, following the [Tree-sitter old-tree API](https://raw.githubusercontent.com/tree-sitter/tree-sitter/v0.25.10/lib/include/tree_sitter/api.h). Complete small cubes use a reflected Gray order XOR the initial mask, so every chain edit changes one byte. The 64-slot wide case is sampled and has no such promise. Star uses one edited span even when many separated bytes change. Each old-tree method also pays 477 tree copies and edits across 18 families and rescans prefixes for points. Every incremental label agreed with fresh here. That finite agreement does not establish a universally safe fallback for old trees.

Count main plus keyword generated lexer steps including terminal calls. The control C grammar uses passive step counting, the same generated source with a different observation function. The symbolic strategy uses the alternating run, charging all its work even on rejection. On refusal the reference result is available. Model the remaining calls using measured independent fresh costs. This avoids counting the base twice. Extra parser callbacks in control arms are counted separately. comparison.txt lists tag, requests, refusal flags, modeled steps, then fresh, star and chain vectors giving steps, messages, reuse-node events, edit-span bytes and issue differences.

| requests | symbolic with fresh fallback | fresh | star | chain |
|---|---:|---:|---:|---:|
| admitted families |1024|45337|16480|10720|
| all families |34972|79285|21517|12880|
| three comments, 64 vectors |140|8960|3902|1022|
| nonleading, 64 vectors |57|3648|1191|1191|
| deep refusal, 64 vectors |32512|32512|4270|1390|

The deep case alone outweighs all the admitted savings versus the chain. It is refused because two point operands have overlapping variable support. The next important question is whether this duplication is a real control dependency, a representational limit or a discarded computation. Preserve the failure and investigate the interior operations. Purely falling back to incremental parsing would first require proving the required diagnostic semantics or separately certifying those observations.

## Replay

Use Python 3.13.12 and Apple clang 16. Keep the sibling frozen evidence from serial54, shadow57 and cost58. Build D via ../serial54/build.sh. In a new private directory Z run python3.13 -B build.py "$Z". Use python3.13 -B ../shadow57/test.py "$Z/probe" "$D" "$Z" and compare stdout to run.txt and stderr to ops.txt. Run python3.13 -B baseline.py "$Z/plain" "$Z" and compare stdout to comparison.txt plus generated work.txt, shadow.txt and direct.txt. The signed repair rebuilt only the symbolic binary with kernel-only and reused the same plain binary. All six outputs matched on repeat. Two normal compiler calls, one failed compilation and one kernel repair. Initial generation failure and failed assertion preserved. No Cargo, performance run or workspace check.
Evidence manifest SHA-256 4ee87c143c7d63e23eb60e334f49d3a301a8c60e16b30ef01b08085765bcb2cd.
