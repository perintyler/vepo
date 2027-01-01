# From cliques to complete shift selections

EndTrim.Layers.Graph uses vertices 0 through m−1. Only G i j for i<j<m matters. A size n clique is an increasing list whose earlier and later vertices satisfy G in that order. No loop or symmetry assumption is needed. Each set is counted once.

## Geometry

Use r(i)=i+(m+1)i² and L=4(m+1)³. For any g≥0 put s=L(g+1), q=10s, a(i)=4s+r(i)(g+1). Allow distances q, a(i), q−a(i) and a(j)−a(i) for edges i<j. For Boolean E, distances m g E computes these values with duplicates removed. There are at most (m+4)²/2 of them, all at least g+1.

* Reducing a ruler difference modulo m+1 recovers j−i. The remaining term gives (j−i)(j+i), hence both indices. Squares alone fail because 5²−1²=7²−5².
* With endpoints 0,q fixed, an interior point and its complement must both be allowed. This excludes small distances. The surviving choices are exactly the a(i) and their reflections.
* A cross gap is greater than 0.15q and at most 0.2q, outside the allowed bands. Every nonempty complete selection lies entirely in one cluster. Reflection reverses the order, preserving the gaps as a multiset.

For example take m=3, g=0 and edges 01,12. Then q=2560 and the anchors are 1024,1029,1042. Allowed small distances are 5 and 13. Distance 18 is absent. For two interior positions the complete selections are (1024,1029), (1029,1042), (1531,1536), (1518,1531). They give two copies of the two edges. There is no complete selection with three interior positions. With zero interior positions the empty selection is fixed by reflection.

## Theorems

Theorem bothWays proves the representation in both directions. Theorem double proves that the number of selections with every pair allowed, including both endpoints, is exactly twice the original clique count for every n>0. No restriction n≤m is needed for this identity.

For 1≤n≤m use t=m+4 and the explicit parameters of LAYERS.md. Theorem graph proves that readCliques returns the clique count from one distinct-word count **if** the middle satisfies Layout. That record requires the exact number of A sites, Guards and Model at the actual graph score. The construction of distances supplies the list needed to build the middle. It leaves the geometric and intersection requirements of Layout to a separate proof.

    python3.13 -B research/lean/graph_controls.py

The controls include all labeled graphs up to four vertices. They enumerate candidate sets after applying the two endpoint tests. They avoid allocating the polynomial-size menu queries.
