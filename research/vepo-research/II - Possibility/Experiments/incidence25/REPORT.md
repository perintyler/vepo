# Crossing outages with at most two dependencies per path

Round 7 transfer, verified manifest 05045ac33fe17bb3343ebd600ebda6d5dbd310e83aae297bdaf0b34be0c45744. Use Foundations' known M distinct nonempty footprints on n paths, one stable outage or absence, anonymous erasure on any intersection, otherwise all requested named stable independent labels. Count requests and requested path occurrences, including failed requests. Assume each path belongs to at most two footprints. This permits many crossings.

## Two strictly crossing footprints

Let A,B have nonempty intersection of size c and both exclusive parts nonempty. Let d paths lie outside their union. The exact optimal costs are

| Schedule | Minimum worst path occurrences |
|---|---:|
| Two adaptive requests | n + max(0,d−c) |
| Three adaptive requests | n |
| Three fixed requests | n+d |

Two adaptive requests are necessary and sufficient. Ask for everything outside B. On erasure A is known, so read everything outside A. On success ask B. A second success means absence, and a second erasure means B and its readable complement has already returned. For necessity an all-erasure transcript is impossible because some labels are always readable in either loss world. Three states therefore require all three other response words, with absence taking both successes. Up to renaming, A causes first erasure and B second erasure. Thus every path outside B must be requested in the first query, and every path outside A in the continuation after erasure. Their combined sizes are n+d−c. Absence needs n. This proves the first row.

With three adaptive requests ask A minus B first. On erasure read outside A. On success ask B, then the d outside paths regardless of that result. No request repeats a path and absence needs n. In a fixed scheme an exclusive A path needs a test avoiding B and an exclusive B path needs a different test avoiding A. An intersection path needs a third test hitting both. Each of d outside paths must appear in both exclusive tests. Request the three parts with those d duplicated, giving the final row. These claims concern a two-footprint universe. They require no outside failures and no assumption that a parser or stored digest actually avoids a provider read. The Director owns native comparison.

## Arbitrary crossing pattern at incidence two

On any branch with N candidate states including absence if still possible, project each path to the candidates that would erase it. Treat pairs as undirected edges, singletons as loops. Ignore empty supports. Only absence can be isolated. A test erases on the union of its chosen supports.

A component with a loop realizes every size from zero through its order by growing a connected prefix from the loop. A loopless component realizes zero or anything from two through its order, starting with an edge. A loopless two-vertex component would make the two candidate footprints identical, impossible even after projection. Summing component ranges gives every size from two through the supported count. Indeed two intervals starting at two with lengths through at least three combine with their zero choices without a gap, and adding loop components preserves this. One can recover component allocations by integer interval sums or a polynomial table of attainable totals. Each chosen path can add a new vertex.

For N≥4 choose floor(N/2), using at most that many paths. For N=2 use a distinguishing path. For N=3 use any path of nonempty support, which hits one or two. This proves exact adaptive diagnosis cost ceil(log₂(M+1)) by matching the all-zero binary information bound. Each query costs at most the smaller branch size. Along every branch those sizes telescope to at most M. A final read of the known readable complement recovers all payloads, within n+M total path occurrences.

**Worst case including labels for M≥1 is exactly max(2,1+ceil(log₂ M)) requests.** Diagnosis then read proves the upper bound except at powers of two. For M=2^k≥4 split off exactly half the losses. On erasure absence is excluded, so finish with k−1 diagnosis queries and one read. On success recurse with half the losses plus absence. For two losses choose their order so A minus B is nonempty. The two-query procedure above still works. For one loss ask its footprint and complement. This sharper depth bound need not preserve the volume guarantee, as the crossing table shows.

For necessity take M singleton footprints. Two distinct losses cannot share a penultimate state. Neither singleton path could have been read earlier along a common transcript, and a distinguishing final erasure would suppress the other path's label. Thus M≤2^(b−1) for depth b. One loss plus an outside path can require two queries. These are worst cases over families with enough paths. Individual families may be easier.

## Boundary at incidence three

Take seven Fano points as losses and seven lines as paths incident to three losses apiece. With absence this gives eight states. A single line hits three and any two hit at least five, so perfect three-query diagnosis is impossible. Test one line. A hit leaves three points separable by singleton projections. A miss leaves four points plus absence with incidence two. Four queries suffice. The small solver also found a four-request labeling strategy of worst volume seven. This refutes a simple extension of the exact information bound.

Compare [Gonen, Langberg and Sprintson on group testing over general set systems](https://arxiv.org/abs/2202.04988). Here the special promise bounds vertex frequency and the observation demands fresh acquisition of all readable labels under erasure. No claim of priority. A fresh Sol reviewer independently derived the graph proof, sharpened worst-case depth, and supplied the Fano obstruction. The lead derived the volume tradeoff.

## Checks

All 717 nonempty incidence-two families through four paths were checked against depth-three minimax and fixed subset searches. All distinct supported loop-and-edge subsets yielding distinguishable losses through five graph vertices were exercised with both adaptive strategies. Seed 183 added 100 samples. Total 29,428 cases and 349,160 simulated worlds. The validator searches small unions explicitly instead of relying on the constructive component lemma. The minimax uses all-zero histories and readable-bit coverage. It also confirmed 35 crossing-region size profiles through six paths and the Fano depths. 91,942 memo states overall. The depth-two volume warning in AMEND is realized when d>c+M. Three adaptive requests remove the overhead.

Unchanged vfr-1219-possibility 898b30bde1129ac05ee2c715f50d5d7e2a99cebdb1adfa90965b6039d8118894, Git d6036f206787580a4b0f6d8548b43e1579589ecf, clean Vepo 2bb27f6. No new configured build, native outage, timing or paid work. Inference unknown. Python 3.13.12. Run shasum -a 256 -c EVIDENCE.sha256 then python3.13 -B validate.py | diff - validate.txt with pipe failure propagation. Manifest d55df299adc02bfd3d5262b17e283c8e1e6b156ec1a0f559368c6aed0bd6bf10.

Next quantify the Pareto boundary between volume and depth beyond two losses, particularly when the unavoidable erasure waste can be amortized across repeated evaluations.
