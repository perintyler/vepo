# Syntax through equivalent terminal columns

Vepo reference be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. Same standalone probe and assumptions as boundary188. Restrict class substitutions to main lexer terminals. Compare metadata (named, visible, supertype) and full action table indices for every state. This strengthens a mere list of effective transitions since it preserves raw count, ordering and reusable flag. Disallow grouping EOF or capture token. Exact keyword scanner returns remain mandatory. Table is for one pinned grammar only.

## Result

Among 95 terminals in 1425 states, integer and float share a column, as do imaginary and rune. Integer and imaginary differ at 235 states. Eight nonsingleton classes including groups of operators, listed in columns-1.txt. Column export 135375 table lookups plus metadata, SHA-256 5bb2f5eb3403b60e6a63213c94e1e17dbff797fae0aaffbaa23c7d366f764807. The full-state relation is conservative. It requires no cyclic reasoning about which parser states an alternate token might reach.

On a clean anchor require a single effective action at every dispatch (actions85 repetition test), one version and pop slice, no failed main scan, error or recovery, no stack merge, raw subtree equality, recursive ordering, competing accepted root or reused old tree. Require one accept and at least one decision. Otherwise use exact boundary188. Compile the main scanner constraints with the symbol bit now testing class equality on each mark. Keyword comparisons in the compiler stay exact.

For conditional simulation relate trees differing only at ordinary terminal leaves within a class and cached first-leaf identities. The [parser](https://raw.githubusercontent.com/tree-sitter/tree-sitter/v0.25.10/lib/src/parser.c) sees the same scanner geometry, capture status and keyword calls. Every reached terminal lookup returns the same table entry. Shift and reduce have identical control and reduction uses fixed nonterminal goto. Leaf metadata, inline eligibility (all ordinary IDs below 95), error and EOF status are unchanged. Summary comparisons with repetition parents cannot identify a substituted leaf with a nonterminal. Competing [stack histories](https://raw.githubusercontent.com/tree-sitter/tree-sitter/v0.25.10/lib/src/stack.c) or [tree ordering](https://raw.githubusercontent.com/tree-sitter/tree-sitter/v0.25.10/lib/src/subtree.c) may inspect raw symbols. Sol's review prompted the stricter acceptance and merge probes before running the comparison. With these excluded, the related execution takes the same decisions to one clean root, subject to the source audit and deterministic resource assumptions. This never supplies a substituted AST, downstream semantics or diagnostic message containing a new spelling.

## Actual observations

| family | fresh and exact calls | folded calls | fresh visits | edited chain visits | folded visits | folded compiler transitions |
|---|---:|---:|---:|---:|---:|---:|
| previous integer-float loss |64|1|10816|547|169|205|
| eight integer-float choices |256|1|55552|1747|217|265|
| imaginary-rune |64|1|10432|478|163|193|
| integer-imaginary |32|32|4480|295|4480|5120|
| true-iota |16|16|2256|306|2256|2896|
| plus-minus |32|1|5120|253|160|190|
| compound assignment |64|1|8256|381|129|171|
| malformed suffix |32|32|5760|924|5760|6560|
| ambiguous expression suffix |16|16|2688|708|2688|3008|
| five samples over 60 edits |5|1|7575|2271|1515|1875|

Separate exact and folded arms acquire fresh tapes only on guard misses. The eight-choice arm made 103 decisions and inspected 110 slots on one root, versus 26368 and 28160 on exact. Exact spent 66304 diagram tests plus 65792 compiler transitions. The folded guard reduced to true. The 60-choice guard also reduced to true but the incremental chain costs less than the sum of anchor and compiler counts at this sample size. Even on plus-minus the 190 lookups erase the 93 saved visits in an equal-price model. Table construction, instrumentation, menu and input generation, Python dispatch, guard misses, independent audits and projection remain real overhead. No speed claim.

Every paid fresh evaluation, edited chain and projected label matched the serial54 oracle. Hit witnesses reproduced entire normalized scanner tapes and decision, slot, guard and accept counts on their audited targets. Complete binary cubes use Gray order, copying and editing each preceding tree with right-to-left changed runs. Edited outputs are controls only.

Replay Python 3.13.12, same pinned dependencies as boundary188. Run build.py "$T/a", columns.py "$T/a", strict.py "$T/b" and test.py "$T/b" with serial54 at "$T/serial54". The first probe only checked columns and a single package p and var a=42 smoke input. Reported 2427 actual calls include this smoke. Both cc -O0 builds regenerated the 75264-step scanner table. Next investigate actual comparisons in recovery, especially inline subtree equality before the explicit symbol test.
Evidence manifest SHA-256 9712b944171cca7e321a9b21f60ef3fbb72714b6482a2d4716cd50678a2468a7.
