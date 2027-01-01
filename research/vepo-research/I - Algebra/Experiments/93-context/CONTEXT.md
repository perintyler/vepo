# Universal conversion under change prerequisites

Allow only a family F of legal masks on k Boolean names. An independent
token slot in a stored layout appears always or under a single literal.
Observe the visible word. P ≤ Q means each binary filling of P admits
one filling of Q matching on all legal masks. This same relation works
over any alphabet with at least two symbols. Unlike a fixed-filling
equivalence test, this checks a conversion **before** obtaining the data.

Call S ⊆ F complete when testing P ≤ Q on S gives the right answer
on F for **all** layouts. In the following exact characterization the
positions of the tests in S can be chosen without seeing any layout.

## Two obstructions

S is complete iff both conditions hold.

1. Every feasible literal and feasible pair of literals occurs in S.
2. For no f in F is there a subset of coordinates on which **every**
   member of S differs from f in exactly one position.

The empty subset is allowed, so an empty S cannot certify any nonempty
F. A missed literal is distinguished by comparing no slots with one
guarded slot. For a missed joint occurrence with both guards tested,
reverse the two guarded slots. Their single occurrences fix the copies
and the joint occurrence disproves them. For condition 2 compare one
unconditional slot with a sequence of slots guarded by disagreement
with f on each selected coordinate. The latter word is empty at f.

For sufficiency, every visible target slot must come from a unique
source slot on S. Otherwise marking just one source token separates
two settings. Pair coverage extends three properties to F. Each such
target has a source visible throughout its guard (test the complement
of that source guard). Coactive targets have distinct sources, in
the right order. Thus each source guard A contains a family of disjoint
target guards covering it on S. If some f in A is missed, take those
guards and, if A is conditional, also its complement. Each is a literal
false at f, and exactly one holds at every test. This contradicts
condition 2. The resulting ordered bijections give the required copies.

For example, test just 100, 010, 001 and also allow 000. Every feasible
pair occurs, but one unconditional slot and three positive slots have
different lengths at zero.

## Complexity and constructive alternatives

The obstruction search in context.py returns an explicit negative pair
or None. It can take exponential time. With F listed explicitly,
deciding completeness is coNP-complete even if dropping just one row
and preserving every feasible pair. Membership follows by guessing an
obstruction. Reduce from [Exact Cover, Karp](https://www2.seas.gwu.edu/~simhaweb/champalg/tsp/papers/KarpOriginal.pdf).
Assume every ground element belongs to a set, otherwise use a fixed
negative instance. Append three new elements, each covered only by its
own singleton. Use elements as incidence rows and sets as columns.
Identical rows may be collapsed. Add the all-zero row to F and omit
just this row in S. At least one of the three new rows has zeros at
any chosen pair of columns, preserving pair coverage. A subset of
coordinates as in condition 2 for the zero row is exactly an exact
cover. No row of S can itself witness a violation.

A polynomial construction avoids the search. Retain masks spanning
the rows of all square-free monomials of degree at most two, including
1, over the binary field. Each missed literal pair would give a
degree-two indicator vanishing on that basis but not everywhere.
For condition 2 the parity of differences on the selected coordinates
would be constantly one on the basis yet zero at f. Thus at most
1+k+k(k−1)/2 masks suffice, using only row elimination. This is sharp
in order since for all weight-two masks each positive pair occurs
on only one mask. No expansion in the length of stored words.

## Prerequisite graphs

When both extremes belong to F, condition 1 suffices. For any f,
the disjoint guards from the sufficiency proof are pairwise disjoint
on F by pair coverage. At most one can be positive and one negative
because the extremes are legal. A missing cover by at most two guards
would miss a feasible pair, a singleton, or (if no guards) all masks.
For k=0 explicitly retain the one mask when feasible.

For order ideals of a finite prerequisite poset, take both extremes
and the principal ideal of each event. To realize x enabled and y
disabled when possible, enable exactly x and its prerequisites.
ideal_suite uses at most k+2 masks. If both extremes are mandatory,
the minimum extra masks equal the poset's **2-dimension** (for k≥1).
Assign to each event the set of additional tests enabling it. These
columns must reproduce the reverse order by inclusion, precisely
because every feasible mixed pair is required. Complement the columns
to recover the usual order embedding. Conversely each such embedding
supplies ideal rows after complementation. See [Computational aspects
of the 2-dimension of partially ordered sets](https://doi.org/10.1016/j.tcs.2003.10.029)
for this optimization problem and its hardness.

## Applying tests to a proposed conversion

contextual takes explicit masks. Sweep each output pair to find
intervals of target storage required to copy particular source ranges.
Sort by destination and union translations, rejecting differing
displacements on overlap. Keep one earlier mask reaching the current
right endpoint to certify conflicts. A mismatch needs only one length
witness or two masks and a binary source filling marking one slot.
Unseen slots receive the caller's default token. The compile step uses
O(r log(r+1)) operations for r total aligned runs plus linear input
and per-mask layout scans. All lengths remain binary until concrete
application. The caller must give the generators the full name universe.
A complete suite certifies transport over F. It need not establish
equality of two already chosen private fillings.
