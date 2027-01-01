# Identical ordinary token spellings and different earlier diagnostics

Vepo reference be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb, serial54 fresh contiguous Go projection with no old tree. Consider an observer that sees the full ordinary Go token sequence, including spellings, inserted semicolon positions in token order, all line starts and total source length, but no horizontal spacing or other span information. This observation cannot determine the first Vepo syntax issue on malformed input.

## Witness

Build two byte strings with k = 2 and k = 3.

    a = b'package p\ntype t struct { for var : , {  '
    b = b'  ] y { := ) }'
    source = a + b' '*(k-1) + b'q' + b + b' '*(180-k) + b'\n\n'

Only the amounts of two already nonempty horizontal whitespace runs change. The first is before the isolated identifier q, the other between the last brace and newline. Each ordinary token spelling is identical by the [Go lexical rules](https://go.dev/ref/spec#Tokens), including the same neighbors at each line break. Both total length and line starts are identical. The first reports unexpected syntax at offset 34, line two column 25 on the colon. The second reports offset 30, line two column 21 on var. Both anchors are in the unchanged prefix strictly before either changed gap.

The simpler length-changing case uses a + q repeated k times + b + the same two LF, without compensating trailing space. Inserting the third q also moves the same earlier issue. This preserves token kinds and changes one spelling. In a third case, extending a run of q inside a multiline comment from 25 to 26 characters moves an earlier issue from offset 17 to 15.

These examples separate a specified abstraction from the native projection. They do not assert identical internal context-sensitive lexing on later recovery paths or isolate a single cause. The [pinned parser](https://raw.githubusercontent.com/tree-sitter/tree-sitter/v0.25.10/lib/src/parser.c) charges skipped byte distances during recovery. A token method retaining byte spans could observe the changed gaps. Sol's review explains why a stronger claim about internal lexical behavior would require more evidence. No assertion about clean transfer follows.

## Search and replay

Use frozen reversal64 contexts. Initial probes found an earlier normalized switch in four of 68 multiline-comment contexts, thirteen of 250 isolated-identifier contexts and two of 32 single-line block-comment contexts (named space in test.py). This is a selected search. Recheck neighboring widths and repeat the smaller example after the larger. Both clean controls remained clean. balance.py probes four selected contexts with same-line compensation. padding.py keeps the identifier and varies a neighboring horizontal gap. The b' ' flag selects the preceding gap in that script.

Python 3.13.12. With D from serial54 run python3.13 -B test.py "$D" and compare to first.txt. Then run balance.py and padding.py the same way for extra.txt and pad.txt. The first attempt to extract context literals split a parenthesis inside a byte string and failed before parsing, preserved as broken.py and broken.log. Two identical full passes after repair, each 2931 fresh calls, 1168823 logged messages, 80697 lexer starts and 383841 input bytes. No new build or timing. Next investigate a sufficient certificate for variable-width edits on clean paths.
Evidence manifest SHA-256 0ad3f7d1d95325dbafab3b684cbe2f8ac8deae8d58f65a7d9881df20f4d7545c.
