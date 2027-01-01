# One comment byte changes an earlier reported error

Reference Vepo be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb, spans63 report f5fe8d31a41c6d1b05f15f1ca6e7545aa6b71f0f97f1d81519561ef4ddcc54ed. Compare fresh parses of two exact Python byte literals using serial54, unmodified Tree-sitter 0.25.10 and Go 0.23.4, contiguous input without prior tree.

    b'package\nc f(){t: ,/*\n\n\n \n*/]:}'
    b'package\nc f(){t: ,/*\n\n\n\n\n*/]:}'

They differ at byte 23, a space versus LF followed by a fixed LF. Both have the first issue on line two, unexpected syntax. The first reports byte column ten at zero-based offset 17 (comma), the second column eight at offset 15 (colon). Both sites precede the comment. The interpreter inspected the four editable positions and refused both anchors with flag 32768 only, the guard for a potentially changing cost-gap threshold. Its baseline issues agreed. Across the five prefix-LF assignments, only all-four-LF changed the selected offset. This does not establish which intermediate decision caused the change or that count suffices on the entire cube. The witness refutes uniform translation even for a one-byte edit inside a reset-bounded block comment. This is syntax recovery in deliberately malformed code.

## Discovery

Seed 64261219 constructs 450 short malformed contexts with matched comment-width 80 and 6 extremes. The direct oracle converted every reported location back to a byte offset and compared message and issue presence as well. Across 900 pairs, 192 raw label changes and 117 differences in the normalized diagnostic outside the comment. Selected the first 80 differences and first 60 stable pairs for symbolic replay. All 160 differing endpoints were refused with no low lexical or point flags. These may include unsigned arithmetic as well as comparison refusals. Among stable endpoints 54 of 120 were admitted. No unguarded substitution. The sample is highly selected. No prevalence inference.

Starting with the first width-six example with only threshold flags, tested shorter widths, then greedy deletion of surrounding bytes with an adjacent count change strictly before the comment required to survive. This produced the witness above. It is not necessarily shortest. A single differing byte is minimal in edit count.

The pinned [version comparison and recovery](https://raw.githubusercontent.com/tree-sitter/tree-sitter/v0.25.10/lib/src/parser.c) use a score-gap times one plus the cheaper node count compared strictly with 1800. Recovery can also prune candidate summaries before trying their actions. Sol's CHALLENGE.md suggests the latter as a possible cause. A guard failure alone cannot decide causation. Next trace the earliest changed predicate and seek a piecewise certificate over LF count intervals.

## Replay

Python 3.13.12. Use D from serial54 and S from spans63. Run python3.13 -B search.py "$D" "$S" "$OUT" then python3.13 -B reduce.py "$D" "$S" "$OUT" with the same empty private output directory initially. Compare stdout to run.txt and reduced.txt, and pairs.txt and examples.txt. Twice identical. Combined per pass 1999 direct parses, 285 instrumented calls, 619231 direct messages and 63498 shadow lexer steps. Includes failed candidates and all five reduced controls, excludes elapsed costs. No new compilation or workspace check.
Evidence manifest SHA-256 60a469bf836d3c528a027558f2172c37ebaa30ef5d7bd2668b85cfc1b80a568e.
