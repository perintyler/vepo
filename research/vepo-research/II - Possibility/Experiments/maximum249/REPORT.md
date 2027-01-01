# Exact worst mandatory write-once transaction over the entire family

Same 32462274099462807291494400 legal maps and binary lexical rule as maps245 and reach246. Without repeated edits the worst pair requires **18 paths at once**. With unrestricted edits five suffice and are necessary in the worst case. These statements concern simultaneous installation of complete files and lexical feasibility after each step. No claim about running programs.

|Endpoints|Largest among donors|Transition projection bound|Exact maximum|
|---|---:|---:|---:|
|Both in smaller component|1|1|1|
|Both in larger component|3|5|5|
|Crossing|16|25|18|

Reversing a schedule reverses its endpoint order. The last witness forces paths 2,3,4,5,18,20,21,22,23,31,32,35,36,38,39,43,45,46 together in the zero-based order of donors243/shape.log. Full witness pairs in main.log. Both endpoints and all maps on each output route passed direct lexical validation.

## Upper bound by conditioning cycles

Start with the local transition graph in once248. Any true strongly connected component (SCC) lies inside one of its SCCs. Upper bound by distinct path count. To search for a larger mandatory group, pivot inside a candidate SCC. Either that actual group omits the pivot, in which case delete its transitions from this graph only, or it uses a particular old/new transition. In the latter case restrict both endpoints, filter their domains by arc consistency and restrict the graph correspondingly. No transition or arc of the sought group is lost in its matching branch. The unassigned paths remain subject to all constraints even when absent from the graph. Each recursive branch removes or fixes a path. If every path in a component has only one transition, jointly try those pins. Two legal extensions suffice because every candidate arc on the chosen transitions must hold. Otherwise split further. The exact extension oracle from maps245 also supplies arbitrary feasible witnesses during the search. Only actual endpoint SCCs raise the lower bound. This exhausts possible improvements. Overlap among searches is harmless for maximum, fatal for naive counting.

This combines the [closure representation](https://publications.polymtl.ca/5993/1/EP-R-79-15_Picard.pdf) with conditioning and [AND/OR compilation](https://arxiv.org/pdf/1401.3448). No polynomial guarantee. On the historical family discovery used 10016646 bytes, 4488 compiled edges, 53942 transition arcs across three graphs, 59 recursive calls, maximum depth 11, 86301 node-plus-arc visit charges, 110 completion queries charged up to 493680 circuit edges. No timing comparisons. Historical donor pairs alone understate the optimum. Exhaustive maxima over 6057 pairs on 130 tiny systems matched, including Sol's ring of once248. Sol reviewed the pivot rules. The draft maximum249.py was superseded before execution by search249.py to exclude already fixed pivots.

Private eb16e072a6a1fc08b4b5503402091941593582dd1379ed0862450273096a6ce2. From Slot set E here and run bash "$E/replay.sh" passing history118 then midpoint174 cache directories. Stages run separately, wrapper syntax checked. Evidence 3face81e3f04f119eb2a68353cf1198e1b145474794a27c71b14b84f402151bd. Next measure the mass of the worst case via disjoint endpoint partitions.
