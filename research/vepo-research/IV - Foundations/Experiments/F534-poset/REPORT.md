# Sequential freedom versus a shared deadline

Saved 6eefac09514e9cb968959b1a07c4f619721d382a69c93b0c411ff794a1ee0e42, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 508cd8a05047b1acf9656648c67fd0740b84cc4fec836b423d82aa09303b8323.

On m elements of a finite partially ordered set P, require that no changed A_i and changed B_j have i≥j. A site read returns one changed bit. For unrestricted deterministic feedback the exact worst-case cost is m+width(P).

Indeed take a maximum antichain W. Restrict all sites outside W to zero. On W only disjoint matching edges remain. An adversary sets the first queried endpoint of each edge to one and the other to zero, forcing both reads. Every outside matching edge must still be touched. Conversely process a current maximal index i, querying A_i. If unchanged, discard i as B_i cannot interact with any other remaining A. If changed, test all B at or below i. Stop on a conflict or discard this entire principal ideal. In the latter case no discarded A can interact with any remaining B. There is one extra read for each positive choice i, and these choices form an antichain. This exact answer connects direct verification with the classical order width measured by [Dilworth's theorem](https://trotter.math.gatech.edu/papers/65.pdf).

## A failed decomposition

F533 suggests partitioning into chains and adding their deadline costs. This lower benchmark can be too small. Take elements numbered 1 through 6 with 1<2<3 and 4<5<6. Two disjoint chains cost eight in two batches. Add the single relation 2<4 and its transitive consequences. Width remains two and the partition into triples remains, yet cost rises to nine. Making the order total lowers it again to eight.

For an eight-read schedule on the fork, F533 forces two sites on each side in the first batch. It must touch four different indices and each opposite endpoint on those indices must become isolated on the zero branch. Otherwise at least five sites remain relevant and cost exceeds eight. Thus the first A indices form an upset and the B indices a downset. The latter must be {1,2}. The former can be {3,6} or {5,6}. With {3,6} mark A₃ alone. Its B₃ is mandatory and both middle pairs at 4,5 remain fully relevant. With {5,6} mark both. B₅,B₆ and B₄ are mandatory and the pair at 3 remains fully relevant. Both cases need five further reads. Nine suffice by first reading B at 1,2,4. The remaining B sites and, depending on the answers, A sites fit in six, since with any B marked the A sites above it become mandatory, removing their incident edges. The last assertion also follows by the exact search.

## Controls

Python3.13.12 -B offline.py reproduces first.txt, 195340 presummed units per pass, 390680 including replay. Every batch with at most three first sites per side was considered. Larger ones cost ≥m+4 by F533. Sol proposed a five-element chain as a smaller obstruction. That argument overcounted edges incident to mandatory sites, which can never be the first reason for failure. Query A₅,B₁,B₂ first there to achieve seven. Four exact optima 7,8,9,8. Inference unknown. Next characterize when an optimal first batch can be chosen monotone and whether the lower benchmark has a deadline-aware replacement.
