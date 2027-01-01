# Pruning a repeatable library of rearrangements

Run `python3.13 -B research/delta-algebra/test_orbit_plan.py -v`. Each operation p is a permutation of n positions. The output at i equals the input at p[i]. Admit any finite sequence of operations, including empty. Input symbols range over q letters. A client can test any relation on at most k positions for all possible outputs. This omits intermediate states, selected history, operation count and individual operation identities.

    cycle = (1, 2, 0)
    flip = (1, 0, 2)
    kept = minimize(3, 2, 3, [cycle, flip])
    assert kept == (0,)
    assert distinguish(3, 2, 3, [cycle], [cycle, flip]) is None
    witness = distinguish(3, 3, 2, [cycle], [cycle, flip])
    assert witness.side == 1

Witnesses give a concrete input, an ordered tuple of positions, a wanted output tuple and the side able to produce it. Side zero is the first library. Every retained subset preserves all observations, including when composed with independent selections of output positions and constants. The greedy selector returns indices and makes a final redundancy pass. It need not find a smallest library.

## Why it works

Arbitrary repetition generates a finite group, since powers supply inverses. Consider at most q−1 disjoint nonempty blocks of positions, covering at most k positions altogether. Treat each block as a different color. A group moves every point in all blocks simultaneously. Compare the partitions into orbits by graph search on these configurations, using only the supplied generators. One representative per shape of block sizes suffices, since color names can be reassigned. Equal-size blocks remain distinct and ordered.

A generator crossing an orbit of the other library gives a witness. Color its image blocks with their respective colors in the input and all remaining positions with the reserved letter. Asking for those colors on the original blocks forces an exact block mapping by their sizes. If neither side crosses, both groups have the same orbits.

Conversely, a uniform group element sends a configuration uniformly within its orbit. For an arbitrary fixed input, an output pattern without the reserved letter therefore has probability determined by that orbit. Expand each requirement of the reserved letter as one minus the sum of requirements of other letters. This expresses every tested probability using those same orbits. Thus agreement of possibilities on all inputs also implies exact agreement of joint probabilities under uniform sampling of group elements. A finite random walk over operations need not be uniform.

For fixed k there are O_k(n^k) configurations. Above k+1 letters no more colors are needed. The graph search uses one generator action per configuration and generator, apart from validation and witness extraction. Explicit configurations can be expensive at high width. This module changes no production code and makes no claim about arbitrary substitutions or correlated choices.
