# The exact read and write frontier for the seven-revision trace

Saved e834a50666ba34435ccfd0cf2e4f54222eb27c30a38e85c01499c6e62a633c46, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence e01826716566e54101bb44f94964a1e300f50923ffe9ca2daf0f3fca69133c40. Use the 21 saved additions of F421, all 28 contiguous revision windows weighted equally and a stable F420 placement, width 28, degree nine. Minimize total second reads subject to complete recovery and a peak of w exclusive write waves per individual revision. The optima for w=1,2,3 are respectively 700,556,396. Each additionally pays 28 first reads per window. These are logical counts under [bipartite edge coloring](https://mathweb.ucsd.edu/~gptesler/154/slides/154_graphcoloring_20-handout.pdf), conditional on these windows and update boundaries.

## Geometry

A window occupying k groups needs 9k minus the number of edges induced by them in the original pairing graph. Recovery by this adapter requires a forest, so at least 8k+1 addresses. The entire trace therefore uses at most three groups by the quota, and at least three by total size. A three-vertex path realizes the minima 9,17,25 for single groups, adjacent pairs and all three respectively.

At one wave, every revision must occupy all three groups. Select groups 0,15,1 in path order. For the central group take offsets 2..8 which avoid both internal edges. On the leaves use offsets 0..6. There is no within-revision write conflict and all windows cost 25. This improves the role layout in F421 at no additional waves.

At two waves each revision occupies at least two groups. A window pays below 25 only when all its revisions use the same pair. No run of one pair can exceed five since six fill all eighteen positions, forcing the remaining revision into one group. Convexity of the triangular numbers gives at most 15+3=18 such windows by splitting lengths five and two. The lower bound is 18·17+10·25=556. Use three revisions (2,1,0), two (1,2,0) and two (0,1,2) on the path, with leaf offsets avoiding internal edges. Sol layout422 independently identified these counts and the run proof, but overstated the full-window cost by one.

At three waves a single-group run has length at most three so at most 13 windows touch just one group. At least three windows touch all three. The full window does. If one of the length-six windows uses just two groups, the length-five window at the other end must use all three. Otherwise the overlap of four revisions needs twelve positions in just one shared group, or both windows use the same pair and cannot cover the entire trace. The other length-six window then also uses all three. Thus total ≥28·17−8·13+8·3=396. Fill successive path groups with runs of three, three and one revision. All bounds are tight.

## Evidence

Python3.13.12 -B -P corrected.py with saved research/foundations on PYTHONPATH reads the frozen F421 manifest and verifies actual decoder results and exclusive wave counts. No native replay required. The initial lazy generator captured the wrong group and stopped at the write assertion, preserved with AMENDMENT.md. 40040 units with replay and 1000 in the original attempt. Inference unknown. Next test online placement where future transactions are unavailable.
