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

## Algebra 118 evidence

Sat Dec 19 18:00:59 UTC 2026 Slot 19, Git d6036f206787580a4b0f6d8548b43e1579589ecf,
CLI MCP 2bb27f6. Parent fbc766967d42c382e0fa59c121455980563ee875014a6138f3901a6e9ca67f29 saved ed7aa4323f8ff26126a8f11f6c644e0513c32e2cd69e7ddfffd6c308d7bbead7 op 3303.
Batch digests and Slot sync audited 275 paths including 272 retained.
Scoped Vepo check fmt only with host lock warning, 276 direct tests.
Replay python3.13 -B -P on oracle.py and panel.py from Slot, with
research/delta-algebra on PYTHONPATH. Exact saved replays matched.
Fresh Sol fragments validated proof and supplied four-record algorithm.
Adjusted sharp example to chronological probes. Costs unknown.

114150 history and permission combinations, 353673 masks and 2644986
permutations summed across four job-count controls. Maximum 1672956
within one control. 735000 latest-compatible queries checked.
419 Git file histories as in 117, file revision jobs. All 713 sampled
full, 1167 exhaustive recent (last three per file) and 662 sampled sparse
(every third job) images matched ID replay. At full permissions 246840
atoms collapsed into 64849 fragments, identical to plain runs. Recent
dropped 40625 atoms, reducing retained line payload from 8530250 to
7500723 bytes before metadata, guard checks 1345038 to 290075 across
tested outputs. No improvement over plain runs there either. Sparse
dropped 47367 atoms, 33991 runs down to 33959 fragments in 10 files.
This gives little reason to prefer commutation alone for these traces.
Output writes still required. Next optimize individual undo changes.

Evidence manifest SHA-256 bfcc150a1ed6a493542e7b8768ecdaea99743b941bd06b997dbecc6d05ed6620.
