# Paper challenge for uncertain initial views

2026-12-19T15:54:47Z. Inference usage unknown. Paper review only.

The greedy policy that retains a request whenever the retained prefix admits an offline assignment attains all per-color bypass minima simultaneously. The policy may recompute the assignment of its entire retained prefix.

Let E(c) be the readers allowing color c as their first request. For a word W and prefix cut s, define

    g_c(s) = min over D containing c of (|union of E(d) for d in D| + # positions ≤ s with color outside D).

Use the finite alphabet of request colors plus c. Write e_c(s,t) for c occurrences minus other occurrences in (s,t].

## Fixed-word Hall criterion

An assignment is a collection of reader paths in increasing position order. Reader-to-first-position edges require initial eligibility. Consecutive positions on a path must differ in color. Equivalently, match all positions on the right to predecessors on the left, with one vertex per reader and per position. Strict order on position-to-position edges ensures that every path starts with a reader.

Hall's inequalities are equivalent to e_c(s,t) ≤ g_c(s) for all c and cuts s≤t. For necessity, take a right subset consisting of positions of colors in D through s and c positions in (s,t]. Its neighborhood consists only of readers in union E(D), positions through s, and non-c positions in (s,t]. Counting proves the inequality for each D containing c. For sufficiency, for any nonempty right subset take t its latest position, c its color, D the subset's colors, and s its latest non-c position or zero. The neighborhood contains exactly the readers in union E(D), all positions through s, and all non-c positions in (s,t). The subset is contained in the corresponding test set used for necessity, so the inequality guarantees Hall for that subset.

At the end of a feasible prefix, put h_c(t) = max over s≤t of (e_c(s,t)−g_c(s)). The greatest number of repeated c requests that can be appended is −h_c(t). Old cuts gain one per appended c, and new cuts allow every bound that the old final cut allows since g_c is nondecreasing. Equivalently −h_c(t) is the maximum number of readers eligible for c at the cut, over assignments of the prefix.

## What a rejection implies

Suppose appending d to a feasible prefix fails. In every assignment, each used reader ends at d and each unused reader forbids d. For c≠d, choose an assignment maximizing the number eligible for c. Its matching from initial readers to path heads, plus matches from unused c-eligible readers to distinct dummy c events, has size equal to this maximum.

Consider the bipartite graph from initial readers to all retained request occurrences and K dummy c events, with edges from initial eligibility and K the reader count. The matching just described is maximum in this graph. Any augmenting path preserves the matching of every old head and matched dummy as an event. If its newly matched endpoint is a dummy, reassign paths to their new readers to increase the eligible count. If the endpoint is a real occurrence that was not a head, split its old reader path at that occurrence and reassign both resulting paths to their newly matched head readers, keeping the other path edges. If the newly exposed predecessor has a color other than d, one can append d, a contradiction. If it has color d, all paths still end at d. Every matched reader is c-eligible, including the additional matched reader, a contradiction to the maximal eligible count.

The matching rank is g_c(t). Indeed, by the minimum vertex cover formula for bipartite graphs a minimum cover can be chosen to cover each occurrence of a given color on the event side or to cover all its adjacent readers. Dummy events force c into the latter group, since covering all K dummies costs K and covering all readers is an available alternative. For a proposed group D containing c, the cover size is the expression defining g_c. It follows that h_c(t) = −g_c(t) for each c≠d at a rejection of d.

## Greedy bypasses and independent lower bounds

The value of g_c at any prefix cut agrees between the raw and greedy retained prefixes at that cut. To see this, if a color d was rejected at or before the cut, the retained prefix has at least |E(d)| occurrences of d. Its first rejection required h_d=0, giving a Hall witness interval with d excess at least |E(d)|. Adding d to a candidate D removes at least |E(d)| outside occurrences, at a cost of at most |E(d)| readers. The retained minimum can therefore be attained with D containing every rejected color. For that D the raw and retained expressions agree. The reverse inequality follows because retaining fewer occurrences cannot increase the minimum.

Consequently the greedy h values can be computed on the raw time index. Start at h_c(0)=−g_c(0). For each request, add +1 for its own color and −1 for the others, then clip into [−g_c(t),0] at the new time t. The upper overflow of its own counter is exactly the greedy rejection indicator. For an accepted request the update follows directly from the maximum over cuts. For a rejected d its own counter stays at zero, all other counters were on their lower floors by the matching argument, and the floors stay fixed because the retained word is unchanged.

For any feasible assignment of a retained subsequence, the raw inequality forces at least e_c(s,t)−g_c(s) c bypasses in (s,t]. Indeed, dropping non-c occurrences increases excess, and dropping any occurrences from the prefix through s can only reduce g_c(s). Such bounds add on disjoint intervals.

For a fixed c, partition raw time at strict lower reflections. In each part with an upper overflow, use the interval beginning just after the most recent strict lower reflection (or from the beginning) and ending at the last upper overflow in that part. At its starting cut s the counter is −g_c(s), and at its end t the counter is zero. There is no intervening strict lower reflection, so summing the updates gives e_c(s,t)−g_c(s) equal to the number of upper overflows in the interval. These disjoint intervals certify every greedy bypass of c. The proof applies to each color in the same retained schedule, including K=0.
