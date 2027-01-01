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

## Comparisons and replay

Compare [Meagher and Stevens on covering arrays on graphs](https://www.sciencedirect.com/science/article/pii/S0095895605000419). They require all projected pairs. For the one-token comparison construction of independent Sol suite, observing three of four is sufficient by transitivity. The exact optimum for graphs with edges is 1+ceil(log₂(χ+1)). An initial alternative construction used both orientations of a pair of optional tokens, requiring both opposite settings and one equal setting. The one-coordinate construction gives the sharper result for every t. Even a full plan with repeated names can have constant output length. This model assumes ordered tokens and no sharing constraints between stored positions. Requiring equality for every unconstrained filling remains sufficient when fillings are further restricted, although it may use unneeded tests.

Guarded op 3241 from 40a39b530e1d80c6b6a19e6fc2ba52dd300d7c1735b380a9c2ab752654264cf1 to 214bdb3bd2492c10e678eba251a448ec80fcb342ee45fe585f7be5e3066c8873. Clean CLI MCP 2bb27f6 matched upstream. Explicit Slot sync and saved check of 179 retained and three added paths, byte and mode audit, MCP digest guard. Scoped vepo check ran formatting only with lockfile advisory. Direct unittest suite passed 125. As in 84 run python3.13 -B -P with saved research/delta-algebra first and providers on PYTHONPATH, on oracle.py and fast.py. Saved outputs matched. To reconstruct the initial comparison, use original.py as suite.py in a separate temporary directory first on PYTHONPATH and run panel.py or oracle.py. Preserve the original oracle.initial and panel.txt. The first attempted fast.py had a generated newline error (fast.aftererr) fixed before its trials.

* Exhausted both sides through two stages among seven shapes (fixed one and two names with lengths 01,10,11), then 2,500 seed 870 shuffled shapes. In 5,749 cases, independently computed partitions over every assignment and checked every single deletion. No wrong or redundant final suite. 10,858 comparisons vs 44,872 exhaustive across these controls, including 2,950 immediate length obstructions. All 63 nonempty graphs on four vertices agreed with the exact formula by exhaustive suite and coloring search. Seven instances took four settings where three suffice. The others matched optimum.
* Same 71 Git cases as 85 at d6036f206787580a4b0f6d8548b43e1579589ecf. 1,591 provider reads, 48,886,358 bytes. 1,999,775 candidate bytes and 399,992 line alignment cells. Cyclic, split each named stage into two tests for the same name with respective opposite arm empty. 136 probes vs 276 full, all equal. Cyclic against single switch, 117 probes, 40 equal. Independent against split, 136 probes vs 4,588,932 full. Independent bytes against 81's per-file budget at original independent read count, also 136 probes. All byte and independent splits equal. These are complete suites, not early exits.
* Coalescing and the common-order shortcut kept the same aggregate suite sizes. For the split cases each avoided 1,410,795 term visits in 71's contraction. For the cyclic mismatch contrast visits fell from 817,002 to 1,011. For bytes the shortcut replaced 406,325 visits with 181 singleton comparisons and six direct structural coincidences. The byte solver still expanded 529,045 private position identifiers and replayed 461,502 aligned pairs for pruning. Different operations, no timing or deployment inference. Oracle labels and byte payload stay separate from public shapes, although the harness has both to check correctness.
* Vepo telemetry 259 MCP, 10,652 CLI, one previously known absent read. Next eliminate dependence on expanded lengths for comparison selection, even for long binary descriptors.

Evidence manifest SHA-256 b355051402cf8372193d6a7ba6b0506e105eba916d3ab1a0d9da36e9cb3f3e3f.
