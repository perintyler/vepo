# Bulk scanner effect replay inside independent Go parses

Reference Vepo be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. Disposable C experiment with frozen leaf215 saved input bytes and the locked refresh197 sources. Each request still parses fresh. No verdict projection, symbol folding across inputs or installed changes. [Reps](https://research.cs.wisc.edu/wpis/papers/toplas98b.pdf) tabulates work within maximal-munch scanning. Here memoize a completed generated Go scanner call, including mutable effects of the Tree-sitter lexer, and replay it across source positions and distinct parser instances.

## Exact jump on a restricted input interface

Tree-sitter 0.25.10, tree-sitter-go 0.23.4. Single threaded, NUL-free ASCII, default range, string input, no logging, no external scanner or custom decoder, adequate resources. Enter at a started scanner with cleared symbol, no mark, current position equal to token start and a valid one-byte lookahead inside the current chunk. Fall through to the pinned generated function otherwise. Admit only when the entire interval through the actual stopping lookahead is inside that same contiguous chunk and spans at most 64 bytes. No EOF entries.

The generated main or keyword function reads lookahead and EOF. It may advance or skip, mark an acceptance and update the result. The source checks exclude column and range-start callbacks, which Sol noted can break cross-position reuse. For a matching state and complete stopped prefix, the transition sequence, last skip, last mark and symbol are fixed by induction. Within the chunk each advance increments the cursor. No input callback, range change or out-of-chunk transition occurs. The sole default range makes the mark position exact. Restore byte positions by adding distances. Add line differences. Before the first LF add column differences and after LF use the stored absolute column. A valid column cache increments on a newline-free advance sequence and an invalid one stays invalid. Crossing LF validates and resets the cached column, then it agrees with the final ASCII column. Restore the lookahead from the last key byte. All other lexer state remains in place. This reasoning does not cover arbitrary input chunks, flags or different generated code.

The direct map uses state and the first one or two bytes for routing only. It always compares state and the whole key. A second routing byte may be outside a one-byte key but is within the available buffer. No hashing assumption. Stale or overwritten entries merely miss. Stored entries contain no donor pointers. No cross-thread sharing is provided.

## Results

Python 3.13.12, Apple clang 16.0.0 -O0. Run fixed.py with a fresh scratch path, then again.py NEW/probe refresh197-2/probe, beside the frozen dependencies. The latter path is identity checked. First build.py and test.py also compared with the frozen refresh197 probe. That first run has an inherited size_t printf mismatch. The second build corrects it and uses the same corrected binary with caching off as control. The two resulting measurement tables agree exactly. First 4500 parses, 943990 visits. Corrected 3600 parses, 728883 visits. All enabled checks match recorded scanner and parser events, counters other than visits, and first issue. The checked arm also reruns the generated function at every hit and compares the complete Lexer object representation to the proposed patch on this build. Single-slot tests impose collisions.

| fresh input panel | visits off | visits on | calls served | advances avoided | memcmp bytes requested | copied key bytes |
|---|---:|---:|---:|---:|---:|---:|
| 64 Vepo edits |21792|2391|7568|11833|21441|2167|
| four representative edits |1362|261|428|673|1221|247|
| 64 control documents |18804|6825|4477|7502|13125|1273|
| shifted multiline |8256|3314|1211|3731|7322|2348|
| long identifier |10742|8348|630|1764|2394|38|
| NUL or Unicode |490|490|0|0|0|0|
| seeded malformed |44989|21272|11595|12122|31976|17103|

On the 64 edits, 7323 hits originated in other documents, 4832 shifted position, 509 crossed LF, and 1750 reused a failed scan. These counts overlap. Of 8224 calls, 8192 reached routing, 8078 tested a key and 560 admitted a payload, including 510 replacements. A single slot yielded only 64 hits and 21536 remaining visits. Forced refresh on the four pivots reduced 1378 visits to 261. The full direct map reserves 491520 bytes per process even for these tiny documents. Input eligibility scans, routing reads, record updates, branch overhead and transport are extra. Total bytes and elapsed performance could lose. This is a scanner operation reduction with separate fresh parser execution, tested offline. Next test a smaller map and composition with native edited-tree reuse.
Evidence manifest SHA-256 ee4b5f3227dc18fbd16e45ed275468fa6d4d8e04e940f44654341e142cf76cc5.
