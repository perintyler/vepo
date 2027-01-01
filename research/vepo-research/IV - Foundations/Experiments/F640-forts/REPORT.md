# A finite exact optimization for every r below the crossing threshold

Saved 2af64d6196312a3829ef1438d011618b5407687ef91fbfa43714d4664bd70cb7, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence e7b54a2b0b9446e329c2ecde7097194694d34af99271a14a5ed5708088b341a8.

F638 gives a local density problem. For 1≤r<k=2D+1 no exterior vertex can witness. A forbidden set is therefore a nonempty set of size ≤r with every member having fewer than k neighbors outside. Such sets are [forts in bootstrap percolation](https://rdlyons.pages.iu.edu/prbtree/book_pb.pdf). We derive an exact finite linear program using local tree information. Compare [prescribing neighborhoods of universal covers](https://www.sciencedirect.com/science/article/pii/S0095895619300097). Here only scalar subtree sizes on adjacent vertices have to agree, and replication is allowed.

## Linear program

Let M=k+r−1. Use types with degree d=k+j from k through 2M−1. Each incident end has an incoming integer message in [1,r+1]. Its outgoing message is one plus the sum of the smallest j incoming messages excluding that end, capped at r+1. Allow a type only if one plus the sum of the smallest j+1 incoming messages exceeds r. Use a probability distribution on these types, enforcing that expected counts of ends carrying (incoming a, outgoing b) equal those carrying (b,a). Minimize expected degree divided by two.

To justify the degree cutoff, split any vertex of degree at least 2M into copies partitioning the original incident edges into groups of size M through 2M−1. Any small set containing a copy has a witness there. Sets without copies retain their crossing counts. Edges stay fixed and vertex count increases. Minimum degree k is forced. Feasibility is immediate for a sufficiently large complete graph before splitting.

## Projection and realization

Start all messages at r+1 and iterate down to a fixed point. A finite value ≤r comes with a rooted tree of that many nodes. Its top has j children, and the recipient is reserved as a hypothetical parent. Nonroot nodes have j children for their own j, excluding the edge of entry. Distinct neighbors give distinct labels among siblings and their parent's predecessor. A failed vertex test would produce a tree with at most r nodes and j+1 children at its root. Projecting to the set of vertex labels, every vertex has at least j+1 distinct neighbors inside, certified by any occurrence. Thus a forbidden set exists even if branches collide. The empirical type distribution of a valid graph is feasible.

Conversely take a rational optimum and create the corresponding integer counts after multiplication. Duplicate the list and match every directed end type in the first half to its reverse in the second. This gives a loopless bipartite multigraph with the right density. Lift it to girth exceeding max(2,r) preserving all local types. One elementary method uses one binary coordinate per base edge. Replace each vertex by copies indexed by binary vectors, and each edge joins corresponding fibers with its coordinate toggled. The lifted graph has no cycle as short as the previous girth. A shortest nonbacktracking closed projection of that length must be a shortest simple cycle, including the parallel-edge case, and toggles each of its edges once. Repeat finitely many times. Sol independently checked the argument and gave an alternative construction.

Any forbidden set in the resulting simple graph would induce a forest. Root a component. Each nonroot has at least j children, so its message to its parent is at most its subtree size by induction. The root has at least j+1 children, contradicting the vertex test. Hence a finite simple optimum exists. By F638 its ordered copies attain the limiting comparison rate.

## Local information alone is insufficient on a given graph

Python3.13.12 -B -P offline.py. Checked all five-vertex graphs for k=3,r=2, and seven-vertex graphs missing at most three edges for k=5,r=4. No valid graph violated the message conditions. The latter grid included one spurious feasible graph. K_(6,6) also passes messages but fails on a four-cycle. A concrete seven-sheet lift on 84 vertices preserves the messages and has no four-cycle, since any two vertices have at most one common neighbor. Being bipartite, its induced subgraphs on at most four vertices are forests. 1593024 inclusive units. Inference unknown. Next seek a closed-form dual independent of the program size.
