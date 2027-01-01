# Uniform sampling when only a few multiplicities occur

```python
from support import Distinct

sites = [(b"", b"a"), (b"a", b"aa", b"bb")]
plan = Distinct(sites, 2, limit=5, cuts=[1], levels=2, rank_limit=8)
assert plan.paths == 3 and plan.distinct == 2
assert plan.support.levels == (1, 2)
index = plan.support.restrict([(1 << 97) | (1 << 98)] * 2)
assert [index.select(i) for i in range(index.count)] == [b"aa", b"bb"]
```

Use [Segments](SEGMENTS.md) arguments and [the same observer protocol](FRONTIER.md).
`plan.waves(observe, randrange)` draws a uniform distinct text in each pending prefix given independent uniform integer ranks. Each returned probe has an original occurrence witness. Every feasible trace is discovered once. A text with many segmentations still gets one rank.

The segmentation determines the path multiplicity f of each text. Set levels to a positive bound s on how many **different positive values** f takes. The compiler verifies this globally. TooManyLevels gives witnessed counts when more than s occur. OverflowError indicates a local deterministic state cap or prefix basis cap was exceeded. Automatic cut selection optimizes the boundary product only. Explicit cuts may help. No fallback changes the sampling law. An empty language has zero distinct texts and support set to None.

Use one 256-bit membership mask per position for restrict. The index counts distinct texts satisfying the masks and selects zero-based ranks in lexicographic byte order. It returns bytes. Internal Support accepts a topologically ordered frontier graph, with vertex zero as start and each edge emitting one byte or nothing.

## How the compiler works

Keep a row of exact path counts after each prefix, including epsilon closure. Lift the row to all monomials of degrees 1 through s+1. A byte transition acts linearly after this lift. At each depth retain a basis of actual prefixes. Inner products are given by (1 + dot)^(s+1) − 1 with positive weights on the monomials. An exact Gram inverse supplies coordinates without materializing the monomials.

At the last layer, evaluating path counts and their first s+1 powers preserves spanning. Any s+1 distinct positive counts give independent power vectors by Vandermonde. Thus the basis exhibits every positive count if there are at most s, and exhibits at least s+1 otherwise. In the former case the polynomial 1 − product over positive counts t of (1 − f/t) is the acceptance indicator. Assigning Boolean final values to the basis therefore computes exact distinct membership for all words.

Transition coefficients can be signed. Apply the byte mask and sum all terms before treating a completion count as a probability weight. Only the count for an actual prefix is used for rank decisions. The cap bounds basis size per layer. Exact rational arithmetic, graph storage, coefficient sizes and temporary rows can still be expensive. At width w a general upper bound on the basis size is binom(w+s+1,s+1) − 1.
