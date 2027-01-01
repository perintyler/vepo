# The price of constant labels and reversals

Saved 2af64d6196312a3829ef1438d011618b5407687ef91fbfa43714d4664bd70cb7, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence ce656e1deddeefc6466c203f99d964b41cf7fa4dc6ad056123259f0d5f6aba34.

Take at most r changes per binary label, arbitrary endpoint degrees of erroneous incident comparisons up to D≥1, and k=2D+1. The target is the list of changes per label, never its unobservable absolute phase. A fixed comparison graph works iff every nonconstant cyclic membership word with at most 2r transitions has a boundary vertex with at least k crossing edges. This is external-neighbor [reachability](https://engineering.purdue.edu/~sundara2/papers/journals/tcns_robust.pdf) for a restricted family of partitions.

Indeed the difference of two legal histories has at most 2r transitions on the line. Closing the cycle adds one only for odd count. Conversely split the linear changes of any such mask into two lists of size at most r. Their corresponding histories differ by the mask up to complement. A deficient boundary is bipartite, permitting a split between the error sets of two explanations as in F632. Any ambiguity also yields such a deficient boundary on a differing bit. Sol derived this independently.

## One possible change

At n≥4D+1 the minimum is ceil(nk/2) plus one exactly when n=4D+1. Singletons force degree k everywhere. At even n use the near-antipodal F633 graph directly on all vertices. At odd n≥4D+3 use its odd version, dropping a maximum matching on the largest-distance cycle. Both arguments cover every cyclic interval. For n=4D+1, the isolated-extra-extreme obstruction of F634 applies directly to the active cycle. The upper construction works by adding the edge between D and 2D, missing from the distance-D cover. On the unique deficient arc D+1 through 3D this provides the extra crossing at 2D. At n below the threshold and n≥3 even a balanced interval defeats the complete graph.

## Two possible changes

Now every pair of positions is an admissible cut. The degree-k vertices are independent, since on a pair linked by an edge their crossing degrees would be k−1 and all outsiders see at most two. With h higher-degree vertices, the edge count must be at least both k(n−h) and (kn+h)/2. Hence at least

    ceil(n k(k+1)/(2k+1))

comparisons are necessary. The penalty over allowing a constant or one change is linear as n grows. The usual complete bipartite graph at equality proportions has minimum degrees k and k+1. But an arbitrary order may put all members of one component together, immediately invalidating a union of such blocks.

Python3.13.12 -B -P offline.py, research/foundations on PYTHONPATH. All 25 new one-change designs passed and the corresponding exactly-one F636 designs failed the stronger test. For two changes and D=1, at n=5 ten nine-edge panels pass and no smaller ones do. At n=6 sixty eleven-edge panels pass, again attaining the lower bound. 1087310 inclusive units. Inference unknown. Next determine whether ordering alone can make this stronger cost bound tight asymptotically.
