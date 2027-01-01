# Reuse flags explain a parser class boundary

Vepo reference be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. Same standalone syntax diagnostic and strict fresh guards as term189. Table expansion over 1425 states and 95 terminals compares the complete ordered decoded action lists and raw metadata. Across all states terminals 86 through 89 (integer, float, imaginary and rune) have identical ordered actions, including production IDs, counts and shift attributes. The zero-entry predicate agrees. For integer versus imaginary the only 235 unequal entries differ in reusable status, false vs true. Whole decoded export digest acb8918781ff9d365fe1e4c82f7b1dce8028f937b009f6fd55fe2bf188e9d610.

The critical [consumer](https://raw.githubusercontent.com/tree-sitter/tree-sitter/v0.25.10/lib/src/parser.c) is ts_parser__can_reuse_first_leaf. Monitor its final flag read on every eligible numeric leaf, whether the cache test returns true or false. Reject on any such read, preserving all earlier clean and single-path restrictions. Require exact keyword returns. Under term189's assumptions, prior matching actions give related stack shapes and stored leaf states. Cache key tests, action count, symbol category, size and lex-mode comparisons agree. If the sole possibly differing bit would be read, both executions reach this point and the guard has already ruled out transfer. Otherwise the cache decisions agree by induction. Sol independently stressed that a fresh parser can reuse tokens and that successes alone would miss negative observations. This proof does not cover the edited-tree control.

## Tests

| family | explicit inputs | strict parses | relaxed parses | strict visits | relaxed visits | relaxed compiler transitions | edited chain visits |
|---|---:|---:|---:|---:|---:|---:|---:|
| saved192 negative source bytes |8|8|1|752|94|109|129|
| seven binary choices |128|128|1|23808|186|221|821|
| reversed five |32|32|1|4480|140|165|295|
| four kinds at four sites |256|16|1|1872|117|177|1797|
| integer or quoted string |16|16|16|1936|1936|2064|208|
| inside disputed expression |16|16|16|1824|1824|2184|224|

diff.py verifies the first family against the reconstructed saved192 bytes. This tests the observer after acquisition. Setup includes two complete table exports, exact binding and monitoring. In the eight-input case 94+109 exceeds 129 in an equal-price event model. The four-way case uses product order and binary cubes use reflected Gray order. The control changes exactly the different runs of the previous input. Every explicit answer matched unmodified serial54. Output traces, ordered actions and caches remain outside the user-facing verdict.

On the short expression a[123] versus a[10i] in a var declaration, both clean, 19 calls and 62 visits become 18 and 58. The numeric scan in mode 58 between two mode-zero scans disappears. Both versions perform two cache tests reaching the flag. Thus class action equality does not preserve even the scanner call count. The final flag-read guard fires alongside independent branch exclusions. A case with a[x](123) has an eligible numeric cache lookup without reaching that bit. No isolated positive savings from removing the other restrictions claimed.

Python 3.13.12. Same bind assumptions as term189. Use build.py "$T/a", then column.py, test.py and diff.py each with "$T/a". One cc -O0 build, 1841 comparison parser calls and 16 more directed probes. Next test an execution that deliberately refreshes eligible tokens and proves the skipped branches equivalent by comparing fresh and cached evidence.
Evidence manifest SHA-256 fd92a49ea1a4be6f37fe450d0e153b973d21d23aa4bceec6a9aaed46f836e739.
