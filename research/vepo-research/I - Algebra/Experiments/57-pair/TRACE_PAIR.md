# Find independent stages in two traces

    from trace_pair import compile_pair

    plan = compile_pair('a', 'aa')
    assert plan.intervals == ((0, 1), (1, 2))
    assert plan.cuts == ((0, 0), (1, 1))
    assert plan.stages == ((('a',),),)

Inputs are finite iterables of immutable hashable event tokens. A demand is
guaranteed when it is a subsequence of both inputs. Splitting at prefix
lengths (i, j) permits either prefix combined with either suffix. The split
preserves every guarantee exactly when lo <= j <= hi for (lo, hi) in
plan.intervals[i]. A row with lo > hi is empty.

Use plan.cuts for simultaneous slicing. Even two individually legal cuts can
lose a guarantee together. Above, (0, 1) followed by (1, 1) produces three
stages that each allow the empty word. The returned chain uses the earliest
cut for each attainable factor boundary. Trailing slack is omitted. The
stage menus match trace_plan.compile_traces on the pair. The pair compiler
omits heights and witnesses. All observer limitations in TRACE_PLAN.md
apply, including loss of original provenance and synthetic combinations.

## Algorithm

For position i in A, store f(i), the earliest possible finish in B of a word
whose greedy finish in A is exactly i. Its previous greedy position must be
between the previous equal event (inclusive, or zero) and i (exclusive).
Take the minimum f on this range and then the next matching position in B.
A stack of suffix minima and binary search suffice. Reversal with the roles
exchanged gives g(j), the latest start in A when the latest start in B is j.

For equal events at i and j with f(i) <= j and g(j) >= i, a cut including
j in B must include i in A. Indeed glue the attaining words at that event.
Otherwise this word must split before the event on A and after it on B.
Conversely a word with no common split has conflicting events since each
trace allows an interval of split indices. Its conflicting event gives such
i and j in one orientation, by using greedy finishes and latest starts.
Keep only the first trigger per i by a backward scan of record maxima.
Both directions together give the intervals.

The legal pairs are closed under coordinatewise min and max. Compute the
least legal pair covering each individual position from the first feasible
row at or beyond it. After a canonical cut, try the next occurrence of each
shared token on each side. Join the two single-position closures by max.
The resulting cut increases left height because the intervening slice
already guarantees a token. Each candidate therefore covers the next least
boundary, which itself has a shared token in its slice. That candidate
attains the boundary. Select the smallest sum, maintaining lower bounds in
increasing buckets and refreshing stale candidates only when reached.

Expected O(N log(N+2)) time and O(N) space for N input tokens with ordinary
constant-time hashing and equality. Each refresh either advances the cut,
initializes or removes a token, or pays for a newly crossed occurrence.
No matching-pair list or longest common subsequence is computed. The
automaton method can still use fewer searches for small repetitive alphabets.
Pass work=collections.Counter() to count finish, trigger and candidate queries.
Run python3.13 -B -m unittest -v test_trace_pair with this directory on PYTHONPATH.
