# Independent challenge of the single-menu point oracle

2026-12-19T13:28:26Z. Paper-only review of the plan, saved rank implementation and rank fixtures. Inference cost unknown. No builds, parser calls or experiments.

## Conditional equivalence

Assume disjoint fixed-width binary menus. Compare points at the same byte cuts on the representative's fixed tape. A point at cut c consists of the LF count before c and the distance from the last LF, with a fixed origin when there is none. First demand each menu whose complete alternatives have different LF counts, in original menu iteration order, as the linear ranker does. Hold those menus fixed in the remaining equivalence argument.

At any cut, only one menu can be partially covered. Every complete editable menu contributes the same count in either alternative. The partial menu's count mismatch therefore forces that menu even under simultaneous edits. Once that mismatch is excluded, every covered menu prefix has the same LF count in either permitted alternative. In particular, the identity of the last menu or literal supplying an LF is invariant. If a menu supplies it, only that menu can move it. If a literal supplies it, the point stays fixed. Single-menu perturbations therefore identify all remaining point constraints, and satisfying them individually preserves the cut under any joint selection. Byte predicates on the fixed tape are local to one menu. The argument does not supply parser replay or zone-fit equivalence.

## Minimal pitfalls

Two adjacent one-byte menus suffice for cancellation without the separate total-LF prepass. The base is LF followed by space and the joint alternative is space followed by LF. At EOF the joint row is unchanged despite opposite singleton row shifts. To preserve the entire EOF point jointly, append a fixed LF. Each singleton now changes the EOF row and the joint flip changes neither coordinate. The ranker demands both menus during indexing, so EOF alone cannot stand in for that prepass.

Even after the prepass, exact order needs an explicit tie rule. Use two adjacent two-byte menus, followed by a literal LF. The first menu selects LF then space over space then LF. The second selects space then LF over LF then space. At cut 3 the second menu's partial count differs and the first menu supplies the representative's last LF. Each singleton changes the point. The linear ranker demands the second menu for count before demanding the first for last LF. A menu-index scan that treats both failures as a single Boolean reports the opposite order if neither was previously demanded. The literal LF ensures that EOF demands neither menu. A synthetic tape whose first event is Start(3) isolates the order difference. On real tapes check precedence at the cut as well as the deduplicated full order, since prior events may have demanded either menu.

## Decisive comparisons

Compare ordered first demands, filtered to the actual fresh split set, with the linear ranker's permutation. Compare the fallback condition separately. Match the total-LF prepass, EOF cut, each start's two cuts, byte predicate before the two cuts of each nonplain step or raw event, and the two cuts of unseen bytes in address order. Co-failing point predicates use count before last LF. Compare every sampled representative and mandatory split against the independent mask and zone-fit authority, including the next representative on budget exhaustion. On small fixtures enumerate joint alternatives, including the two-menu cancellation and co-failure checks at individual cuts. Keep fixed-tape predicate agreement, diagnostic agreement, and ordered split agreement as separate outcomes.
