# Maximizing flexibility at a guaranteed score

The frontier solver returns one independently switchable menu for every attainable number of switches. It maximizes the worst score over the entire menu at that dimension, then chooses the smallest (high, low) integer pair. A score floor selects the largest dimension whose guarantee suffices.

In Python 3.13 from research/possibility

    from floors import Budget, frontier, at_least

    edges = [(-i, j) for i in (1, 2, 3) for j in (4, 5)]
    work = Budget()
    profile = frontier([0, 0, 0, -1, -1], edges, budget=work)
    assert [m.guaranteed for m in profile] == [0, -1, -2, -2]
    assert at_least(profile, -1).optional.bit_count() == 1
    assert at_least(profile, 1) is None

No switch credit can select the best answer at floor −1. Beating the zero-switch menu needs credit at least one. Beating the three-switch menu needs credit at most one half. The frontier includes this answer even though it lies below the line between the other two.

## Source example

    from line_edits import compile_family
    from menus import count_snapshots

    family = compile_family({"a.rs": b"fn a() {}\n"},
                            {"a.rs": b"fn a() {}\n", "b.rs": b"fn b() { a(); }\n"})
    table = frontier(family.gains, family.clauses)
    chosen = at_least(table, 0)
    assert count_snapshots(family, chosen) == 2
    assert chosen.select(chosen.optional) == chosen.high

See EDIT_SEARCH.md for acquisition and the lexical observation. Use only rules whose scope and meaning fit the application. No proof of compilation or program behavior follows. See MENUS.md for bit numbering, materialization and distinct-source counting. The solver optimizes edit dimensions. Different selections can still give equal bytes.

## API

Use on and off masks to pin edits throughout. The optional anchor must be selectable in the menu. Infeasible pins or anchor yield an empty tuple. Invalid input raises ValueError. An implication (−i,j) requires j when i is selected. Additional mixed ternary clauses are accepted only when certified by the binary implications. To falsify one, all its negative variables must be on and all its positive ones off. This is impossible precisely when some negative variable reaches a positive one. If a certificate is unavailable, the scalar menu optimizer supports a general mixed-clause fallback. Dropping uncertified clauses is unsafe.

Profile index k has exactly k independent switches and credit zero. Guarantees are nonincreasing since fixing one switch cannot lower a guaranteed minimum. Thus at_least performs binary search. It returns None for an unreachable floor. Reuse a computed profile for multiple floors.

## Algorithm and limits

The compiler collapses strongly connected components for reachability and propagates bitsets through the resulting DAG. For an undecided pivot consider three cases. Fixing it on forces all successors on. Fixing it off forces predecessors off. A free pivot forces strict predecessors off and strict successors on, and is forbidden inside a nonsingleton component. Reject cases conflicting with the anchor. The remaining undecided set is a sufficient cache key. Each component of its undirected comparability graph can be optimized independently.

Encode each objective as its guarantee times 2^(2n) minus the packed mask (high above low). This makes ordinary integer comparison exact, even for negative guarantees. Independent components have disjoint edit bits, so encoding commutes with addition. A component pair therefore needs max-plus convolution. Split each array into disjoint runs of nonincreasing first differences. For any run pair an optimal split of t additional switches selects the t largest marginal values from both sequences. Merging in decreasing order gives a valid prefix of each. All index pairs occur in some run pair. Taking the best result for every total is exact, including tie-breaking. For lengths m,n split into p,q runs, evaluate qm+pn−pq candidate sums. This can be quadratic. Bit complexity depends on the sizes of the encoded integers. Compare [capacitated dynamic programming](https://arxiv.org/abs/1802.06440).

The number of residual sets can be exponential. The solver accepts up to 2,000 variables and 10,000 clauses. Budget counts residuals, cached output entries, candidate sums, input entries scanned for runs, selected graph steps and hits. Defaults limit states to 25,000, labels to 150,000, recursion depth to 256, and graph steps and convolution candidates to five million each. A budget stop raises OverflowError. Counters exclude some operations, temporary allocations, bit widths and elapsed time. Use fresh counters per independent computation. Test with python3.13 -B -m unittest test_floors -v.
