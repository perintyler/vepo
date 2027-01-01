# Sharp synchronization cost of independent checks and writes

There are n independent files with an initial exact check each. Write i awaits checks R_i, including i. There are no other constraints before the first writes. Later transactions on each file may proceed independently along that file's chain, including reverts. Count D = Σ |R_i|, the number of required check-before-first-write pairs including the n mandatory pairs. All ideals must have adequate reports as in LIBRARY.md. A write in one ideal whose own check is missing in another forbids a common report if the change is still present.

**Theorem.** For 1 ≤ b ≤ n bits the minimum D is the sum of squares of b balanced block sizes summing to n. The only minimizing relations, up to permutation, require each write to wait for all checks of its own block and no others. This holds for arbitrary static reports. The same cost suffices for union-compatible reports.

Send one bit per block saying whether any write started and completed its first atomic change there. That certifies every check in the block. Bypass exactly those checks in the continuation and union reports by OR. This uses D equal to the stated sum. Block coordination can be implemented by a barrier. D counts ordered pairs, not messages or graph edges needed to encode a barrier.

## Incompatible interruptions

Draw i → j for j in R_i. For every integer k ≥ 1 we construct a clique of incompatible ideals of size at least

    2^F,     F = ((2k+1)n − D)/(k(k+1)).

For any subset of first writes take the minimal cut containing them, with just their prerequisite checks and no later operations. Fix a pivot i of minimum half-degree d, half of indegree plus outdegree, loops counted in both. Let S be its in-neighbors and T its out-neighbors, both including i.

* Recurse outside S, performing no other writes. The pivot check is absent.
* Recurse outside T and also perform write i. This adds checks only in T.

In either branch take the indicated writes' minimal cut in the full instance. Dependencies outside a child do not affect conflicts inside it. Across branches write i conflicts with the missing check. Thus the two clique sizes add. The empty graph gives one cut.

For a deleted set A the number of arcs lost equals the sum of its half-degrees plus half the number crossing the cut in either direction. Averaged across S,T the number of vertices lost is d. Arcs lost average at least d² + |S △ T|/4, since every asymmetric pivot neighbor contributes a crossing in one branch. The mean decrease in F is at most

    ((2k+1)d − d² − |S △ T|/4)/(k(k+1)) ≤ 1.

For integer d the quadratic is maximized at k and k+1 among integers. For half-integral noninteger d the possible excess of 1/4 is canceled by at least one asymmetric neighbor. Induction and arithmetic mean ≥ geometric mean prove the claim. Choosing k=floor(n/b) gives D ≥ (2k+1)n − k(k+1)b, exactly the balanced sum. Also log₂ clique size ≥ n²/D by choosing k=floor(D/n) and using the secant of 1/x between k and k+1.

**Rigidity.** Equality at the balanced cost with at most 2^b labels requires equal child potentials, equality in the averaged loss and tight children. At integral d, both deleted sets coincide and have no crossing edges. Every member must have half-degree d and the set has size d, so it is an isolated complete block of size k or k+1. At nonintegral d equality requires d=k+1/2 and exactly one asymmetric neighbor. Then S,T are nested with sizes k and k+1. The larger has no crossing arc and the smaller has just one. The extra vertex has only its loop and one arc to or from the pivot. Its half-degree 3/2 forces k=1. The two losses of F would then be 1/2 and 3/2, contradicting equal child potentials. Recursing therefore removes complete blocks only. Their number must be b.

The clique bound also lower-bounds the number of distinct unions of rows of every reflexive Boolean matrix with D ones, by sending the union of the required rows. For Boolean row-space cardinality see [Breen and Hume](https://ouweb.tntech.edu/cas/pdf/math/techreports/TR-1999-3.pdf). Here we bound even arbitrary selectors that need not be row unions, and characterize the extremal check placement for whole bits. No claim of priority.

## Evidence

Run python3.13 -B -m unittest test_syncprice. balanced constructs the plan. clique counts one recursively certified family with memoization and a state cap. It need not find a maximum. For all 4,165 reflexive directed relations through four vertices, checked the clique against an exhaustive least cover of minimal cuts by recovery masks. A mask for a minimal cut also covers any extra checks with the same writes. The clique missed the static minimum in 486 cases. All 19 relations meeting the cost bound for their certified bit width were balanced blocks. Tested bounds and rigidity on 2,500 further seeded relations through 16 vertices.

At d6036f206787580a4b0f6d8548b43e1579589ecf separate the 1,756 exact edits into 432 independent file chains, introducing one absence check per file. Verify the recombined function equals the chronological one with 425 final files. Commit atomicity and interruptions have changed. All original within-file operations remain. For each of nine budgets the recursion certified exactly 2^b incompatible cuts and five sampled cut recoveries composed exactly.

| bits | required pairs | added pairs | largest block |
| ---: | ---: | ---: | ---: |
| 1 | 186,624 | 186,192 | 432 |
| 7 | 26,662 | 26,230 | 62 |
| 8 | 23,328 | 22,896 | 54 |
| 13 | 14,358 | 13,926 | 34 |
| 64 | 2,928 | 2,496 | 7 |
| 432 | 432 | 0 | 1 |

One global barrier minimizes bits at high dependency cost. Eight blocks eliminate 163,296 ordered pairs while keeping one byte per report. This comparison includes neither execution time nor barrier enforcement costs.

Sat Dec 19 22:05:54 UTC 2026 parent 93ff64f660e013c1ab0ba28f430d7e64ca4ef474e5a4a587fb8eef01032365dd new fd10cbefce702b8d257a21f76b1804316d3eafec16c7de19ea904305d04aa943 op 3408. Clean CLI MCP 2bb27f6. Verified 454 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 472 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol syncprice_review independently obtained the integer bound by entropy. Next investigate costs with nonuniform weights or asymmetric precedences.

Evidence manifest SHA-256 5ce8ac2ab3e7d39676c71a28900a8677e081886b398b3b884495c59616627e6d.
