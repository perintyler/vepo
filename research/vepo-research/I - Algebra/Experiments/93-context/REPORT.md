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

## Evidence

Fresh Sol feasible confirmed pair necessity, provided the three-name counterexample and the missing guarded-cover condition. I converted the condition to projected distance one, giving the Exact Cover reduction. This compares slot transport across all fillings. With two fixed plans, reversing optional distinct letters agrees at empty and both singleton settings but fails when both are enabled. Further constraints can increase the difficulty.

Guarded op 3254 from 41a84357af3b5be4e7e5384e40860113fec63f915ecadc8d6cbd913b9277eed3 to 267879e0f7af9cb6a84ead658880fef7fb58ccffe79f63bec1d358ee47dfd565. Clean CLI/MCP 2bb27f6. Explicit Slot sync, 197 retained and three new paths checked for saved contents and mode with new digest verification. Scoped vepo check formatting only with lockfile advisory. Direct 161 tests passed. Use python3.13 -B -P from Slot 19 with research/delta-algebra first and the providers of 87 on PYTHONPATH. Run oracle.py, cover.py and panel.py. Saved outputs matched. Telemetry snapshot 302 MCP, 13,107 CLI, one known absent read.

* Every S ⊆ F on three names, 6,561 cases. 6,115 incomplete by the direct disjoint-cover oracle. Eight incomplete despite feasible pair coverage. The quadratic construction always passed. All returned obstructions matched the explicit converter. All 127 nonempty families of nonempty sets on a three-element universe plus 500 seed 939 controls gave 341 exact covers, in every case matching incompleteness under the reduction. Uncovered elements mapped to a fixed negative instance.
* All eight forward-edge subsets on three names, including redundant dependencies. Exact optimum with mandatory extremes by enumeration matched the embedding calculation. 19,208 two-slot pairs and 3,000 seed 935 shuffled plans over arbitrary domains, 1,247 successes of 22,208. Every result matched direct slot labels and all failed conversions had the indicated obstructions. The 2^200-scale prerequisite chain needed 21 settings and 40 span copies.
* At Git d6036f206787580a4b0f6d8548b43e1579589ecf the pinned provider read 1,591 blobs, 48,886,358 bytes. All **176** available multi-version regular file histories (the plan estimated 177) supply 902 consecutive transitions. For each emit a journal entry containing the applied after blob or pending before blob. Group all afters before all befores, preserving each subsequence. This is a journal model, not a checkout. All 176 universally convertible on prefixes. Only 58 convert on the unrestricted cube. For all 1,078 individual prefixes verified actual words, 478,363,040 output bytes on one side. 47,248,485 stored bytes and 1,804 span copies. Reversing applied entries for the 118 longer histories failed as required (the harness comment about hiding at all-on is inaccurate, all-on already exposes a changed storage order when aligned across settings).
* Synthetic independence between files in consecutive groups of up to six gives 30 products with 1,994,616 total feasible settings. 962 settings sufficed for the shape certificates, with 1,804 copy spans. No product enumeration or provider speed claim. Next test exact equivalence of **fixed** plans under prerequisites, using antichains of maximal events of a smallest disagreement.

Evidence manifest SHA-256 dd6055e4838dd13dc08abd69b18709100dcb469178bc2560f5b2e70235d1170c.
