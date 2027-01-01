# Independent stages in three traces

    from trace_triple import compile_triple

    plan = compile_triple('abbc', 'abbac', 'bacb')
    assert len(plan.stages) == 2
    assert all(plan.legal(cut) for cut in plan.cuts)

Each input is a finite iterable of immutable hashable tokens. A demand is
guaranteed if it occurs in order in all three traces, possibly with gaps.
A legal vector of three prefix lengths allows independent recombination of
prefixes and suffixes preserving every such guarantee. Check a proposed
vector with plan.legal. For multiple boundaries use the canonical chain in
plan.cuts. Arbitrary legal cuts can fail together. Its successive slices
give the finest stages in plan.stages, with redundant alternatives pruned.
The final cut can omit trailing slack. The plan can generate new traces.
Exact identity, execution safety and provenance are outside the observer.

## How it works

A guaranteed demand fails after splitting if two traces disagree on a
required event. One cannot fit the prefix through that event before its cut
and the other cannot fit the suffix from that event after its cut. This
suffices because each trace allows an interval of split indices.

Call the first trace A and the second B. Fix the occurrence u of the event
on C. For a prefix ending there with exact greedy finish i on A, minimize
the finish on B. The predecessor in A must lie between the previous equal
letter (inclusive, or zero) and i (exclusive). Sweep C with a range minimum
tree over A. Apply the next B occurrence to the best predecessor. Defer
all updates for the current C event until all queries for it finish.

Repeat backwards with A and B exchanged. A prefix and suffix can join
when their shared event can occur at i on A, j on B and u on C. This
requires the minimum B finish to be at most j and the maximum A start to
be at least i. Glue the witnesses by moving their shared endpoints to
these positions. A B cut including j then forces the A cut to include i.
A sweep of record maxima finds the earliest trigger for each i. Perform
this for all six ordered pairs. The resulting implications describe every
legal cut in linear space.

Close single positions under these implications. From a canonical cut,
join closures of the next occurrence of each common token and take the
candidate with least coordinate sum, as in TRACE_PAIR.md. This selects
exactly the next canonical cut.

For N input tokens and M matched pairs across traces whose letter occurs
in the third, the compiler takes expected O((N+M) log(N+2)) time and
O(N+M) working space. Expected constant-time hashing and equality are
assumed. The default cap counts 2,000,000 cells across all sweeps, four
per matched pair. Raise max_cells explicitly for larger jobs. Repetitive
alphabets can favor the automaton method in trace_plan. The triple compiler
omits heights. Pass work=collections.Counter() for operation counts.

Run python3.13 -B -m unittest -v test_trace_triple with this directory on PYTHONPATH.
