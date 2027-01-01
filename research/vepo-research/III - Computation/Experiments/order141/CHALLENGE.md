2026-12-19T18:00:20Z
# Independent paper challenge

At any row state the fresh paths are exactly the suffix starting at an index s, and all pending paths are below s. Fresh-first requests remove the fresh prefix through the first failure, or the entire submitted fresh prefix on success. Both outcomes strictly increase s when q > 0. Pending paths stay in increasing order because each newly pending prefix lies above all earlier pending paths.

This gives a causal executor using only realized states. Visit s in increasing order, with s = p for terminal pending requests. At each s, first group the pending-only requests by ordered list and issue those groups. The displayed planner permits only t = 0 or t = h, so a nonempty pending-only request empties the pending set and cannot lead to a second pending-only request at that s. Then group all fresh-containing requests at s by ordered list and issue them across remaining success budgets. No row at a larger index can subsequently reach s. Every fresh-containing occurrence of a given list starts at its first index, so all occurrences in that role share one call per snapshot. Pending-only calls share within their index. The executor needs no mask enumeration and retains each row's history under the fixed-epoch, row-local response assumption. It can repeat a pending-only list at different indices or across the two roles. Only consecutive increasing lists can occur in both roles. A pending-only list is increasing, while a fresh-containing list either consists of one consecutive fresh prefix or descends when it reaches the pending suffix.

A sufficient condition for a universal order is that each ordered list have a unique pair (s, role) over all feasible occurrences, where pending-only comes before fresh-containing. Every realized transition strictly increases that pair. Within each pair the order is arbitrary. This certificate is stronger than acyclicity and a planner-specific invariant can establish it without enumerating every mask. It does not follow from the fresh-first convention alone.

For a counterexample to that convention implying acyclicity, let p = 5 and k = 3. Start with [0,1]. At states (u,h,k) choose the following actions (q,t).
 
| State | Action |
|---|---|
| (5,0,3) | (2,0) |
| (4,0,3) | (1,0) |
| (3,0,3) | (1,0) |
| (3,0,2) | (2,0) |
| (2,0,2) | (1,0) |
| (1,1,2) | (1,0) |

At remaining states request all outstanding paths fresh-first. With missing paths {0,1,3}, the trace is [0,1], [1], [2], [3], [4]. With missing path {3}, the trace is [0,1], [2,3], [4], [2]. All actions fit the success cap on every mask. A listed action is used with at least two successes remaining. The only way a listed action can bring the budget down to one is a success from a state with k = 2, after which the full outstanding list is safe to retry until success or exhaustion. The two traces require opposite precedence for [2] and [4]. No one-call-per-distinct-list schedule can preserve both for that mixed snapshot. This example uses a different count-based action table and leaves open acyclicity for the exact expected-position optimizer at general p,k.

One exact boundary check makes the pending-only role relevant. For u = 1, h > 0 and k = 2, (0,h) and (1,0) both cost h + 1 expected submitted positions. The former clears pending and then requests the one fresh path. The latter requests that path and then clears pending regardless of its outcome. Both meet the lower bound of submitting every unresolved path once, and the lexicographic tie-break selects (0,h). Thus any argument that excludes nonterminal pending-only requests must use reachability from the particular initial state.

Paper review only. No experiments executed. Inference cost unknown.
