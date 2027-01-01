# A transition threshold at four dependencies

Vepo reference be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. Costs are *individual file state changes*, from all present back to all present. An intervening sequence of single toggles can serialize any change between queried masks without losing any useful trace. Count every toggle, allow any number of query configurations. Use the masks109 universal requirement of all traces of weight zero, one and two on each d-set. Its sufficiently large independent hard ensemble lower bound transfers to this objective too, because any realized successful path on the hard instance has to contain such a family.

For n≥d, let T(n,d) be minimum cost. Then

* T(n,0)=0. For d=1 or 2, T(n,d)=2n.
* T(n,3)=6n−O(1).
* For any fixed d≥4, T(n,d)=Θ(n log n), even with arbitrary unaligned transitions.

This extends the separation question related to [separation dimension](https://web.math.princeton.edu/~nalon/PDFS/sepdegree3.pdf). Permutation prefixes can separate two disjoint pairs. Here a column may switch arbitrarily many times at unrelated positions in a common schedule. Our lower bound handles this freedom directly. No priority claim.

## Lower bound for four

Represent the schedule as a word of column toggles. A column's bit at a cut is its count so far modulo two. At least half the columns have ≤r=floor(2T/n) toggles. Take two disjoint sets of q=floor(n/4) such columns. Color each cross edge by the binary word of its two columns' toggles in chronological order, distinguished left versus right. There are fewer than C=2^(2r+1) colors.

If q>2C² there is a monochromatic rectangle. Indeed at each right vertex count equal-colored pairs of left neighbors. Summing and using convexity gives at least q(q²/C−q)/2. With no rectangle each left pair and color contributes at most once, giving at most C q(q−1)/2, a contradiction.

All four cross edges of this rectangle trace the same monotone path of two toggle counts. At any global cut take the two left counts a,b and the two right counts c,e. All four points in {a,b}×{c,e} lie on that same path, even though the edges can be at different positions on it. If both pairs of counts differ, the Cartesian product contains incomparable points, impossible. Therefore one side has equal counts, hence equal bits. A trace choosing one left and one right column is impossible on these four. Extra positions can be required present when d>4. Consequently q≤2C², forcing T=Ω(n log n). The monotone-path argument is a small Lean target.

O(log n) universal masks suffice for any fixed d by the cover-free construction in masks109. Arbitrarily order them and change at most n files between consecutive masks, including boundary states. This matches the lower bound. Any sparse design technique saving configurations must also account for switching cost.

Sol independently proved a weaker Ω(n log n / log log n) bound by counting coarse transition records. Its displayed binomial in CHALLENGE.md has a formatting error. The intended count is binomial(B+k,k). The monochromatic rectangle removes that gap.

## Fewer dependencies

Each candidate needs to be absent once and restored for d≥1. Toggle all columns in one fixed order, then again in the same order. Every pair sees all four patterns. For triples, pulse each file absent then present individually, make all absent, pulse each present then absent, restore all. This uses 6n changes.

For the nearly matching lower bound, every column has an even count. In any large enough set with the same count k∈{2,4}, color each ordered-by-index pair by its binary toggle projection. The finite Ramsey theorem gives three columns A,B,C with identical projections on AB, AC, BC. The number of colors is at most 70, so this only costs an absolute constant in the lower bound.

Split their common lattice path at visits to the diagonal. At each such coordinate s all three reach count s before any exceeds it. Otherwise some cross projection would skip (s,s). In a segment of length h per column between successive diagonal visits the path stays strictly on one side internally. Reverse the three labels if necessary to put A ahead of B ahead of C. Let f(j) count the A toggles in this segment before the j-th B toggle. The same function holds on BC and AC. Then f(j)>j for j<h, f(h)=h, and f(f(j))≤f(j) by transitivity of chronological precedence from A through B to C. Thus f(j)=h for all j. The segment consists of the three complete column blocks in order, possibly reversed.

The middle column B can differ from both others simultaneously only in its own block, with A and C at opposite endpoints. To see B alone absent the segment must have even length h≥2 and start at an even count. For B alone present it must have even length h≥2 and start at an odd count. Visiting both requires at least two other odd-length segments because the total is even. Thus k≥6, contradiction. Only a bounded number of columns can have fewer than six toggles. This asymptotic proof makes no practical assertion about the size of the Ramsey constant.

## Checks

Python 3.13.12, run python3.13 -B test.py. Two identical passes. Exhaust all 90 and 34650 triple words for k=2 and 4, with respectively 6 and 54 homogeneous words. None realize both distinguishing middle traces. All 4706 monotone paths with equal counts 1 through 7 pass the rectangle check. Construct and verify the two- and three-column rules through n=24 and four-column permutation controls for n=5,10,20,32 with seed 110. These latter controls expose many configurations and are not minimum tours. No Vepo operations. Next characterize the configuration-versus-transition tradeoff.
Evidence manifest SHA-256 4b92ebf96942faf994f3308dceb721de70b9cbbc6f2bab8479af49652b019f43.
