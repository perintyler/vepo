# When a finite alphabet makes checking harder

STRENGTH.md gives polynomial verification on unrestricted integers.
Fix instead the alphabet of integers 0 through q-1. Given signed
difference probes, Boolean equality probes and one partition, ask
whether the probes suffice to decide simultaneous block constancy.
There are no restrictions on decoding. This is polynomial for q at
most two, and coNP-complete for **each fixed q at least three**.
Hardness needs only disjoint required pairs and signed paths.
The argument concerns a fixed candidate, not synthesis of one.

## Two rows

Take n positive, positions a_i and b_i, with one signed path per row.
Require a_i=b_i for every i. For each arc i to j of an arbitrary
directed graph, compare a_i and b_j for equality. Insufficiency means
that some passing filling and failing filling have identical results.
The passing rows coincide at labels x_i. To preserve the path differences,
the other filling must shift the two rows by respective constants s,t.
A split requires distinct shifts. Reflect both fillings about the
alphabet midpoint if necessary so that d=s-t is positive.

Each arc then requires x_j-x_i to avoid both 0 and d. The base labels
fit in the intersection of the alphabet and its translates by -s and
-t, an interval with at most q-d integers. List this interval by
residue modulo d, increasing within each residue, and use consecutive
new colors starting at zero, leaving one unused color between residues.
This fits within q-1 colors. A difference of +1 after relabeling would
require an original difference of +d. Thus there is a homomorphism
to the fixed directed graph on 0 through q-2 forbidding just loops
and arcs i to i+1. Conversely use such colors directly as base values
and shift only row a by one. Every arc is unequal in both fillings.

At q=2 this requires no arcs. At q=3 no vertex may be both a source
of an arc and a target of one. For every q at least four the graph is
semicomplete and contains both 0 to 2 to 0 and 0 to 2 to 1 to 0.
By [Bang-Jensen, Hell and MacGillivray](https://doi.org/10.1137/0401029),
its homomorphism problem is NP-complete. This transfers to insufficiency,
which in general belongs to NP by the pair of fillings.

## Three values and many signed paths

Reduce 3SAT to insufficiency. Each role x has a single signed path
through all positions allocated to it. Each invocation below uses fresh
positions. Adjacent letters in parentheses specify one required pair
and hence one common base label. A role has shift d_x. A Boolean probe
from role x to role y imposes nothing for equal shifts, and otherwise
the second base label minus the first must avoid 0 and d_x-d_y.

* Guard(x,y) creates (x,y) (x,y) and compares the first x with the
  last y. Distinct shifts require at least two available base labels
  in the intersection for both shifts. Thus the span of 0,d_x,d_y
  is at most one. Conversely with span one and distinct shifts use
  the two possible labels in the order avoiding the forbidden difference.
* R(x,y,z) creates (x,y) (y,x) (x,z). Compare first x with middle y,
  and middle x with last z. In a common binary shift range {0,1}
  or {-1,0}, this enforces d_x in {d_y,d_z}. If both comparisons
  cross distinct shifts then y and z have the same shift. Both require
  the same strict order on the same two available labels, impossible
  for three consecutive pairs. With at most one active comparison
  use the two labels feasible for all roles, in the required order.

Guard the anchors A,B. For every other role x add Guard(x,A),
Guard(x,B) and R(x,A,B). If the anchors agree, any differing x and
the anchors are in a common binary range by their guards. R excludes
the difference. Then no pair splits. Thus anchors must differ and
all shifts are in the same binary range by the guards. Conversely
take A at zero and B at one, already splitting an anchor pair.

Now B means true. Give each variable roles v and w for its two literals.
R(A,v,w) and R(B,v,w) enforce complementarity. A clause with literal
roles x,y,z uses a fresh role u and R(u,x,y), R(B,u,z).
The clause holds exactly when those constraints have a solution.
Base labels can be chosen independently for fresh gadgets because
only shifts are shared. This is linear size. Boolean probes are a
matching, including when roles repeat. No additional probes are needed.

## Algorithms and limits

Use collision(blocks, strong, weak, q) to produce a passing and failing
filling or None. For two symbols parity gives the linear test in
STRENGTH.md, with a component flip of the constant filling as witness.
For more symbols enumerate a shift for each signed component and check
that some required block splits. Restrict base labels to those staying
in range and impose the binary exclusions above. The general routine
enumerates bases for q above three. rows specializes the two-row case.

For q=3, c signed components, n positions and m probes, the algorithm
takes O(5^c (n+m)) expected time with ordinary dictionary assumptions.
Any block seeing a nonzero shift has at most two labels available. A
zero-only block involved in an active comparison must avoid the other
endpoint's original and shifted colors. That leaves a choice in {0,2}
for a unit shift and only 1 for a shift of magnitude two. Blocks with
three choices left are unconstrained, so dropping the middle choice
is safe. Encode forbidden pairs as 2-SAT and solve via strongly
connected components as in [Aspvall, Plass and Tarjan](https://mathweb.ucsd.edu/~sbuss/CourseWeb/Math268_2007WS/2SAT.pdf).
This last algorithm was independently supplied by Sol ternary.
The result separates ternary fixed-component tractability from the
two-path hardness at four. It does not model modular differences.
