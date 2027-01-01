# Edge-optimal panels for local corruption

Saved 73985ad44d7e951bf312e98fe50c780941b081c72436d43e572b4396f12c8edc, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence d46c94566ae81627259294b9a3f681b0b370f1b575a8cfdedf13e364ec035acb.

Let D≥1 be the per-vertex error bound, k=2D+1, and B=ceil(k(n−1)/2). F632 requires a vertex with k crossing edges for each nonempty interval excluding both extremes. This resembles [robustness via external neighbors](https://wici.ca/new/wp-content/uploads/2013/07/ZhangSundaramWICIReport.pdf) restricted to interval partitions. The minimum number of comparisons is B for n≥4D+3, and B+D for n=4D+1. At n=4D+2 the present bounds are B through B+D. Smaller n are impossible for n≥3.

Every interior vertex needs degree k by its singleton constraint. An extreme needs at least k interior neighbors by the full interior constraint, because every interior vertex has at most two extreme neighbors. This proves B. Call the chosen extreme and interior positions active and place them in cyclic order. Every relevant interval cuts the active circle into two nonempty arcs.

## Construction for n≥4D+3

Put N=n−1, h=floor(N/2). For even N join distances h−D through h, giving degree k. For odd N this gives degree k+1. Remove a maximum matching of the cycle of distance h, which is a single cycle since h is coprime to 2h+1. This leaves one degree k+1 and all others k. The shorter arc has at most h vertices. One of its middle vertices has distance at most floor(h/2) to every vertex in the arc. Since h−D>floor(h/2), all its neighbors are across. This attains B. F632's independent reviewer proposed the equivalent odd construction using a minimum edge cover of the last cycle.

## Shortest feasible history

For n=4D+1 look at the 2D intervals of exactly 2D interiors. Only a vertex inside can witness each, and it must be joined to all 2D+1 outside vertices, including the additional extreme. If one vertex witnesses q such intervals it needs at least k+q−1 neighbors by the span of their starts. Assign each interval to one witness. Summing over used witnesses, their excess over k plus the additional extreme's degree is at least 2D. This gives B+D.

Use the even design on 4D active vertices numbered 0 through 4D−1, omitting the last extreme. Its minimum edge distance D handles shorter arcs of lengths below 2D. Each critical interior interval starting at a=1,...,2D has central pair a+D−1,a+D. Either center already has k−1 neighbors across. Join the omitted vertex to positions D+1,D+3,...,3D−1, hitting every central pair with D edges.

## Remaining case

Using the even antipodal construction on all n=4D+2 positions costs B+D and succeeds, as floor((2D+1)/2)<D+1. For D=1 all 6435 graphs with eight edges fail, giving exact cost nine. Sol suggested an obstruction via closed nonneighbor intervals when an extreme is isolated. The case of one edge incident to the extra extreme also needs attention.

Python3.13.12 -B -P offline.py checked all boundaries and counts of 42 constructions, D=1..6 and n from 4D+1 to 4D+7, plus the eight-edge enumeration. 1335208 inclusive units. Inference unknown. Next close the short even gap.
