# Complete directed edit matrices for the variable-width guard

Reference Vepo be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. Synthetic pinned Go syntax projection. This is a finite challenge to rename82, with no claim of universal core correctness. [Tree-sitter advanced parsing](https://tree-sitter.github.io/tree-sitter/using-parsers/3-advanced-parsing.html) explains the edit and reparse contract. The [generated scanner](https://raw.githubusercontent.com/tree-sitter/tree-sitter-go/v0.23.4/src/parser.c) supplies the common step unit. We compare skipping projected parses with the minimum observed incoming cost of actually producing trees.

## Protocol

Each of 12 families contains 12 unique inputs. One fresh source tree per input. For each ordered pair of different inputs copy the fresh source tree and apply one prefix-then-suffix trimmed replacement, or right-to-left independently trimmed span replacements. Different literal keys fall back to the envelope in both modes. Reconstruct all bytes in Python. In C, earlier start and old end points are valid in the unchanged prefix after the edits on their right. New end appends just the target replacement to that start point, counting LF and columns. Parse the complete target from that edited tree. No missing edges. All 3168 edits-and-parses agree with the fresh direct projection, including the recovery family. Fresh monitor and edge visits agree on all 144 targets.

For each target take its cheapest measured correct incoming edge or fresh build. Summing gives a lower bound for schedules producing all trees using these edges with unlimited retention, as every target requires at least one such cost. It permits directed cycles and free availability of parents. For example two unit-cost edges in opposite directions and fresh costs of 100 yield 2 versus a realizable 101. As Sol noted, the bound does not apply to other scripts, history-dependent trees, different algorithms or projection-only competitors. Sequential means the same minimization restricted to the immediate predecessor or fresh, still using a fresh parent state for each measured edge. No credit for retained trees in a downstream task. All costs here are generated visits unless labeled.

|Family|Short witness or fresh fallback|Long witness or fresh fallback|Optimistic incoming|Previous or fresh|
|---|---:|---:|---:|---:|
|var|49|110|216|260|
|function|102|224|468|557|
|struct|77|199|468|532|
|two declarations|1296|1296|648|702|
|short declaration|2280|2280|1308|1389|
|const|60|121|336|381|
|array|56|117|216|267|
|64 fixed declarations|19824|19824|216|1850|
|different literals|710|710|290|325|
|width81|2043|2043|1083|1173|
|keyword prefix|398|398|158|178|
|repeated b|25|86|176|196|
|Total|26920|27408|5583|7810|

Fresh is 32187. On the six transferring families the short and long runs need 369 and 857 versus 1880 optimistic and 2193 predecessor. There are 66 distinct transferred targets per anchor policy. In each such family the residual after subtracting all tail widths is constant, respectively 48, 100, 75, 59, 55 and 24. All tails are observed exactly once under the full guard. Each extra ASCII tail character costs exactly one additional generated visit conditional on invariant non-tail visits. Sol's keyword examples fazz and forx fail admission and have residuals 26 and 27. The repeated b example tests ambiguous trim with a fixed tie rule.

## Limitation and decision

The fresh fallback loses heavily in aggregate. On the 64 fixed declarations the table guard bit 4 alone excludes all anchors. The optimistic comparison can avoid even the first full parse, while paying for that parse once still leaves a large opportunity relative to twelve. Next distinguish the component of that bit and retain the first tree on guard failure. The log counts, reuse events, descriptor counts and replacement bytes are additional columns in first.txt after call and visit counts, in order descriptors, replacement bytes, log messages and reuse events. Input scanning is material. Even the first family reads 408 bytes to save 167 generated visits against the optimistic comparison. If binding a byte costs at least 167/408 visits and all other costs are ignored there is no net win there. Tail-only supplied validation costs 168 bytes for that family. None of these counts measure wall time. Projection-only sharing cannot supply independent allocation failures or a tree.

## Replay

Compile the two rename82 controls as in its report. In a fresh empty temporary directory z83 use python3.13 -B build.py "$TMPDIR/z83" then python3.13 -B trial.py "$TMPDIR/z83/probe" "$TMPDIR/z82/probe" "$TMPDIR/oracle82". Tools and hashes in tools.txt. Deterministic literals. Both passes identical, each 3600 calls, 200092 counted generated visits (excludes serial54) and 456909 edge logger messages (includes fresh matrix roots). The full matrices are reproducible with per-family frame and result hashes. No native gate or paid work.
Evidence manifest SHA-256 82d3ff2bfb6f6cb57276627059dd2b1370ba7cce81180ce04f79d768f452986c.
