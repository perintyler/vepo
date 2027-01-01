# Indexed edits and one descriptor per applied span

Reference Vepo be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. Same C scope and corrected native [edit protocol](https://tree-sitter.github.io/tree-sitter/using-parsers/3-advanced-parsing.html) as span228. Implement the receiver of exact equal-length replacements. This is a trusted ordered private input stream without saved-pin authentication. Earlier Vepo service checks remain necessary.

## Receiver

Receive the first full document, then counts and descending disjoint nonempty byte replacements. Retain a mutable 1024-byte source, one prior native tree, and point summaries containing LF count and last absolute offset after an LF. At each edit query old start and end in the current line tree, update replaced bytes including the total invalid byte count, query new end and apply the edit. The root gives the point at full capacity. Smaller prefixes combine left siblings in reverse order from the cut. Use the first nonempty sibling's final LF to derive column. No unchanged prefix is scanned by this computation. Reset indexes when receiving a new full document. Stay current even when scanner caching is bypassed.

Each aligned origin stores one bit per dyadic height indicating a valid continuation descriptor. Update it whenever an intersecting ancestor is invalidated, a leaf is learned, or a compatible parent recomposed. A valid parent requires two valid children, hence every live bit at an origin implies all lower bits. All valid spans starting there share the same initial state. Mask away heights reaching the end of the available chunk, choose the highest remaining bit and compare its entry state once. A mismatch excludes every shorter recorded span at that start. A missing bitset needs no descriptor read. This inherits the explicit unresolved boundary lookahead and exact compatibility conditions in span228.

A replacement of b bytes in a preindexed document of length L costs O(b+(1+f) log L) for source and points with f LF-membership changes, plus O((1+b/8) log L) worst-case invalidation, before execution. A compatible warm continuing interval needs O(log L) applications with constant-time height lookup on a word RAM supporting leading-zero count. If scanner entry states change, missing work can again be linear. Sol called out that these bounds exclude parser tree edits, acquisition, issue discovery, diagnostic enumeration and output.

## Replay

Python 3.13.12, Apple clang 16.0.0 -O0, build.py SCRATCH/patch229-1 and test.py SCRATCH/patch229-1/probe refresh197-2/probe beside exact chunk227-2 and span228-2 binaries. 11580 parses, 2034866 generated visits. Same controls as span228 plus full capacity last-byte replacement, bypass, restoration and repeated input. Cross-executable parser/scanner tapes, first issue and exposed node positions matched the full-input arms. Fresh and edited exposed preorder and first issue agree on this panel.

| chain | full wire bytes | patch wire bytes | changed bytes | previous descriptor reads | masks | new descriptor reads |
|---|---:|---:|---:|---:|---:|---:|
| 992 fixed letters |32704|1521|34|1520|466|310|
| saved Vepo order |8320|2216|425|72|72|0|
| Gray |8320|1221|129|72|72|0|
| moving LF |3136|988|120|68|68|0|
| random names |11264|12719|9064|1217|1217|0|
| malformed |13860|18090|12212|2262|2171|306|

Wire counts include the initial source and local framing. The fixed-letter panel retains 1474 generated visits and has 930 point lookup iterations, zero LF updates and 362 height-bit writes after initialization. There are 310 successful applications. On malformed inputs there are 12790 LF update steps and 24270 point query steps. The extra point and height arrays take 8320 bytes, plus span and short-call tables, mutable source, scratch and parser. Initial registration costs an eligibility scan and full index build. The Python producer still reads full inputs, computes exact differences and audits controls. No claim of end-to-end sublinear work from unindexed files, or a runtime gain.

Next test selecting resets against patches, charging for lost edited-tree reuse and changed failure observations at every independent saved target.
Evidence manifest SHA-256 89b7be0573b2ddc36792b4d84f090fa00bdd2a3395cabfeb779268f94ee09220.
