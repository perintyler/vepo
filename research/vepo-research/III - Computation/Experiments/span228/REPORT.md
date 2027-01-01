# Aligned continuation spans across exact revisions

Reference Vepo be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. Same restricted scanner and corrected edit harness as chunk227. Combine [change propagation](https://arxiv.org/pdf/1106.0478) with memoized transitions. This version uses aligned coordinates and invalidation from exact edits, eliminating repeated comparisons of entire block contents by the scanner cache. Input registration and edit discovery remain separate linear work.

## Effects and invariants

A leaf observes eight complete continuing advances starting at a multiple of eight, ending inside the same available chunk. Reach the next alignment by ordinary scanning first. On the pinned generated code at a checkpoint, the boundary byte has been loaded as lookahead, but no dispatch on it has occurred. Therefore the transition state, relative cursor, last mark and skip changes and result effects depend only on the eight consumed bytes and complete entry state. Enforce the incoming mark and start conditions of chunk227. Apply a summary by reloading the current boundary byte from this revision. Thus a changed ninth byte does not require invalidating the preceding transition. Sol requested this exact phase distinction.

For a span store entry and next states with namespace, total length in bytes, row increments and final column displacement or absolute column after LF. Store optional writes of last mark with symbol and last skip. Concatenate lengths by adding bytes and rows and replacing column when the right part crosses a line, adding otherwise. Later writes win, translated by the left length. Preserve earlier writes when absent. These operations implement composition of effects, associative on compatible chains. A parent is usable only for two valid children whose state boundary agrees. A leaf holds one entry state. Invalidate intersecting leaves and ancestors on each descending edit before parsing, even on ineligible intermediate revisions. Reset on new sequences. No sharing across unrelated positions.

At a matching leaf choose the largest aligned valid ancestor starting there, within chunk limits. A stable continuing interval tiled by learned leaves uses O(log L) applications by the maximal dyadic decomposition for length L. Each application currently ascends up to O(log L) nodes. Invalidating a changed leaf and maintaining the path cost O(log L). This describes warm compatible regions. A state change can force new execution through an entire unchanged suffix, and no per-step observable logging is supported.

## Edited-tree replay

| fixed interior bytes | native visits | tiny | chunk visits | chunk word attempts | span visits | applications | descriptor reads |
|---|---:|---:|---:|---:|---:|---:|---:|
|64|2313|2282|546|256|546|93|257|
|128|4361|4330|610|512|610|124|389|
|256|8457|8426|3218|1024|738|155|560|
|512|16649|16618|4466|2048|994|186|778|
|992|32009|31978|15858|3968|1474|310|1520|

32 documents per size with a random fixed letter suffix and changing digits. At 992 there are 31 intersecting leaf invalidations requested, 155 installs, 145 successful compositions, 362 maintenance iterations counted and 30504 visits avoided by spans. Counted descriptor reads are lookups, separate from maintenance and length arithmetic. The tree takes 12288 bytes for 1024 source positions plus the 4096-byte tiny table and scratch. Edit discovery still costs 31527 byte comparisons, 1640 point steps, whole-input validation and full copies on this panel. No end-to-end time claim.

The changing random interior has 1152 installs, 4064 maintenance counts and zero span applications. Repeating patterns can favor chunk227, e.g. 1026 versus 1162 visits on word. The Vepo Gray panel has no span hits. Boundary edits and ineligible intermediates match fresh projected issues and exposed node spans. In build 1, two 240-parse attempts exposed 31 additional descriptor lookups when checking short terminal hits in shadow mode. Build 2 suppresses interior work during a terminal shadow, matching actual bypass. All final recorded event checks passed.

Python 3.13.12, clang 16.0.0 -O0. Replay fixed.py SCRATCH/span228-2 then detail.py SCRATCH/span228-2/probe refresh197-2/probe with corrected chunk227-2/probe alongside. 9580 parses and 1723751 generated visits. Earlier build.py, test.py and detail.py failures retained. Next use exact patches and a direct index of valid lengths to avoid rediscovering changes or ascending the tree at every application.
Evidence manifest SHA-256 9b97dd1d8c8a0506003a7b3444f7ce0bf492e2075613febd667445724ac58970.
