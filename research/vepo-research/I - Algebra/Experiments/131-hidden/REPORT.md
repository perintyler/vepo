# What must a scheduling optimizer expose?

Suppose an optimizer knows a hidden integer cost of degree at most d.
Its feasible optima are W. All constraints must already be encoded in
that cost or known to respect the same promise. An observer can propose
a tie score of degree at most d and receive **one** member of W maximizing
it. The cost and internal proof are hidden. Arbitrary tie resolution is
allowed. Count calls separately from the complexity of each optimization.

For n binary jobs and fixed d≥2, the worst-case query complexity of finding
the finest autonomous partition is Θ(n^d). The upper bound recovers the
entire winner relation as well. The lower bound persists for bounded-error
randomization, even allowing unrestricted tie score functions. This is
a model of an interface. The Vepo CLI does not currently supply this oracle.

Run python3.13 -B -m unittest test_hidden here. hidden.learn takes domain
sizes, a positive degree bound and an exact tie optimizer as in
STAIRCASE.md. Its accepts method tests a full assignment. The degree
promise is essential. For instance, all but the all-ones corner on four
bits can have degree-four energy, while their degree-three evaluation
vectors span those of the full cube. Understating the bound would
accept the missing corner.

## Upper bound

Lift each assignment to the vector of monomials through degree d,
including 1. Its winner set lies on an exposed face, possibly the
whole polytope, of the convex hull of these vectors. Compare
[Kahle, Wenzel and Ay on marginal polytopes](https://arxiv.org/abs/0805.1301).
The evaluation span of winners determines membership. Every vector in
the span obeys the linear identity obtained from the hidden energy
minus its minimum times the constant column. Conversely every winner
was included. For the packed normal query algorithm in STAIRCASE.md
use degree d instead of d−1. There are M=sum_{i=0}^d binomial(n,i)
coordinates in the binary case. Each round uses at most two calls and
adds a dimension or terminates. At full rank no final check is needed.
This gives at most 2M calls and polynomial additional bit operations
for fixed d. Finite categorical variables work too with the nonbaseline
indicator columns of STAIRCASE.md.

The minimal nonstandard monomial equations suffice. Every evaluation
identity through degree d reduces to zero by them, since after reduction
only independent columns remain. Thus an assignment satisfying these
equations is a winner. Join all variables in each equation, including
its right hand side. Equations hold independently across components.
Conversely in any true product factorization the greedy standard columns
are products of local standards truncated to degree d, by tensor
independence and reduction of earlier terms. Each minimal equation
therefore belongs entirely to one factor. The components are exactly
the finest autonomous teams.

If outside computation is free, M calls suffice. Start with one winner.
Find the smallest face of the full lifted polytope containing the
answers. This lies within the winner face. Unless already the full
polytope, maximize a score zero on this face and strictly positive
off it, e.g. a sum of its defining facet slacks. A zero reply value
certifies completion, otherwise the face dimension increases. The
ambient affine dimension is M−1. Computing the faces can require
access to the whole cube. The implementation uses the packed algorithm.

## Lower bound from one missing combination

Take p jobs of weight exactly one (one selected job among p), and q
jobs of weight exactly d−1 as a second block. Enforce the two Hamming
weights by summing squared deviations, a quadratic energy. Assume each
block has at least two choices. Their product has K=p binomial(q,d−1)
winners. A nontrivial fixed-weight layer cannot split into independent
coordinate parts. Swapping one chosen and one unchosen bit across a
proposed split gives two winners whose recombination has wrong weight.

For each target winner add the degree-d monomial on its selected bits.
Only this winner is removed. Each block projection is unchanged but
the two blocks no longer combine freely. A true factorization splitting
a block would split its projection as well, so the new relation is
indecomposable. Take p nearest n/d and q=n−p. Then

    K = ((d−1)/d)^(d−1) n^d / d! + O_d(n^(d−1)).

Fix any total order for ties. For a fixed random seed on the base
instance a deletion outside the returned points preserves every reply
inductively, including adaptive queries. Thus exact deterministic
learning needs K calls on the base. If the learner is correct there
with probability b and uses at most T calls, its error averaged over
uniform deletions is at least b(1−T/K). For per-instance error at
most δ<1/2 this gives T≥K(1−2δ)/(1−δ). For an expected budget the
same coupling gives E[T on base]≥K(1−2δ), subtracting the expected
number of queried points divided by K from b. This bound concerns
one returned assignment per query. A verifier receiving symbolic
constraints or a complete optimal face has a different interface.

## Controls and implications

On 360 seeded small instances the implementation recovered all 6,036
membership answers and all 6,447 partition decisions. Hidden discovery
used 2,372 calls versus 1,985 for known-energy factorization. On the
deletion family with (d,p,q) equal to (2,4,4), (3,4,4), (4,5,5), the
base queries returned every one of the 16, 24 and 50 respective
targets using 24, 31 and 59 calls. A single deletion merged the two
teams in each test.

On the six variable jobs of Git d6036f206787580a4b0f6d8548b43e1579589ecf
use the same primary and secondary models as STAIRCASE.md. Here both
implementations used the enumerated winner set for validation queries.
The hidden learner recovered every assignment's membership and the
known-energy partition in all six cases.

| Phases | Cost | Winners | Hidden calls | Known calls |
|---|---|---:|---:|---:|
| 3 | Primary | 8 | 12 | 7 |
| 3 | Review | 1 | 3 | 3 |
| 3 | Directory | 8 | 12 | 7 |
| 4 | Primary | 216 | 59 | 12 |
| 4 | Review | 1 | 3 | 3 |
| 4 | Directory | 24 | 22 | 9 |

These are distinct outputs. The known algorithm gets the partition
alone. The lower bound already holds for that smaller output when
the cost is hidden. A useful optimizer interface could expose a
checkable relation of all winners or the actual priced interaction
terms. Whether less expressive tie scores suffice is a separate question.

## Record

Sat Dec 19 19:01:11 UTC 2026 Vepo CLI MCP 2bb27f6 clean Slot 19. 03e96b60aa151a3aeac9d35a25a08af7c4519b6d64817def6746ec91a8404c38 to
aff8235901d4ae63a5a9a40483944310cdc7db3368c4dfc2faf09b2952c23fd0 op 3329. From saved Slot set PYTHONPATH to absolute paths
of research/delta-algebra and this experiment in order. Use python3.13
-B -P on oracle.py, adversary.py and panel.py. Saved replays matched.
Independent Sol hidden_review confirmed the argument and strengthened
the randomized bound and geometric upper bound. Costs unknown.

Guarded edit, sync, op log and immutable reads compared bytes and
modes for 316 retained and three added paths. CHECK_CHANGED_FILES
scoped vepo check ran fmt only, host lockfile advisory. 327 direct
tests passed. No Rust behavioral tests this gate. Next test whether
unary tie scores can replace expressive interaction queries.

Evidence manifest SHA-256 b97b94d9476efcfd24d0b1071b437075e95a76edf85c10a1d777192c6e02a16d.
