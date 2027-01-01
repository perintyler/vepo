# Equations on private histories without expanding the files

Given n ordered opaque tokens, a translation (a,b,w) equates the
substrings of width w starting at a and b. Indices start at zero.
For concatenation plans with given arm lengths, number all private
slots consecutively in arm order, first left then right. A mask
selects a list of intervals on each side. Sweep them together,
cutting at either side's boundaries. Unequal length forces rejection.
Otherwise each overlapping run yields one translation. The number of
translations is linear in the stage count per mask. Arbitrary prior
sharing of positions can also be imposed by additional equations.

**Implication.** Let C(E) count equivalence classes of positions under
edges in E. Over alphabet size q≥2, E has q^C(E) fillings. Thus
E implies F exactly when C(E) = C(E ∪ F), since adding edges only
coarsens the partition. For the converse with a concrete witness, if
the count drops, some individual added edge crosses two old classes.
Bisect the list, then the width of the remaining translation, always
comparing with the original E. Mark one endpoint's entire old class 1
and all others 0. Function separate implements this using logarithmically
many additional counts and returns random access to that filling.
An empty universe or width zero requires no special case in the proof.

## Implementation

We specialize [Agol, Hass and Thurston, Theorem 12](https://arxiv.org/abs/math/0205057)
to order-preserving pairings. Before the algorithm, union source ranges
with a common translation where overlapping or touching. In each round
remove identities and isolated stretches, counting one new class per
isolated position. A periodic pairing of step p and width ≥p connects
equal residues modulo p on its entire span. Merge two such spans with
overlap at least the sum of the steps by their gcd. The overlap contains
a complete set of residues of one period and its shift by the other,
so it enforces exactly the gcd relation. Iterate until none qualifies.

Take the rightmost-ending pairing, widest then largest shift on ties.
Translate both endpoints of any other pairing as far left as possible
by this one, shifting each entire interval independently when contained
in its range. This preserves the generated relation, since each moved
point stays equivalent by the retained pairing. The rightmost suffix
now touched only by the maximal pairing can be removed. Each of its
points maps backward by repeated shifts to the first surviving point
of the same chain. Paths that pass through this suffix add no relations
between surviving positions. Keep any remaining prefix of the pairing.

Partition.steps records contractions and truncations. The forward map
rewrites a truncated index by a single remainder operation. Each static
gap emits a consecutive range of fresh labels for its own positions,
and changes all later indices by its width. Thus label gives one
parameter per class, a bijective description of **all** solutions.
No choice of a letter per position is required to calculate the labels.
The published polynomial bound in the number of translations and log n
applies before the engineering round cap, since eliminating duplicates
and identities just removes restrictions already represented, and we
start with the coalesced input. An exhausted budget raises an exception.

## Application

orbit_suite augments the comparison basis from FLAT.md with both
extremes, then drops tests in reverse order whenever the class count
is unchanged. Test the two extremes as a group first for larger sets.
Every kept test is necessary within the surviving suite by monotonicity.
The resulting suite has the guarantee of the initial basis, including
any randomized risk. A supplied list of masks admits deterministic
implication checking in binary input size. Producing a complete initial
list still inherits the width or probability limits in FLAT.md. A
minimum-cardinality solution is already hard for one-letter arms.
This computes exact constraints on concatenation under linked Boolean
decisions, with no inference about effects or about arbitrary software.

## Evidence

Guarded op 3245 from a8d2ecd51bdf0e51ff39ba6d7b25c3f055c41cb848cd464df800ea4e32129af4 to 71bbd4e5ed779d4c1750c272f8c1693ce3f40a083af0f1d4a04a4534788717d7. Clean CLI MCP 2bb27f6 matched main. Explicit Slot 19 sync and byte/mode audit of 185 retained and three additions, plus digest checks by MCP. Scoped vepo check ran fmt alone with lockfile advisory. Direct suite passed 137. Run python3.13 -B -P on validate.py, oracle.py and panel.py from the Slot with research/delta-algebra and the providers of 87 first on PYTHONPATH. Saved replays matched *.right. For initial controls use pilot.py as orbit.py first on the path and compare validate.txt, oracle.initial, panel.initial. One mistaken unit assertion preserved as test_first.py and initial.txt. With an optional 11-letter word left or right of a separate literal, both settings are essential. Full alignment can match distinct literal endpoints, which the empty setting directly compares. Corrected with an explicit witness.

* All 38,039 sets of up to three distinct nontrivial translations on 0 to 7 slots plus 9,500 seed 891 randomized controls through 65 slots. All class counts, density and label partitions matched explicit closure. 569,707 positions checked. Twelve tests with 2^200+1 positions checked one or two period constraints against known counts.
* The 5,749 shapes of 87. Every setting family matched the exhaustive partition. Every deletion changed the answer, including 7,927 binary witnesses actually generated and checked against every remaining test for equal lengths. 10,877 probes vs 14,678 in 88 and 10,858 in 87. Inclusion minimality leaves an optimization gap. Coalescing, binary-search gap displacement and simultaneous pruning when both extremes imply everything reduced count rounds from 227,685 to 180,696. This excludes witness work.
* Git at d6036f206787580a4b0f6d8548b43e1579589ecf, 71 cases from 1,591 provider reads of 48,886,358 bytes, same controls as 87. All answers matched. Cyclic split 136 probes and cyclic vs single decision 117 (31 disagreements), of 276 each. Independent split and independent byte proposals both 136 of 4,588,932. All four sums match 87 with no expansion of private positions for selection. The cyclic vs single comparison inspected ten more emitted tokens than 87. The byte variant reduced 88's 258 comparisons to 136 and emitted 919,306 bytes instead of 1,875,574. The initial 30,971 orbit rounds became 1,947 across 244 counts, 16,513 distinct pairings summed over calls became 1,610 after coalescing. These units do not give a runtime comparison. Actual providers and validators still accessed file contents.
* Fresh Sol necessity independently gave the bisection certificate and a stronger straight-line grammar construction in necessity.md via marked intervals. The implemented step log supports random access directly. Telemetry 273 MCP and 11,450 CLI, one known absent read. Next decide when every source filling can be transported across schemas.

Evidence manifest SHA-256 ed6bad5118d7c304bced5f4c8f9ba353df75460558195fc7581789c6d0c21cf2.
