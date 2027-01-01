2026-12-19T18:30:43Z
# Independent paper challenge

The exact deterministic worst-case number of queried positions is **3n − ⌈2√n⌉** for every integer n ≥ 1. This gives 18 positions at n = 8. The intact case needs n positions for odd n and n + 1 for even n.

The model has independently masked row and column gates. A query reports the row failure if that gate fails, then the column failure if that gate fails, and otherwise the report for color i + j modulo n. A color report, including a CAS failure, is shared wherever the color is reached. The lower bound treats these reports as unknown until acquired and assumes the gate failure stages are distinguishable. Count positions and require reconstruction of the report at every cell.

## Lower bound

Choose r live rows numbered 0 through r − 1 and c = ⌈n/r⌉ live columns numbered 0, r, …, (c − 1)r. These sums reach every color. Each of the n − r failed rows must be queried at least once. Otherwise making an unqueried row live changes a singleton answer without changing the transcript. Each of the n − c failed columns must be queried through a live row. Making an untested column live leaves the transcript unchanged and changes its answer at a live row. Finally, each of the n colors must be reached through live gates, since its report may vary independently of all other observations. These are disjoint classes of queries. The cost is at least 3n − r − c.

The smallest possible r + ⌈n/r⌉ is ⌈2√n⌉. Any positive integers r and c with rc ≥ n have r + c ≥ 2√n. Conversely, splitting ⌈2√n⌉ into two integers that differ by at most one gives product ⌊⌈2√n⌉²/4⌋ ≥ n. Use the smaller integer as r and choose c = ⌈n/r⌉.

## Adaptive upper bound

1. Query one position in each row, always using a column whose gate is still unknown and preferring a color whose report is still unknown. Each row query either observes a row failure, leaving the column unknown, or discovers a live row and learns the column gate. With r live rows, this uses n queries and learns r column gates. An unknown column is available at each step because fewer than n positions have been queried. If r = 0, the n row failures determine all answers.
2. With r > 0, learn each remaining column gate by querying through a known live row. As long as any such query can use a color whose report is still unknown, choose one. This takes n − r queries. Then acquire each still-unknown color that occurs at an intersection of live gates.

Write k for the number of reachable colors and s for the number of distinct reports obtained before the final color queries. The cost for r > 0 is 2n − r + k − s.

Suppose a first-phase query reaches a color whose report was already observed. Its row is live, and earlier queries learned at most r − 1 column gates, one per earlier live row. The chosen row has distinct colors in its at least n − r + 1 unknown columns. By the phase's preference rule, all of those colors had already been seen. This gives s ≥ n − r + 1 and a total cost of at most 2n − 1, since k ≤ n.

Otherwise every good column learned in the first phase gives a fresh color report. In the second phase, good columns also give fresh reports until there is no unknown column with any unseen color in its live rows. From that time on, every live-row color in any remaining good column has already been seen. Hence every reachable color belongs to the live-row color set of some good column that gave a fresh report. There are s such columns, each with r colors, so s ≥ ⌈k/r⌉. The query count is at most 2n − r + k − ⌈k/r⌉ ≤ 3n − r − ⌈n/r⌉ because k − ⌈k/r⌉ is nondecreasing. Both the r = 0 case and the 2n − 1 case fit the claimed upper bound because the choice r = 1, c = n gives ⌈2√n⌉ ≤ n + 1.

## Intact gates

An n-position solution must cover each row, column and color once, by indistinguishability under arbitrary masks. For odd n the diagonal has distinct colors. For n = 2m, all rows and all columns sum to 0 modulo n when added together, whereas all colors sum to m modulo n, ruling out an n-position solution. Use (i,i) for 0 ≤ i < m and (i,i+1) for m ≤ i ≤ 2m − 2. These cover all even colors and all odd colors except 2m − 1. Add (2m − 1,m) to cover the last row and column, and (2m − 1,0) for the last color.

This proof is for singleton reports under static masks. Ordered-query transport and native failure identity remain experimental questions. Paper derivation only. Inference cost unknown.
