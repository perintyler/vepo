# Exact comparison with public shapes and private token strings

`equality_suite(first, second)` takes two sequences of lengths.
A stage is (length,) or (name, zero_length, one_length). Each position
of each stored word holds an arbitrary fixed token. The names may be
read repeatedly, and the plans may use different orders or names.
No effects or other control flow. A provider can report exact word
equality on each requested set of enabled names. All replies true
prove equality at every assignment, for **any** contents of those
shapes. This assumes a stable oracle and trusted shapes. The method
does not provide a secrecy guarantee about the bits it observes.

## Test selection

First compare the two affine length functions at zero and by their
coefficients. A mismatch gives one mandatory rejection. Otherwise
each assignment aligns an ordered list of left slots with right slots.
For a suite of settings join all its pairs in a disjoint-set structure.
Passing the suite is precisely constancy of token values within each
component. Thus a suite suffices iff all other settings align positions
inside these same components. Any missed edge across components gives
a binary counterexample by coloring one endpoint's component alone.

Begin with the all-zero and all-one settings, retaining only useful
merges. Give every component a distinct color. Any discrepancy between
the colored plans provides a new setting merging components. Check
simple coincidences directly after coalescing adjacent tests of the
same name. For a common read-once order, single flips suffice after
the baseline by the ordered product identity of BASIS.md. Otherwise
use exact linked comparison, which supports arbitrary repetitions.
When no discrepancy remains, remove redundant settings in reverse
order by replaying their peers. Connectivity only decreases with
deletion, so one pass gives an inclusion-minimal suite.

## At most m+1 comparisons for m test occurrences

Encode binary contents in base three with digits 1 and 2. The output
difference is linear in the stored word codes with coefficients
depending only on the shape. The space of coefficient functions has
dimension at most m+1. Begin with the constant one, the power for
the empty prefix. Each fixed stage contributes the current prefix
power and advances it by constant scaling. At a test the two arm
coefficients sum to the current power, so add at most one dimension.
The next prefix power is a linear combination of the two using
constant length shifts. Both plans share the initial one.

Every retained new setting during construction merges components.
There is a binary filling passing all earlier settings and failing
that one. Hence its coefficient row lies outside their span. This
bounds **all** additions. No enumeration of the Boolean cube is
needed. The algorithm is polynomial in the expanded shape including
all token slots. Large words and the integer operations of general
linked comparison can still be expensive.

## Minimum suite hardness

For each edge uv of a graph, make one output coordinate. On the left
use a pair of one-token words selected by u and on the right a fresh
pair selected by v. The complete comparison graph there is K₂,₂.
A suite is sufficient exactly when it sees at least three different
pairs of values at each edge. In t comparisons the bit columns of
adjacent vertices must both be nonconstant and distinct up to
complement. Those conditions also suffice since with just two
projected pairs one column is constant or they are equal or opposite.

For a graph with an edge this is equivalent to coloring it with
2^(t−1)−1 colors, the nonconstant complement classes. Thus deciding
whether three comparisons suffice is NP-complete even on this fixed
length subclass. Inclusion-minimal does not imply minimum cardinality.
