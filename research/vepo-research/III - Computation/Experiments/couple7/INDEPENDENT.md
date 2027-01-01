# Five subplans for a two-entry boundary plan

The statement holds for arbitrary nonnegative byte sizes. Assign each selected residence interval two distinct labels from `{1, 2, 3, 4, 5}`. Subplan `i` consists of the intervals assigned label `i`. The construction preserves both limits at every event cut and leaves each interval's two labels fixed throughout its residence.

## Boundary invariant

A residence interval runs from just after its first request to just before its next request. A revision contains each identity at most once, so each selected interval crosses at least one revision boundary. For a given revision, let `O` be the intervals resident before it and `N` the intervals resident after it. Every interval resident anywhere inside the revision belongs to `O ∪ N`. Indeed, an interval outside both sets would have to start and finish within that revision. The empty cuts before the first request and after the last request are included. Intervals meeting at a single request enter and leave on opposite sides of that request, and feasibility on `O ∪ N` covers even the case where both intervals are counted at a cut.

Sweep the revisions in order. The invariant is that two intervals coexisting at a boundary share exactly one label. At such a boundary the set of labels used has size three. A singleton uses two labels, and an empty boundary uses zero. The initial boundary is empty. At each step keep existing labels and assign labels to intervals in `N − O` so that every label is feasible on all of `O ∪ N`.

- **Two persistent intervals.** Both boundary sets consist of those intervals, so the byte and entry limits follow from boundary feasibility.
- **One persistent interval.** Each side has at most one additional interval. If there is an outgoing interval, it uses one of the persistent interval's two labels and one of the three outside labels. Give any incoming interval one persistent label and one outside label unused by the outgoing interval. When the outgoing interval exists, use the other persistent label. The outgoing and incoming intervals then have disjoint labels, and each pair sharing a label is feasible at its own boundary.
- **No persistent intervals, with two on each side.** In each pair, choose a minimum-size interval. Each chosen size is at most `B/2`, so the two chosen intervals can share a label. Use a label unique to the old minimum on the new minimum as well. Give the two labels absent from the old pair to the new pair so that one is shared by both new intervals and the other belongs only to the new nonminimum. The two minima are the only cross-boundary pair sharing a label. That label occurs on exactly two intervals.
- **No persistent intervals, with at most one on at least one side.** Use labels absent from the old set for the entire new set. The combined label demand is at most five, and the new set can satisfy the invariant with three labels if it is a pair. Any two intervals sharing a label belong to the same boundary pair.

Every label is feasible on each such union, and therefore on every event cut within it. Nonnegative sizes ensure that removing intervals preserves the byte bound. The argument allows zero sizes, tied minima, empty revisions and unbounded residence lengths. Fixed rewards are immaterial to the labeling. The sum of rewards across the five subplans is exactly twice that of the selected plan, so at least one subplan retains at least two fifths of the selected reward.

## Example

Take revisions `a b | c d a b | c d`, with selected intervals for all four identities, sizes (7,3,6,4) respectively, and `B = 10`. The two nonempty boundaries each hold two entries totaling 10 bytes. Inside the middle revision, just after `d`, all four intervals are resident. Assign label pairs `a={1,2}`, `b={1,3}`, `c={4,5}`, `d={3,4}`. At that cut, labels 1 through 5 carry 10, 7, 7, 10 and 6 bytes, respectively, and each label carries at most two entries. All other cuts contain subsets of these intervals.

## Cost

One independent proof, four transition cases, and one hand-checked example. No solver runs, external lookups, or tests. Token cost unknown.
