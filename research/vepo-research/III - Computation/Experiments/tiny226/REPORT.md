# A 4 KiB scanner cache composed with edited trees

Vepo reference be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. Same locked sources and restricted jump225 call interface. The [native edited-tree protocol](https://tree-sitter.github.io/tree-sitter/using-parsers/3-advanced-parsing.html) shifts ranges with input edits before reparsing. Here retain its full old-tree reuse and additionally share residual scanner effects across revisions. Offline replay on the frozen 64 saved Vepo edit payloads and adversarial controls. All versions still invoke the parser.

Store a stopped key of at most eight bytes, 16-bit entry state and six byte fields for length, start and mark distances, LF mask, success and symbol. The mask only includes consumed LF bytes. For offset k restrict it to bits strictly below k. Add its population to the incoming row. For a zero restricted mask add k to the column. Otherwise subtract the one-based position of the highest set bit from k. This applies independently to start, mark and current. Guard the zero case before count-leading-zeros. The core column cache after any consumed LF has exactly the resulting column. The same restrictions as jump225 exclude true EOF hits and the whole document is bypassed on NUL or non-ASCII.

For equal byte lengths, find maximal unequal runs and apply edits in descending order. The old document supplies the unchanged prefix up to the run at that step. Compute the new end point by advancing that old start through only the new run. This handles multiple simultaneous newline changes as Sol requested. The instrumented comparison checks all recorded scanner and parser events within each fresh or edited arm, plus a preorder sequence of exposed node symbols, child counts, missing and error flags and byte and point spans. Shadow hits check full Lexer representation. No cross-arm difference in those node sequences or projected first issues was observed in this panel.

| panel | fresh visits | fresh with cache | edited | edited with cache | edited hits | edited memcmp bytes | fill bytes |
|---|---:|---:|---:|---:|---:|---:|---:|
| saved order |21792|2802|12285|1518|4150|11889|1354|
| Gray order |21792|2802|9199|1273|3040|8962|1173|
| long changing names |10752|9051|8169|8106|63|63|38|
| LF changes |5696|1665|978|725|64|261|81|
| NUL or invalid UTF-8 |510|510|159|159|0|0|0|
| unrelated malformed |52708|38001|52698|37997|7096|22149|30205|

In Gray order 63 tree edits use 7938 byte comparisons and 19113 prefix or run point steps, apart from copies, node adjustments and tree handling. The cache performs 3390 eligible calls, 317 fills and 267 replacements, saving 4886 advances and 7926 generated visits. It reconstructs 8305 positions. A single-slot version only reduces visits to 9127. These savings are in remaining scanner work. Routing, LF handling, equality, copying, input validation and allocation still matter. In particular on long identifiers all 63 hits save zero advances. The smaller cache sacrifices 411 more fresh visits versus jump225 on the saved panel. It uses 256 entries of 16 bytes, a factor of 120 less table space. No timing or total-work claim.

Python 3.13.12, Apple clang 16.0.0 -O0, build.py SCRATCH then test.py SCRATCH/probe refresh197-2/probe as jump225. 3568 document parses and 690875 generated visits across controls, full shadows and replay. Next test internal fixed-length transitions to reuse strict subranges of changing tokens.
Evidence manifest SHA-256 922f56dbaf9916b1890d7835b5ed8b4375f825910c9f8e3f46f3b68db35c03c9.
