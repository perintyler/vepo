# Physical sharing charges an integral vertex cover

Saved eff130ce739e5ab8aa765a6e160efd1e3fa92c1197a02b1d3e234288846fc7d9, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 0d0cdd266395aa0720ac2228b6b1d02de474d7339fee45991db627f76605e61e.

For each oriented edge (h,l) in a finite loopless graph without isolated vertices, make one independent chain. Partition its ordered pairs into four nonempty consecutive chunks. The middle two chunks have their own private page per side. At h put high A in the outer page and high B in the inner. At l put low B in the outer and low A in the inner. A vertex has just these two pages across all incidences. Assume capacity fits. Detect any same-chain marked A at or above a marked B. Deterministic worst two-batch page count is

    3|E| + |V| + minimum vertex cover size.

This is a reduction from vertex cover to optimal page scheduling even though the software relation has no cross-chain interaction. The [node-query setting](https://arxiv.org/pdf/1510.08267) permits site observations. Here the physical groups bind otherwise separate decisions. Matching alone underprices a triangle by one. The prospective qualification about equality only for bipartite graphs is too strong. A triangle with one pendant edge has matching and cover both two.

## Achievability

Buy every outer page. On each edge choose one covered end, say high. Also buy A of chunk 3. Two signs witnessed there or on the outer pages imply a conflict. On no marks buy both sides of chunk 2. On only a low B mark buy A on 1 and 2. On only A marks buy B on 2,3 and if needed 4. In this last case the inner page is in the cover. Reverse order and exchange signs for a low choice. This spends three private or uncharged-to-cover reads per chain plus the two vertex terms. A three-chunk chain with only high end present can choose the absent low end at no cover cost, and conversely. A chain with neither end present simply costs three.

## Necessity

Restrict to a single free pair in each chunk. Given the first batch, on any safe partial reply every relevant unread site must be included in the final batch. A completion pair differing only there witnesses that obligation, with all other chains completed safely. Choose a safe reply separately per edge, possible even on a shared page since the bits are distinct.

If any middle A is bought, mark every bought A. When A4 is unbought also mark B4 if bought. All bought B1 through B3 are zero. Each of B1 through B3 must be read since its A may be marked, and all other unknown bits may be zero. Both high bits must be read. If neither bought, the free diagonal forces both. If exactly one bought it is marked. Thus both endpoints are touched, high twice, with at least three private pages counting the initial A. Reflect for a bought middle B. If neither middle sign bought answer all zero. All four private pages are necessary and both endpoints touched by their diagonals. Globally every vertex is touched, and doubled vertices cover every edge except possibly those spending four private pages. Adding one vertex per such edge yields a cover within the excess charged. The argument for missing ends just drops their diagonals and the doubling demand on their edges.

Sol independently derived the same price by counting eligible skips, see review.md. Python3.13.12 -B offline.py checks the local obligations by singleton flips, and enumerates all 16384 path and 262144 triangle first batches under this adversary. Minima ten and fourteen. Counts in first.txt are lower certificates, not optimal continuation costs for every batch. 1209302 inclusive units in local mask and aggregate transcript checks. Inference unknown. Next implement cover-guided acquisition with separately checkable savings.
