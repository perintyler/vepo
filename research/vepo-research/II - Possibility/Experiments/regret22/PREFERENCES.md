# Measuring the impact of proposed edit rules

This Python 3.13 experiment answers a question about a family of optimization tasks. If each edit independently gets benefit +1 or −1, how many preferences lose each possible amount of optimal score after a proposed rule is added? The count treats every preference vector equally. It does not estimate user behavior.

From research/possibility run python3.13 -B -m unittest test_preference -v or try

    from preference import Preferences

    p = Preferences(3, [(-2, 3)])
    assert p.score(0b011) == 1
    assert p.least(0b011) == 1
    assert p.loss([(-1,), (2,)]) == {0: 6, 1: 2}
    assert p.loss([(2, -3)]) is None

## Interpretation

Variables are numbered 1 through n. In the base system each pair (−i,j) means edit i requires j. Use the implication subset of a line-edit model only after proving it captures every intended rule. Omitting a nonredundant ternary constraint changes the question. Neither lexical consistency nor a large score certifies the resulting software.

A set bit at index i−1 in the preference mask rewards i. An unset bit penalizes it. Scores add over selected edits. The maximum equals the number of positive signs minus the minimum Hamming distance to a feasible edit mask. The method least returns the smallest integer mask attaining that score. In the example, selecting just 1 ties selecting all three edits. Adding 1 requires 2 breaks the tie without costing score on this preference.

Each inner tuple to loss requires all listed literals. Positive means selected and negative means absent. The outer list takes their union. For equality of i and j, pass [(i,j), (−i,−j)] with ordinary ASCII minus signs in code. For a disjunction of literals use singleton tuples. An empty outer list admits nothing, as does any list with no feasible conjunction. In those cases the method returns None. An empty tuple admits everything. A histogram includes each preference once regardless of how many alternatives attain its maximum or overlap. A zero-loss entry can include changes to the winning mask.

## Why this works

The compiler splits disconnected components and adds their optimal scores. It branches on one edit at a time inside a component. Selecting a pivot also selects every reachable edit. Excluding it excludes every edit that reaches it. These two cases exhaust the possible masks. Both leave exactly the induced implication problem on the other variables. Score addition and pointwise maximum operate on an ordered decision diagram with integer edge offsets. Normalizing the low edge to zero shares functions differing only by a constant. The order argument permutes sign tests, leaving bit numbering unchanged.

For each conjunction propagate the required bits in both directions. Overlap means conflict. In the original diagram set all required-on signs to positive and all required-off signs to negative. The union of a feasible set with the required-on closure, followed by removal of the required-off closure, stays feasible. Under modified signs this strictly improves any violating mask. Every satisfying mask received the same bonus of two per originally negative required-on sign, so subtract it. Take the pointwise maximum across conjunctions. Pair this root with the original root, carrying their offset difference down matching sign branches. Merge counts of identical states and multiply by powers of two for skipped signs. Equal residual functions finish immediately.

For least, the intersection and union of two optimal closed masks remain optimal by additivity. Thus the intersection of all optima is their least integer mask. Flipping one positive sign strictly lowers the score exactly when the bit is in every optimum. Closing those positive bits under reachability gives the least mask since any remaining selected bits would be negative and removable together.

## Limits

Up to 96 bits, 10,000 implication entries, 256 conjunctions and 2n literals per conjunction. Limits controls diagram size including terminal, construction calls, cached entries, histogram transitions and live histogram states. Exceeding an operation or storage limit raises OverflowError. No partial result is returned. Cache flushing may increase work. Query-specific diagram nodes are discarded after every call. Use one query at a time per object. The budgets are logical counters, excluding input materialization, arbitrary iterable behavior, integer widths, Python overhead and elapsed time.

The base_nodes and base_calls attributes record compilation. last_work gives additional allocated nodes, construction calls, histogram transitions and peak live histogram states for the most recent loss query. Both compilation and queries can be exponential. On independent pairs, testing all source signs before destination signs can leave a different residual function per source assignment. Try interleaving corresponding signs. For one objective, ranked in closure.py can use a single flow. For many new hard links it can also be cheaper to recompile the revised implications than to expand a disjunction, especially when the new links force many bits equal.
