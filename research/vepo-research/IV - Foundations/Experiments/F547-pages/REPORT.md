# Arbitrary two-bit pages cannot eliminate a per-chain cost

Saved 230c7ffb86c5c84fce38bbcc8a453c503adb2b5a73036101223f1d99826e9853, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence cec4df3a7ca44e0cccf86c65b195532ee5606531c2d52f17e1f3d2b69336011c.

There are d independent chains each of even length L≥2, n=dL indices in total. Flag any same-chain pair A_i=B_j=1 with i≥j. A representation partitions the 2n raw bits into n disjoint pages of two, allowing mixed sides, nonadjacent sites and mixed chains. Choose the layout and read whole pages adaptively, demanding deterministic exactness. Optimal worst cost is n/2+d. Simply dividing the n+d individual inspection cost of F534 by two underestimates the effect of layout.

## Proof

For each chain pair consecutive A bits into pages and likewise for B. Scan A pages from the high end. Upon finding the greatest A mark, test B pages through that index. A chain costs at most L/2+1 pages. This gives the upper bound.

Use the [multilinear polynomial approach to Boolean functions](https://web.vu.lt/mif/s.jukna/boolean/Nisan-Szegedy.pdf) with a grouped support count. Any deterministic decision tree is the sum of its accepting path indicators, products of queried literals. Thus every nonzero monomial in the unique multilinear representation touches at most the worst number of queried pages. For any threshold i on each chain, retain the A suffix from i and B prefix through i, setting all other bits to zero. The remaining chain function is an AND of two ORs, so its full monomial has coefficient ±1. The global OR over disjoint chains also has a nonzero full monomial on this restricted support, hence the same monomial in the unrestricted function.

Choose each i from 1,2. Only A₁ and B₂ change membership per chain and these memberships must be opposite. Add an edge between these two sites on each chain and include all page edges incident to a varying site. This gives alternating even cycles, allowing parallel edges, and paths with fixed-membership endpoints. Assign alternating membership around every cycle and along each path starting from one fixed end. Only the last page edge on a path might fail to split. Consequently at least d pages split, since each path has one more page edge than chain edge and cycles have equal counts. The support has n+d sites, so hits at least (n+d+d)/2 pages. Sol independently proved the restriction and path argument.

## Evidence

Python3.13.12 -B offline.py reproduces first.txt. Presummed 1109220 units inclusive. All 105 pairings for each of two systems on eight bits, exact unrestricted adaptive page depths by recursion over partial states and all binary threshold choices. For one chain of four only four layouts cost three, the rest cost four. For two chains of two all cost four. Inference unknown. This excludes replication, coding and arbitrary summaries. Next test whether pages of capacity b still force a full additional read per independent chain.
