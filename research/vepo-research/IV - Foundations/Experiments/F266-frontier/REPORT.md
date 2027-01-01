# Two rounds from bounded diagnostic distance

Consider a hidden total order on N labels. A query S asks whether S is a prefix set. Failure names any earlier missing x and later included y, with rank difference at most w in the hidden order. Under this promise:

* Sequentially O(Nw) queries suffice for exact recovery. Store the returned arcs and positive cuts. Query any still undetermined prefix of a linear extension of the known order. Each failure reveals a new arc, of which fewer than Nw are possible. There are at most N−1 successful determinations.
* For fixed w≥2, two batches and O_w(N^(w−1)) total queries suffice, including obtaining **every** positive rank. For w=1 the same conclusion uses O(N). At w=3 this turns F265's exponential one-batch obstruction into a quadratic upper bound even if an audit is required.

First ask all singletons and their complements. Failures yield a forward DAG with a known incoming edge at every vertex except the first, and an outgoing edge at every vertex except the last. In batch two query all distinct proper nonempty prefixes possible in a topological ordering of that graph with [directed bandwidth](https://www.csc.kth.se/~viggo/wwwcompendium/node54.html) at most w. One may instead query a superset given by the code below. This uses a layout constraint to enumerate possibilities across many orders. Related [DAG layout work](https://link.springer.com/article/10.1007/s00224-021-10030-3) minimizes cut-based parameters for a chosen order.

## Counting realizable prefix sets

The following proof and sharp construction for general DAGs are from Sol span266, with the promise conditions and decoder checked here. A prefix is the ancestral closure of its maximal vertices. Each such vertex has a successor outside it, so all maxima lie in the last w positions. Less than w maxima gives O_w(N^(w−1)) sets immediately. Treat N<w separately.

When exactly w maxima occur they fill the last w positions. In a run of consecutive such cuts the oldest maximum at each transition has exactly one outgoing neighbor, the next vertex. It has no internal successor and must send an edge within distance w. The new vertex has exactly that one incoming neighbor, because it is incomparable with all other current maxima and cannot reach farther back. Thus the w ordered tracks advance cyclically.

At the first cut of the run, let x be its newest vertex. Its only possible parent is y exactly w positions earlier, since all other positions in range are occupied by incomparable maxima. A parent exists since x is not first. Vertex y must have another child z. Otherwise the previous cut would also have w maxima, replacing x by y. Every such z lies among the other w−1 maxima at the first cut.

Encode the current descendant u of x and all other maxima except the descendant v of z, giving w−1 names. Also encode the index of z among y's children in public label order, at most w choices, and the difference in numbers of advances on the two tracks, at most one in absolute value. Starting at u follow unique parents until the next parent has more than one child. This identifies x and y and counts the steps since x. Recover z by its index and follow the resulting number of unique outgoing edges from z to recover v. The decoder can reject invalid records or keep any extra closures for testing. Every true prefix is included. No prior knowledge of the hidden word is required to enumerate the records. For w=1 every adjacent pair is known after the first batch and a second can supply all positive ranks.

## Sharpness for the graph count

Let m=w−1. Take m equal-length chains between a shared source and sink. Make (m+1)L pairs of rounds. A plain round visits each chain once in fixed order. Follow it with another such round, optionally duplicating one chain consecutively. Any adjacent rounds include at most one extra vertex, so successive visits on a chain have distance at most m+1, and the source and sink satisfy the same bound.

In the first L pairs distribute any nonnegative extra counts a_i with sum ≤L. In the last mL pairs distribute L−a_i extra visits to chain i. Every chain then has the same fixed length. The prefix depths after the first L pairs are 2L+a_i, giving binom(L+m,m) possible sets for N linear in L. Pad with an initial chain as necessary. Thus the maximum number of distinct realizable prefixes is Θ_w(N^(w−1)). This is a graph count. It neither lower-bounds arbitrary two-round protocols nor establishes attainment when membership in alternating groups is fixed.

## Evidence

Run python3.13 -B verify.py here. The a priori charge was 304013 and 206161 graph, prefix or construction cases were used. The run checks every canonical forward band graph through N=6 for w=3,4, including 389 and 1673 admissible graphs at N=6 respectively. It also checks every set of singleton and complement choices with distance one or three on canonical alternating orders through N=10 (16384 assignments at that size). Tests verify ancestral reconstruction and the recovery of the missing maximum from the compressed record. Lower constructions verified through w=5,L=5, where 222 vertices give 126 distinct recorded prefixes. No timing measurement. Inference unknown. EVIDENCE.sha256 digest 0f93396b13fcce78de3c4603228477bb74dc3a0970b616baaadefc2edc3d1005. Saved 619b4c9b016a58ef3178e3ad4b772585b9538b9fd22da899f97c273e2e8a903a, Git base d6036f206787580a4b0f6d8548b43e1579589ecf unchanged.

Next ask whether alternating group labels and odd span at most three force a linear number of realizable prefixes.
