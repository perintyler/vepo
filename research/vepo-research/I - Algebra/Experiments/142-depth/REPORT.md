# How many probes without directory advice?

Take the same prefix-free snapshots and typed point and subtree count
queries as SHAPE.md, with no child listings or reference snapshot.
Require a deterministic exact verdict for all inputs. Compare the
worst depth over successful inputs and over all inputs. This distinction
relates to [instance complexity in decision trees](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.ITCS.2020.56).
Here the tests are nested count observations plus point equality.
Costs exclude local computation and construction of the strategy.

## Exact minimax for one name

For a depth d≥1 path, rejecting every comparable leaf has minimax
cost P(d) = 1 + ceil(log2 d), even if only successful depths count.
The same formula holds for requiring point absence along d nested
names without requiring vacancy below the last.

For vacancy with d=1 ask one count. Otherwise binary search for the
deepest nonempty subtree along the chain, treating no such subtree as
position one. This uses counts only from position two on. Reject a
positive final position if vacancy is required. Otherwise ask whether
the candidate carries a leaf. Earlier positions cannot hold leaves
because a deeper subtree is occupied. Later positions are empty.
Folding all-empty into the first position is safe because that point
probe will report absence.

For the lower bound use singleton successes at fresh offshoots just
below positions 1 through d−1, plus position zero outside the first
subtree. For each positive position i the failure with the leaf at
i gives identical count answers and requires a typed query at i.
Also take a failure at a fresh child below position d. Off-chain
probes are uninformative by choosing fresh names beyond the finite
queries in this binary-answer experiment through the proposed bound
q. The virtual total is always one.

On the transcripts of successes and the hidden descendant failure,
typed answers are all absent. Contract those probes, leaving a binary
count tree of depth at most q (truncate the failure at q if needed).
The failure must have a separate leaf. At a leaf of count depth h
containing b positive-position successes, at least b typed probes
were necessary. Thus 2^(q−h) ≥ 2^b ≥ 2b. These disjoint leaf budgets
sum to at most 2^q. The hidden failure consumes at least one more unit,
so 2^q ≥ 2(d−1)+1 and hence at least 2d for q≥1. Zero queries cannot
decide the problem. For point absence only, use successes at positions
1 through d with the corresponding typed failures. The same budget
gives 2^q ≥ 2d directly. These proofs allow adaptive interleaving.

## Branching and independent obligations

Read mandatory exact leaves I first. They protect their strict
ancestors. Remove those ancestors and the virtual root from the trie
of vacant names E. Group each remaining component into maximal chains
running down to and including the next branching point or terminal.
Give each such segment weight P(length). Let L be |I| plus the heaviest
antichain weight in this segment forest, found by maximizing between
taking each segment and taking the best union below it.

L is a lower bound even on worst successful depth. Put independent
singleton families at the chosen incomparable segments. Use the
point-only family at internal segments with fresh offshoots avoiding
all guard children. For terminal segments place position zero at a
fresh sibling of their first node. Use distinct names. All shared
ancestor counts are constant. An informative probe belongs to one
family, and each exact leaf must also be read. More explicitly, in
each family retain a possible-success set with its failure alternatives.
On a probe choose a reply retaining success and decreasing the optimal
remaining successful depth by at most one, as guaranteed by the
decision-tree recurrence. A remaining local ambiguity gives a global
failure by changing just that family. This proves addition even for
interleaved strategies. Arbitrarily long shared stems with short
private tails explain why pricing only terminal segments misses work.

Conversely ask the count at each segment head, pruning below zeros.
Only deepest positive segments need search. Ancestors of any positive
child are protected. Search each such segment by the path method,
requiring vacancy only at terminals. A positive singleton terminal
rejects immediately. The searched segments form an antichain, so the
upper bound is L plus at most 2|E|−1 head counts for nonempty E, since
every internal segment branches. A component consisting of one segment
needs no head query. Thus both bounds coincide on separated chains.
The ratio is below three for positive L since L≥|E|. The lower bound
applies to a worst case, never to a particular favorable snapshot.

A different guaranteed bound partitions all remaining nodes into
nested chains ending at E, assigning each shared segment to its first
terminal. Add P over these chains and |I|. Since P(d)≤d, this always
matches or improves the straightforward shared prefix guarantee.
Neither upper bound is claimed optimal on arbitrary branching tries.

## Evidence

Run python3.13 -B -m unittest test_depth here. Use compile_forest
and call accepts(leaf, count) against one valid snapshot. partition
provides the alternative chain strategy after checking inputs.

Exact minimax recursion over the hard families agreed for both
questions through length ten. Another 6,480 singleton checks through
depth 80 and 19,035 small branching tests matched direct validation.
Git d6036f206787580a4b0f6d8548b43e1579589ecf supplied eight schedules.
Every actual plan passed and reached the typed target. 375 phase
corruptions were rejected. The table includes mandatory reads.
Bounds add **separate** worst cases per phase. Whole-history adversaries
may be constrained by state transfer.

| Schedule | Sum L | Chain bound | Chains used | Segment bound | Segments used |
| --- | ---: | ---: | ---: | ---: | ---: |
| One phase | 449 | 513 | 504 | 935 | 19 |
| Four chronological | 655 | 717 | 707 | 981 | 415 |
| Four from cert4.json | 509 | 574 | 564 | 847 | 280 |
| Each commit | 1839 | 1914 | 1893 | 2146 | 1743 |

The segment strategy exploits actual zeros but has a loose guarantee
here. Even the independent-phase lower bound says little about future
checks once a transaction has already validated related paths. That
requires explicit rules for what can change between validations.

Sat Dec 19 19:49:30 UTC 2026 parent 16a1fd25e9e4c8fc8666c33175e19f5fe879866b95bf5defbe8be9a3b7a5b6fe new f01bf6fe2da8eab038e5ad486819f656b84de29eda2120d7507f920aa341e0bd op 3346. Clean CLI MCP 2bb27f6 verified 349 retained files and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host lockfile warning. 367 direct Python tests passed. From Slot export PYTHONPATH="$PWD/research/delta-algebra" then python3.13 -B -P on oracle.py and panel.py here. Pilot preceded additional chain baseline, both final outputs matched saved replays. Sol depth_review confirmed depth via interval recursion and private tails. We used hidden descendant and typed point probe to close cases as noted in validator.md. Cost unknown. Next choose snapshot probes with explicit continuity between revisions.

Evidence manifest SHA-256 84125a0be551d8d789d4487f20d4fcbe4cd0a0637eedaea3d9bb32a25c893351.
