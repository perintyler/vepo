# Fixed caller additions across every overpaying state

Private 2d173b7cdbd6af7aa0fa782755255e2fc821fe9054c1afb022402bcaf48a73e1. In each model there is a nonempty set of previously absent labels that can always be added together to all labels of any state exhibiting repair overpayment. Implementations may change and additional labels may come along. This statement gives a constructive reason why no such vector is maximal. It does not give a small source edit or preserve the overpayment event. Maximum-cardinality fixed bundles are unique in all four cases.

Interval | Model | Unavailable under event | Individually safe | Joint optimum | Maximal bundles
---|---|---:|---:|---:|---:
16→8 | Original | 10 | 5 | 5 | 1
16→8 | Grounded | 59 | 17 | 16 | 2
16→0 | Original | 290 | 137 | 136 | 2
16→0 | Grounded | 302 | 133 | 133 | 1

## Eliminate a universal quantifier

Let A and B be forbidden edges for positive caller requests in the old and event-restricted theories. Their independence families are downward closed, the second contained in the first. Work on the saved common groups. Group bits denote whether at least one member was requested. A maximum-cardinality solution takes a usable group in full at no further feasibility cost. Z consists of groups individually forbidden by B.

A fixed bundle U within Z is unsafe exactly when there exists e in A with e minus U feasible in B. In one direction this residual is a witnessing request, extendible to an exact event vector. Conversely every violation after adding U contains such an edge and the old request includes the residual. If e outside Z is already infeasible in B, ignore e. Otherwise e minus U is feasible exactly when U contains e intersect Z, because every remaining member of Z is itself forbidden. Thus retain only e intersect Z and minimize by subsumption. No empty edge can survive by nestedness. This is a direct reduction to [hypergraph independence](https://www.sciencedirect.com/science/article/pii/S0020019006002791) with positive weights equal to group sizes. Optimize over the maximal diagram, summing ties across disjoint optimal branches. Construction after projection costs at most a pair of edge scans with bit masks plus subset minimization. Large residual width can still be exponential.

Sol's example has event maxima {a},{b} and old maxima {a,c},{b,d}. No common extra label exists despite frontier disjointness. Individually safe additions can conflict with each other, also observed twice on the real models. For grounded 16→0 there were 623 and 118 projected edges after refinement. 73514 pair checks and 7906 subset checks leave 59 singleton exclusions among 68 candidate groups. 185 allocated diagram nodes suffice. Projection costs as in exposed643. Testing individual labels against constraints takes only 38350 charged comparisons there but cannot certify compatibility in general.

The eight greedy probe pairs recover exact old and affected caller labels by direct CNF verification, e.g. 272 to 405 and 270 to 412 on grounded 16→0. Exact bundle IDs in main.log. 765 satisfiable tiny trials include cloned observations, 25224 individual bundle comparisons and five problems with multiple largest choices. Verified all maximal and optimal counts against exhaustive enumeration. Next connect this constructive guarantee to a real parse and reconstruction audit and expose an independently replayable solver.

## Replay

Byte-identical bash "$E/replay.sh" with E here in pinned Slot. Inputs windows635/fixed.log b2c38cfe42b7cb5e0ea035be3d9d79c2e09d16c9e4af16991f020539644d2c8f, seams636/scan.log 78106b97324039e1ca0c7219952da19c020a84d9499ff2875e311716863a26ca, gap642. Git pairs and their concatenation.

```
pair 16 8 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b 20e95f5c848fc0a6a76b78eba51c3ac53ff69f94 94 169
pair 8 0 20e95f5c848fc0a6a76b78eba51c3ac53ff69f94 d6036f206787580a4b0f6d8548b43e1579589ecf 169 195
```

Evidence 1d62fedd78668577b4670c3698482bd0fd79202a73e0f8d3da73cc0b7b0449d2.
