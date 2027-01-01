# Verify trailing choices on an acyclic edit graph

    from trace_verify import index_paths

    graph = [[('x', 1, 1)], [('a', 2, 1)], []]
    outputs = index_paths(graph, {0: 1}, {1: 1, 2: 1})
    assert outputs.mass == 2
    status, left = outputs.divide(['', 'a'])
    assert status == 'yes'
    assert left.count('x') == left.mass == 1

Edges emit one immutable hashable token each, point to higher state numbers
and have positive integer weights. Multiply path weights including start
and final weights, and add counts of paths spelling the same word. Emission
of the empty word needs a state with both initial and final weight.

The proposed terminal menu contains one or two distinct words. A yes means
the exact output counts factor as an independent product with that menu on
the right. Continue on the returned residual to test earlier stages. A no
rules out that exact menu. Unknown needs another check. This preserves
counts in independent products and sums. It does not retain path identity,
dependencies between choices, execution behavior or error order.

## The index

For a word w let v(w) be the row of path weights after reading it. Store
their sum and the sum G of their outer products, by advancing pairs of
states on like-labelled edges. A column f of final weights gives counts
v(w) f. Changing this column reuses the graph and G. Internal columns can
be signed even when all represented counts are nonnegative.

One suffix is forced if stripping it preserves total mass. For two
suffix-incomparable words the two stripped series must be equal and each
have half the original mass. Equality uses the squared norm of the
difference with respect to G.

## Optional events

For options u and ru first remove u. Group remaining outputs as x followed
by k copies of the nonempty r, with x not ending in r. The counts in each
group must have alternating sum zero. If the largest and smallest occupied
k differ by at most two, the condition suffices. The three consecutive
counts must be a, a+b, b including zeros, and the left counts are a,b.
At larger spans both valid and invalid divisions can pass cancellation.

Let M be the transition product of r. Solve g = f - M g by reverse order.
The sum of squared alternating totals over roots is

    gᵀGg - (f - g)ᵀG(f - g) = fᵀG(2g - f).

The subtracted terms account for nonroots. A second reverse pass using
addition finds h = f + M h. The span test asks whether fᵀG M³h is zero.
Every term is nonnegative in word counts, even with signed internal
columns. When both tests pass, f - g represents the exact left factor.
A failed span check with successful cancellation returns unknown.

Index construction uses at most quadratic graph work and storage, with
configurable limits on reached pairs and synchronized work. Queries also
depend on option lengths, nonzero entries and integer bit lengths. An
optional query with u empty caches the row fᵀG on this residual for reuse.
Pass work=collections.Counter() to index_paths to collect operations.
Run python3.13 -B -m unittest -v test_trace_verify with this directory on PYTHONPATH.
