# Reusing a strict interior of a changing token

Reference Vepo be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. Same immutable dependency and service scope as jump225 and tiny226. [Reps](https://research.cs.wisc.edu/wpis/papers/toplas98b.pdf) studies within-scanner backtracking. This experiment learns successful eight-advance fragments on demand and replays them inside the pinned generated functions, in addition to exact terminal calls and native edited-tree reuse. No speculative table simulation is required.

## Correction to tiny226

Inspection of both generated drivers showed that my earlier intended patch did not match the inherited code. The tiny226 first build and chunk227 build 1 used the old end point twice. This invalidates the interpretation of newline-changing edits as correctly positioned, and their prefix counts as actual work in those builds. Build 2 here computes the new end by advancing the old start through the new bytes in each descending run, as intended. I verified the emitted driver and reran cache-off, one-slot, tiny with and without shadow and combined with and without shadow. All repeated measurement rows, including fresh versus edited node and issue comparisons, agree across builds. Use build 2 for the claims. The old frozen controls remain unchanged.

## Continuing transition

At an internal boundary after eight visits with a successor, consider a contiguous window of eight bytes with a ninth readable in the current chunk. Use state with main or keyword namespace plus the exact eight-byte word. On a miss observe the original function. Publish only if another eight transitions have completed and reached a new boundary in the same call. Discard an unfinished candidate. This avoids caching any terminal return. At the boundary the generated function has reset skip and has not yet dispatched on the ninth character. No read of result or mark controls those transitions. The eighth advance does obtain the ninth lookahead, so reload it from the target when applying a block.

Record the next state, LF mask, last skip and mark positions, and symbol on acceptance. The existing token start must not exceed the block origin. A new skip is then identifiable from its strictly positive displacement. Require the previous mark to be absent or strictly before the block. Sol identified the ambiguity if a previous mark equals the origin. A nonnegative relative mark now proves a new acceptance, including at the first byte. Otherwise preserve earlier result, symbol and mark. Source checks constrain generated code to the pinned macros. Position and column handling follow tiny226. Shadow mode compares the original eight transitions with the predicted complete mutable lexer, local result and state at the boundary. Newly learned blocks can themselves be followed by other hits.

## Edited chains

| panel | native visits | tiny226 | combined | word loads | installs | hits |
|---|---:|---:|---:|---:|---:|---:|
| repeated interior |11305|11242|1026|1344|3|1277|
| random upper-case |9897|9857|9857|1152|1152|0|
| multiline comment |4430|4430|350|544|2|510|
| literal |11119|11119|903|1280|3|1277|
| long changing names |8169|8106|946|960|1|895|
| Vepo Gray |9199|1273|1273|0|0|0|
| malformed |52698|37997|36365|535|213|204|

Each hit avoids eight generated visits and advances. The malformed panel has 174 cases of preserving a prior success. The fresh whitespace panel replays 479 skip effects crossing LF. On unrelated upper-case interiors there are 900 replacements and zero benefit. This costs another 4096 bytes, counters and pending state, one countdown per residual visit, eight-byte loads on attempts, comparison and update costs, plus existing registration, point computation, tree edits and parser work. The approach still inspects linear payload on long runs.

Python 3.13.12, Apple clang 16.0.0 -O0. Replay fixed.py SCRATCH then again.py SCRATCH/probe refresh197-2/probe. Corrected build 8424 parses, 1436098 generated visits. Earlier build.py and test.py used 5616 parses and 868534 visits. All recorded events and preorder spans agree within each arm. Native edited and fresh exposed preorder and first issue also agree on these fixtures. Next eliminate repeated key loads on unchanged interiors when exact edit positions are already available.
Evidence manifest SHA-256 c2f1117751c68e2607f1cef8d48636c601e3b02132db74dbe41c4a4a49803afb.
