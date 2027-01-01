# Independent source challenge

## EOF recovery crosses the origin

The leading Go comment shifts as an extra without changing state. Both varying characters loop in block-comment lexer state 10 and the closing slash reaches state 163 (Go 0.23.4 `parser.c:3964–3976,4789–4791`). State 1 maps comments to action 3, `SHIFT_EXTRA` (`6867,59059`). The core interpreter leaves the LR state unchanged and pushes the extra (`parser.c:914–934,1635–1653`). The stack still adds its extent (`stack.c:162–171`).

EOF recovery has a separate operation that crosses this origin. It pushes a non-extra, empty `ERROR` then calls accept (`parser.c:1333–1343`). Accept pops the whole stack, skips EOF because EOF is extra, removes the empty `ERROR` and rebuilds an `ERROR` root from the other subtrees, including the leading comment (`parser.c:1054–1083`, `subtree.c:173,523–532`). An extra child is exempt from the per-skipped-tree surcharge, but its extent contributes to the parent's size. The first child's padding becomes the parent's padding, so the byte-zero comment contributes its entire row change to the new `ERROR` size (`subtree.c:374–379,389–405,442–449`). For the same candidate structure the score increases by 30 per added LF, within arithmetic bounds. This score enters finished-tree selection and pruning (`parser.c:310–318,844–851,1091–1097,2190–2200`). If the fallback `ERROR` root is selected, its start is byte zero at row zero. A report based on the first issue must account for that provenance. The source path establishes a scoring dependency. A concrete suffix that changes the winning tree or projected issue remains unverified.

## Guard for suffix recovery

- Treat the stack node directly after the comment as the origin. All suffix positions share the same row translation and column because of the fixed final LF in the comment. Padding or size formed by subtracting two suffix positions is invariant. Adding those extents preserves the translation (`point.h:13–23`, `length.h:24–36`). Include the comment-ending position in the translated set and keep the stack base fixed.
- Count-based pops on any path with the same state directly before and after the leading extra stop at the after-comment node or higher. Traversal counts non-extras and null discontinuities, and stops at the first matching depth (`stack.c:397–413,525–535`). Recovered slices strip trailing extras only. Under that stack invariant they also leave the leading extra out of the newly constructed recovery node (`parser.c:1197–1251`). Accept uses a whole-stack pop, so this argument does not apply to accept.
- Recovery summaries can traverse through extras. On a single path, the zero-position base entry is suppressed by the immediately preceding equal state and depth at the comment end. In a graph, deduplication scans backward and stops at a prior entry of smaller depth, and paths can interleave (`stack.c:350–415,606–630`). A proof using deduplication must show that zero-origin entries cannot reach the cost expression, or account for the comparison for each such entry, including early break before looking up the candidate action. A scored comparison against zero gains 30 per added LF (`parser.c:1281–1314`). Skip-lookahead scoring is invariant when that lookahead's padding and size are both suffix extents (`1364–1375`).
- The block comment necessarily has size.row > 0 and is therefore heap-backed across this family. Suffix leaves with invariant size, padding and lookahead-byte counts have invariant packing. EOF and missing leaves belong in that check. Missing leaves use zero size and padding measured from the current stack position, possibly to an included-range boundary (`subtree.c:155–179,539–550`, `parser.c:1482–1495`). Parent nodes are heap-backed (`subtree.c:480–516`). Their column-dependence summary does inspect accumulated rows (`364–367`), but Go declares zero external tokens and its generated lexer does not call get_column. Fresh parse and fixed default range are part of the scope.
- Sufficient trace condition for this part of the proof: all evaluated recovery cost spans begin at or after the comment end, no scored error subtree absorbs the comment, and every projected issue endpoint is in the translated suffix or explicitly proven fixed. The fallback branch must satisfy the score condition even when its final tree loses. Use exact bounded lengths and costs, with no old tree, callback, timeout or cancellation. A trace guard leaves open the cost of proving eligibility without recomputing every variant. It does not establish a grammar-wide class of eligible malformed suffixes.

## Source identity and cost

Cargo registry SHA-256 values for cited core files:

- `parser.c` 2323c6ddf34f2b4430dde7492834f13683579278ce509a835c6d6bd90be87515
- `stack.c` f70b7e5823e82901801193562908037db4c1a73721e48da0fe54cdb2a6b5856d
- `subtree.c` ec4c8ca9e9957ab1effcf1ba36d6820b751c2ded0276e2d332c787eabb1265c8
- `length.h` 7fc186fb4bf50233059e8be9ca68efe95e66d34ced4b8a8f38f14497352faeb1
- `point.h` 0929027be2ff54627be560f3bafc1af59e81ac6d5a8d5864455601a0dbee50ff
- `error_costs.h` 0e8d1a21e0d60981e762989108231df6610d95591892f631c6c78a9ef831a2ab
- Go `parser.c` 3e412fb341a5ccb20455b34a8e3c1068cc064bd044146255fd47442458f5d575

Source inspection only. Zero parses, builds or test execution. Inference costs and the cost of an executable eligibility check are unknown.
