# Two token comparisons per change to keep the cheapest disproof current

Compile a CHOOSE.md instance once with two layouts, a feasible decision
circuit, costs and a tie order. Allow arbitrary substitutions at
physical storage positions. An optional dense index array maps every
logical arm position to its physical token. Repeated indices enforce
shared storage. Positions are numbered by layout, stage, then arm,
starting at zero. No aliasing is inferred from equal token values.

The answer is the cheapest mask at which the resulting two words
disagree, ties as in CHOOSE.md, or None if universally equal.
The layout, storage map, costs and feasibility must remain fixed.
The caller supplies stable opaque tokens with total equality and
submits changes through replace or batch. No token hashing is used.
Batches validate all indices before assignment and report only after
applying the last write at each position. This is sequential code.

## Simultaneous preservation of every prefix

Compile cost-ordered representative masks by CHOOSE.md using the
rank pass. Their first failure matches the original family even when
we restrict the legal fillings by sharing. Each equal-length mask
adds equality edges between aligned physical tokens. The first
unequal-length mask supplies a permanent fallback, so stop there.
A mask merging no components can never fail first.

For each connected component keep a path through its vertices, initially
a singleton. On a successful union attach the tail of one path to the
head of the other. Give the new edge the rank of this mask. Its two
endpoints need not be the pair just compared. This replacement has
exactly the same connected components after every step by induction.
Thus at every rank the path edges so far require exactly the same
equalities as all original pairs up to that rank. The earliest unequal
path edge gives the true first failing mask. Its endpoints need not
be the first unequal output coordinates. This is related to the
single-linkage representation of [Gower and Ross](https://doi.org/10.2307/2346439),
with extra freedom to replace an actual edge by a consequence at the
same threshold, achieving degree two even for a star.

With N physical slots and c components immediately before the fallback
(or at completion), initialization takes N−c equality probes. Any
correct deterministic equality-only decision on a uniform filling must
connect all positions required to agree before that fallback, or a
recoloring of a whole observed component changes the answer invisibly.
This proves optimality for initialization. Constructing the path costs
the rank pass plus processing expanded aligned pairs by union-find.
Only the spanning paths and useful probes are retained in the index.

A point replacement causes at most two equality probes, to incident
neighbors, plus O(log(N+1)) integer work updating the minimum unequal
rank in a segment tree. Lookup is constant time excluding consumption
of the returned mask. A batch touching d distinct positions requires
at most 2d probes and checks each affected edge only once. Memory
after compilation is linear in N plus the returned mask descriptions.

## Tight worst-case update bound

Three slots suffice. Compare a literal A against one choice between
B and C, with the B setting cheaper. Initially use three distinct
tokens. Replace A by x. A one-probe algorithm must compare x with B's
value to distinguish that value from a fresh one. Follow the unequal
answer, leaving open both x equal to C and x fresh. Now replace B by y.
There are three possible answers under the same prior transcript.

* If x is fresh and y differs from x, the cheaper mask fails.
* If x is fresh and y equals x, only the second mask fails.
* If x and y both equal C, neither fails.

One binary probe cannot distinguish all three. This works even when
both writes must change a value. Arbitrary auxiliary state and
preprocessing are allowed. The tokens are opaque, drawn from an
unbounded supply, and all probes between consecutive updates count.
The argument is for worst-case deterministic online work. It places
no two-probe requirement on a particular update or on the average.
