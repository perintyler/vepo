# An optimal read-once program for future undo

Keep UNDO.md's fixed unique IDs and total order. Permit every subset
of a given set of jobs to be undone. Other jobs are always active.
compile_fragments produces a list of guarded fixed sequences of IDs
and visible(undo) concatenates the enabled sequences. Every ID that
can ever be seen is stored once, and others are omitted. Among all
such read-once lists, even with arbitrary Boolean guards, this uses
the minimum number of fragments. This specializes the effects of
jobs and does not retain original job packets.

Drop a record whose death is always active. Remove any fixed birth
condition. The remaining guards are satisfiable and are identified
by a pair (b,d) of optional independent bits. They require b active
if present, d inactive if present. Because the two jobs are distinct,
different pairs denote different truth tables. Two guards can coexist
iff neither one's birth is the other's death, ignoring missing fields.

## Forced boundaries and commuting words

Any fragment containing an ID must have exactly its truth table.
For each guard consider two successive occurrences of that guard.
A different co-visible guard between forces a split, since some
assignment must emit all three in order. Conversely, if all
intervening guards are disjoint from the shared guard, append the
later ID to the earlier fragment. Start a new fragment at every
forced split and order fragments by their first IDs. The spans of
co-visible fragments are disjoint. Otherwise the start of one would
lie in another and force a split or belong to that very fragment.
Thus every output is preserved, attaining every lower bound at once.

This is a specialization of reduced words in
[graph products of monoids, section 3](https://arxiv.org/pdf/2102.06409).
Each guard supplies a free monoid of ID lists and disjoint guards
commute. The read-once observation contract justifies the converse.
With duplicate storage the optimum can change. For instance a constant
ID, optional ID, constant ID require three fragments but can be
represented by two alternative complete lists if duplication is free.

## Four recent records suffice

Given a query guard find the latest co-visible record. Append to
its group iff it has the same guard. Each record has row b and
column d, using two different negative codes for absence. A query
excludes its death row and birth column. Maintain at most four
records newest first. Prepend the new one. For reduction retain the
newest p, then for each of its coordinates retain the first record
R differing there, if any. Also keep the first differing there
that differs from R in the opposite coordinate. These are enough
since any query missing p excludes one of its coordinates. If it
also misses the corresponding R, it excludes precisely R's other
coordinate as well. The fallbacks then answer the query. Retained
winners remain sufficient on prepend.

For the size bound allow arbitrary single row and column exclusions,
including excluding unused values. Each retained entry can be first
for such a query by construction. Associate (b,d) with (1,b,d,bd).
Excluding row y and column x is the nonzero test (b-y)(d-x) on this
vector. Each winner has a linear functional vanishing on all newer
entries but not itself. Hence the retained vectors are independent,
at most four. This is related to [weighted representative families](https://arxiv.org/abs/1304.4626).
Even chronological records can require four winners. Newest first take
(1,3),(2,3),(4,6),(5,7). Query respectively constant, death 1 alone,
birth 3 alone and (3,4). Each wins once. This is a bound on winner
records, not on arbitrary compressed bits.

Compilation takes linear expected work with ordinary set operations
and amortized list appends. It stores the program, permission set
and constant-size recent summary. visible takes one guard check per
fragment plus output and undo set work. Indexing, constructing the
order and preserving future operations outside the contract are
separate concerns.
