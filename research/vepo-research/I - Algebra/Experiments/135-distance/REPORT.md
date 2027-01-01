# An exact team partition can be cheaper than learning all winners

Assume a hidden integer quadratic cost on N Boolean jobs and an oracle
returning a single global winner maximizing a caller-specified unary
preference. With arbitrary ties, PROBES.md learns the finest autonomous
team partition in O(N²) calls. Producing a representation that answers
membership **for every assignment simultaneously**, with no further
oracle calls, can require 2^Ω(N^(1/3)) calls even with bounded error.
This is not a lower bound for testing a given assignment. One agreement
query suffices for that. Nor is it a bound for a worker given the actual
objective.

## The instances

For prime p let m=4p−2. Use two m-bit words a,b. Write D for their
Hamming distance. The base cost on words is (D−2p)². For each S of
size 2p−1 among m positions, view S as an indicator vector. The
alternative cost is

    (D−2p)² (Hamming(a,S) + Hamming(b,S)).

This adds just the diagonal point (S,S) to the base winner set.
Both costs have multilinear degree at most three **on each side**.
Add identical feature variables for all within-side pairs and triples
in every instance. Each term can now be written as the product of
at most one feature per side, counting original bits as singleton
features. There are N=2 sum_{i=1}^3 binomial(m,i) total bits.

Enforce each auxiliary z=xy by the nonnegative quadratic
xy−2xz−2yz+3z. Use a pair feature and one more bit to form a triple.
Every inconsistent profile violates at least one equation at cost
at least one before scaling. Set each penalty coefficient to one
plus the sum of absolute coefficients of the rewritten word cost,
including its constant. Thus all inconsistent profiles cost strictly
more than zero, and correct encodings are unique with the intended
cost. The coefficients and number of terms are polynomial in m.
Compare [work on quadratization of Boolean functions](https://arxiv.org/abs/1404.6535).
The important restriction in this construction is keeping features
local to one word. Every additive preference on consistent encodings
is still a sum U(a)+V(b).

## How many exceptions can one query see?

Fix a single tie order preferring base winners. A detectable S must
score strictly above the best base score. If two detectable targets
S,T were at distance 2p, then the crossed pairs (S,T) and (T,S) would
be base winners. Their total preference equals that of the two diagonal
points, a contradiction. Detectable sets therefore avoid intersection
size p−1 between distinct members.

Apply the [Frankl–Wilson intersection argument](https://doi.org/10.1007/BF02579457).
Over the field with p elements take, for each detectable S, the polynomial

    1 − (sum_{i in S} x_i − (2p−1))^(p−1).

On its own indicator this is one. On any other detectable indicator
it is zero because the only possible distinct intersection congruent
to 2p−1 modulo p is p−1. Hence these polynomials are independent on
the Boolean cube. After multilinearization their degree is at most
p−1, so at most B=sum_{j=0}^{p−1} binomial(m,j) targets can be detected.

Every undetected alternative produces the same adaptive transcript
as the base. Exact learning needs at least binomial(m,2p−1)/B queries.
The numerator is at least 2^m/(m+1). For any t in (0,1), B is at most
(1+t)^m t^(-(p−1)) by the binomial theorem. Set t=1/3. Since
(4/3)·3^(1/4)<2, the ratio grows as 2^Ω(m). For error at most δ<1/2,
the fixed-seed uniform-alternative argument of HIDDEN.md gives the
same bound times (1−2δ)/(1−δ) on worst-case calls. A quadratic tie
score −D distinguishes every alternative in one call and returns
its target. This contrasts the access models on this particular family.

## Checks

Use distance.instance(width, gap, target) with width m, gap 2p and an
optional target integer bit mask. model.terms contains triples i,j,w
charging w times the product of bits i and j. A diagonal is unary.
Include model.constant. Run python3.13 -B -m unittest test_distance
in this directory.

For p=2 the implementation tested all 86,016 consistent assignments
across 21 cost models, plus 1,470 individual auxiliary corruptions
and 3,360 seeded profiles. Separate tiny tests enumerate inconsistent
encodings too. At p=2 and 3, 254 seeded unary queries obeyed the
forbidden-distance and dimension tests. Only three total strict hits
occurred, so the query experiment is a weak control. The proof covers
adversarial preferences. At p=31 there are 605,486 lifted bits and
the integer floor of the lower-bound ratio is 8,755,481. These numbers
come from binomial counts, without building that instance.

The Git experiments with explicit prices and certificates in PRICES.md
and OPTIMA.md use stronger access. This lower bound does not apply to
those executions. Next ask whether real guarded-path operations can
realize the same hard family with only three pinned phase labels.

A stronger finite control uses negative total Hamming distance to a
common center. The best base score is −2p by the triangle inequality,
attained by keeping one word at the center and flipping 2p bits of
the other. Exactly the targets at distance less than p are detected.
Scanning every center detects every target. Maximum simultaneous hits
were four at p=2 and 26 at p=3. At p=2 direct enumeration of target
families found four to be the exact maximum avoiding distance four.
The small bound B=7 there is conservative.

## Reviewer extensions

Independent Sol membership_review confirmed the construction and
contributed the following refinements. With uniform tie resolution
and one query, let A be strict hits, H tied alternatives, b the count
of base maximizers. On A union H draw edges for distance 2p. Strict
hits are isolated by the crossed-pair argument. Each tied vertex
has degree at most b since each neighbor requires a distinct maximizing
base cross pair. Greedy coloring gives |A|+|H|/(b+1)≤B. This bounds
the sum of exposure probabilities under coupling to the base answer
(conditional on missing the new point use the same uniform base answer).
Union bound along the base transcript gives the same order of lower
bound. A tie rule ranking all candidates first can instead expose new
points even at zero preference. The result is for the stated models.

Dropping triples without changing the two-word encoding cannot work
for p≥3. Flip coordinates to translate the target to the zero diagonal.
A quadratic in pair features gives within-side degrees at most four
and mixed terms of degree at most two on each side. Conditional on
word b of weight 2p−1, sample word a of odd weight u at distance 2p,
so their intersection has size (u−1)/2. This is possible for every
odd u from 1 to m−1. Each mixed expectation is quadratic or lower
in u by sampling without replacement on the support and complement
of b. Average uniformly over b. Then a is uniform on its weight
layer, giving a polynomial of degree at most four for the pure
a terms. The zero optimal gap on all these pairs gives at least
five roots. Hence cubic and quartic coefficients of that averaged
pure part vanish. Fixing b=0 now gives a quadratic averaged gap
in u, zero at 0 and 2p yet strictly positive at 2p−1 and 2p+1.
Impossible. Other encodings remain open.

## Record

Sat Dec 19 19:19:03 UTC 2026 Slot 19 Vepo CLI MCP clean 2bb27f6. 586fff440d05015bbb5bd2b9dc7e30e1e0226b1996d60ef409d00d69d3e3f266 to
7c675b704689705619d8724787c59ad99c40e5c7cfb522efdfad4dec3648ab5a op 3334. Set PYTHONPATH to saved research/delta-algebra
and this experiment, absolute paths in order. Run python3.13 -B -P
on oracle.py, queries.py and coverage.py. All saved outputs matched.
Review cost unknown. Sync, op log and immutable reads verified bytes
and modes of 328 retained and 3 added paths. CHECK_CHANGED_FILES
scoped vepo check ran fmt only with host lockfile advisory. Direct
341 tests passed. No Rust behavioral tests this gate. Next realize
the obstruction using guarded tree paths.

Evidence manifest SHA-256 69b20900a30c9922567c1de24c20ca874ff3fa761ae93e2f665a12882193ba5d.
