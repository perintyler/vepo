# Batch many independence probes into one

Call probes.discover(sizes, choose, batched=True). This changes only
the last stage of PROBES.md. The default path is unchanged. Run
python3.13 -B -m unittest test_batched test_probes in this directory.

Suppose W minimizes a hidden quadratic cost on one-hot assignments.
We can request any winner maximizing an additive preference. Hard
constraints must be covered by the quadratic promise. The earlier
stages have given a winner o and blocks with independent local basis
directions, each of which can individually be inserted into o to
obtain another winner. For a set of directions, one per distinct
block, membership of their simultaneous insertion can be tested by
maximizing agreement with it.

**One successful insertion certifies every included pair.** Expand
the cost relative to o. Each single increment is zero. Each pair
increment is nonnegative because its two-direction assignment is in
the product domain and o minimizes cost. There are no higher terms.
So an insertion succeeds precisely when its directions span no edge
in the hidden graph of strictly positive mixed costs. This uses both
the quadratic promise and the individual insertion checks.

Compare [Angluin and Chen's edge-detecting queries](https://doi.org/10.1016/j.jcss.2007.06.006).
Here only the connected components after contracting the starting
blocks are required. We constrain a test to at most one direction per
live component. There is no need to learn edges internal to a component.
The final components give the finest teams by the bilinear argument of
PROBES.md.

## Algorithm and bounds

Start with P containing every direction pair in different blocks. Pick
one direction per live block. Under independent uniform sampling,
a pending pair across sizes a,b is covered with probability 1/(ab).
Let K be the largest product of two live sizes over the run. Expected
coverage is at least |P|/K. Fix one direction at a time to maximize
conditional expected coverage. For that block it suffices to maximize
the sum of current inclusion probabilities of pending neighbors.
Use the least common multiple of group sizes to compare these exactly.
No advance bound on K is needed.

On success remove all covered pairs. On failure binary search the
shortest failing prefix. Its preceding prefix passes, so every
conflict involves the last direction. Holding that direction fixed,
binary search the shortest prefix containing a neighbor. Merge the
blocks of the witnessed edge and remove all now internal pairs.
New blocks retain all their constituent directions. No step adds
pairs to P. An empty P leaves exactly the connected components.

Write p for the initial pair count, r for the direction count, m for
the number of merges. For p>0 a success removes at least max(1,|P|/K)
pairs. This is at least (K+|P|)/(2K), so successful calls number
O(K log(1+p/K)). Failures cost O(m log(1+r)) calls with the searches.
Also K is at most the square of the largest final component size.
The implementation keeps an explicit pending set. These bounds count
queries, not internal pair bookkeeping. If there are two initial groups
of size R, an empty hidden graph needs R² tests under this interface.
Any untested pair could be its lone edge. With singleton blocks and
a hidden perfect matching, even learning the components needs order
r log r worst-case binary answers by counting matchings. The latter
argument concerns the graph test interface, since a full schedule
oracle may supply additional information.

## Checks

The graph routine agreed on 1,916 graphs including every simple graph
on up to five directions and four additional group shapes. Two empty
groups of size 12 took 144 calls. For 32 singleton groups an empty graph,
a perfect matching and a complete graph used 1, 147 and 129 respectively.

On the same 2,100 instances and tie seeds as PROBES.md, total queries
fell from 13,161 to 12,993. Batching improved 59 cases and regressed
21. It matched all 94,822 partition checks. The count includes basis,
single insertion and prefix work as well as the changed last stage.

| Model | Separate final probes | Batched final probes | Original total | Batched total |
|---|---:|---:|---:|---:|
| Git, three phases | 3 | 1 | 12 | 10 |
| Git, four phases | 39 | 8 | 66 | 35 |
| 36 canceling pairs | 630 | 1 | 705 | 76 |
| 40-vertex balanced cut | 0 | 0 | 82 | 82 |

The Git runs use all 249 jobs at d6036f206787580a4b0f6d8548b43e1579589ecf
with an optimizer supplied by the certified OPTIMA.md relation. All
teams matched the known-energy solution. The strongest reduction
occurs for many independent low-dimensional teams. No runtime saving
is inferred from the oracle counts.
