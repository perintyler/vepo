# One copy-on-write tree walk for many byte edits

Reference Vepo be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. Test-only C extension of the pinned [Tree-sitter edit procedure](https://tree-sitter.github.io/tree-sitter/using-parsers/3-advanced-parsing.html), core 0.25.10, Go 0.23.4. Same bounded default range, ASCII and diagnostic scope as patch229. Compare an exact union of unit changes with descending native unit calls. Transport still uses merge230's broad grouping without resets. The reader derives true changes by comparing overwritten bytes.

## Rule from the source

Restrict to positive unit overwrites with equal old and new endpoints, unchanged LF positions, root total length equal to input length, coherent subtree positions, no column dependencies, default range and no arithmetic overflow. The pinned core's ts_subtree_edit leaves geometry unchanged. A unit edit ends within padding, starts within content, or is wholly outside the node. A strict straddle of the padding boundary is impossible. No positive-width child can straddle the two different ends of a unit change in a way that redistributes length among siblings. For children after the one containing the byte, native advancement stops before the next positive-width child. Nonempty replacements across several bytes need not have this property.

Thus the union of marked occurrences suffices. Include leading padding in every extent. A visited occurrence [L,R) gets all real changes there. It may additionally receive no-op edits at or beyond R for inspected lookahead. Discard such an edit at p if p≥R+lookahead. Keep only the earliest surviving one. It is sufficient because every descendant ends no later than R. For a child [l,r) its first potential no-op is the first real parent edit at or beyond r or the inherited event, whichever comes first. In addition, a zero-width child at l with l>L can receive a saturated no-op at l for a positive overwrite at l−1. Earlier zero-width siblings there do not stop iteration. A positive-width sibling starting there would stop it but then the zero-width child could no longer start there. Apply the same strict endpoint test to this special event.

Mark on any retained edit. Use the native make-mutable operation on each affected occurrence, retaining the original tree and sharing unmodified branches. Sol emphasized avoiding aliasing by pointer. No output reconstruction from the union is needed. The native parser consumes the resulting tree. The equivalence argument covers these fields under the assumptions. This is not a verified refinement of the C runtime.

## Results

Python 3.13.12, Apple clang 16.0.0 -O0, build.py SCRATCH then test.py SCRATCH/probe. The batch uses a dense source-length successor table. Each unit comparison uses the native call's own matching old and new points. The combined control compares every old-tree occurrence's padding, size, changes flag, symbol, state, lookahead and child count before parsing. All native unit, batched and combined parser and scanner tapes agree. Exposed node sequence and projected issue matched fresh in all panels.

| panel | broad scanner visits | unit and union visits | broad child checks | unit child checks | union child checks | successor entries |
|---|---:|---:|---:|---:|---:|---:|
| ties |12189|614|33449|67642|27962|28861|
| sparse |12097|616|33449|67642|27962|26071|
| Vepo order |1518|1518|4461|10448|3625|7812|
| Gray |1273|1273|1605|3278|1726|7812|
| long fixed suffix |1474|1474|341|374|372|31465|
| random names |3115|3115|209|30085|228|3230|
| malformed |10767|10763|5401|70229|5397|4248|

On ties the 2790 changes need 38006 unit marks versus 16771 in the union, with 13981 observed shared heap-node clones in the latter. The malformed panel exercises 68 special zero-width edges. Full array clears, payload comparison, edit framing, old-tree copying, native parser work, eligibility, diagnostic extraction and output are additional costs. At 2020 parses, 208262 generated visits and 769695 counted child checks this is bounded differential evidence. Dense preprocessing loses badly on sparse long inputs, and broad edits can win on low reuse. Next avoid the dense table with a monotone successor cursor and verify the boundary induction on synthetic occurrences.
Evidence manifest SHA-256 aa363978171b0fad49b8f250af98cf4b683444fe98b5e1edd02996790e4a4e50.
