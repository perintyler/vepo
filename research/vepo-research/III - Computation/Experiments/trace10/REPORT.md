# A complete rectangular certificate for a parser trace

For a deterministic adaptive machine over separately observed coordinates take one terminating reference run. At each reached query fix the coordinate and response function selected by the earlier responses. Start S(i) at the whole alphabet. Intersect it with the inverse image of each recorded response at coordinate i. Within any domain, the exact response trace has preimage equal to the product of S(i) intersected with that domain.

Necessity follows query by query. For sufficiency equal prefixes force the same next query or stop. Membership gives the identical next response even when a coordinate is revisited under a different partition. Induction gives the same stop and output assuming no other input dependence. The proof extends to batches of separate coordinate observations. A joint predicate need not factor. Compile the masks during execution with one word-sized intersection per read on a fixed small alphabet. A fresh version needs at most one membership check per position independent of repeats. Under trusted exhaustive changes only altered positions require checking. Producing such evidence costs additional work.

On a product domain every position excluding some feasible symbol must be observed for deterministic exact trace verification on the reference input. Changing just that symbol defeats a verifier skipping that position. Checking precisely those positions attains the lower bound. This counts coordinate probes, excluding word parallelism or authenticated extra information. For verdict alone, the verifier's probes on the reference must hit every feasible change support altering the verdict. Conversely equality on such a hitting set suffices with fallback on disagreement. Finding it and computing the verdict may be expensive. Equality of two binary digits has a nonrectangular accepting fiber. Both digits can change while retaining acceptance even though each is individually necessary to check on 00. INDEPENDENT.md is Sol's separate derivation and limit. The induction and hitting characterization are Lean candidates.

## Stressing the assumptions

At Vepo parent edee96e03d486ead2efa1ab3e5c03499b45fd672ef3b76bc83deb1a2413bb948, use disposable C sources from the locked tree-sitter 0.25.10 and tree-sitter-go 0.23.4 packages. The generated parser records each main and keyword step. The 602112-byte table comes from the lex9 finite observations. Mask storage is 16 bytes per input position plus initialization. Require NUL-free ASCII, fixed length and LF positions, default ranges, complete input and no interruption. Assume the reviewed lex9 core invariants, erasing raw error-leaf characters. Only the response trace and first syntax issue are covered. No Vepo binding in this experiment.

On twelve short anchors with 297 positions observed more than once, seed 20261219 generated 1536 simultaneous mask-respecting variants. Six were unchanged and 1484 had multiple edits. All 12574 substitutions together yielded zero differences in exact ordered state, offset, EOF and transition class events or projected diagnostics. No hashes used for equality. Two weakened certificates admitted single-byte edits excluded by intersection. Dropping keyword steps changed all 768 tested traces and 704 diagnostics. For example replacing package with Aackage can turn clean input into a line-one error. Keeping only the last step changed all 581 tested traces and 451 diagnostics. Replacing 8 by 1 in the 08 fixture makes it clean. These are targeted first alternatives, not population rates. The 2897 parses including anchors and weakened controls took 174067 main and 60951 keyword steps. Both runs reproduced exactly.

## Real incremental baseline

Each family has 64 distinct versions with 64 unaffected declarations. run.txt tuples count calls, main and keyword steps, shift log events including extras, reductions and reuse_node events. Full uses no prior tree. Fixed parses each distinct lex9 key. Incremental copies and edits the same initial tree using the shortest covering span before each reparse. Dynamic runs the initial full parse then uses full fallback on misses without promotion. Anchor work is charged in every arm using the same measured anchor where possible. No differences in projected issues.

|family|full calls|fixed calls|incremental main + keyword|dynamic main + keyword|dynamic calls|fresh probes|trusted probes|
|---|---:|---:|---:|---:|---:|---:|---:|
|G/H|64|1|1991 + 398|1424 + 335|1|68922|264|
|0/1 identifier|64|64|1991 + 398|1424 + 335|1|68922|264|
|decimal|64|64|1991 + 335|1424 + 335|1|68922|264|
|comment|64|64|2059 + 335|1429 + 335|1|69174|264|
|recovery|64|64|3153 + 404|1452 + 341|1|69678|264|
|octal|64|64|3962 + 335|92855 + 21440|64|68601|63|

Identifier full work was 91136 + 21440 lexer steps. Incremental cuts this sharply but still logged 4738 shifts and 4868 reductions versus 328 and 458 dynamically. All 64 recovery issues survived. Octal has 63 invalid versions and favors incremental strongly. Dynamic pays for recording the initial 1759 steps on the identifier fixture, constructing masks and checking candidates. Fresh scans can outweigh avoided work. The 63 covering spans total 264 positions per family, with early rejection on octal misses. Both edit-based approaches get those spans. Here they were discovered by comparing whole buffers. Span discovery, point calculation, tree copies, static normalization of 70016 to 70784 bytes per family, logging and table construction are real overhead outside the event counts. No total speedup inferred.

[Acar, Blelloch and Harper's Selective Memoization](https://www.cs.cmu.edu/~blelloch/papers/ABH03.pdf) records revealed dependencies in branches. [Tree-sitter incremental parsing](https://github.com/tree-sitter/tree-sitter/blob/master/docs/src/using-parsers/3-advanced-parsing.md) reuses edited trees. Here inverse images compact repeated partial observations into an exact fiber of one response trace. This elementary result and a projected diagnostic permit bypassing even the incremental entry point. The new evidence is the differential comparison and failing relaxations. No general novelty claim.

## Replay

Use a little-endian host with those Cargo sources and adjacent frozen lex9. Verify SHA256SUMS then evidence.sha with shasum -a 256 -c. Under local limits from the evidence directory run

    cmp generator.py ../lex9/classes.py
    python3.13 -B replay.py | diff - run.txt
    python3.13 -B stress.py | diff - stress.txt

No timings or rental work. Can the public parser interface derive a conservative mask without modifying the linked parser, with observation overhead charged against the incremental baseline?

Evidence manifest SHA-256 154cbc61e272c549ea1fead0a72c1cc85de94acb460d89710d28f28aa0f695d2.
