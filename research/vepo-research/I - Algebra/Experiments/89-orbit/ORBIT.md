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
