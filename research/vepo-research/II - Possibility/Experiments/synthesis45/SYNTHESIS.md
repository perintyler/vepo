# Reconstruct a source projection with bounded search

Given three pinned revisions, choose hunks from the first two that minimize
line insertions and deletions to the third under the rules in EDIT_SEARCH.md.
From the Vepo root, with CPython 3.13 and three full Git or Delta IDs, run

    python3.13 -B research/possibility/synthesis.py OLD NEW TARGET --max-nodes 16

The command reads crates/**/*.rs from each snapshot. A missing file and an
empty one both contribute no records. LF is retained and a substitution costs
two. Matching is exact within a path. There are no moves across paths.
The lexical provider and use rule is deliberately narrow. A winning program
can fail to parse, bind or build. An endpoint can contain exempt demands.

The result includes a hexadecimal mask, a checked upper cost, a lower bound
and the minimum ignoring the clauses (unrestricted). The field exact means
the bounds coincide. Ties are arbitrary. The field root_bound is the first
unary relaxation before repricing any local residual. It is null if that
cut was unnecessary or skipped. The field root_pins counts choices fixed by
the root threshold pass, or zero if that pass was unnecessary. To recover
the projected bytes use the same interpreter and endpoint maps.

    from line_edits import compile_family
    from synthesis import synthesize

    result = synthesize(old, new, target, max_nodes=16)
    witness = compile_family(old, new).materialize(result.mask)

Only use trusted, bounded inputs. No source is installed or executed. The node
budget ranges from zero to 5000. If it expires the remaining queue gives the
interval. Hard input and work limits raise OverflowError, with no partial
claim. The snapshot limits apply after acquisition. Each map allows 10000
paths, 16 MiB and 15000 records per path. Limits include 10000 choices,
100000 clauses, ten million residual arc visits, 1.6 million token updates,
200 million nominal 64-column row blocks and 90 million scalar scan columns.
The history estimate limits nominal bit planes to 96 MiB per path. It does
not bound process memory, mapping overhead or cost of diff and rule discovery.

## Packed alignment

A path is a series of constant words and binary menus. Each choice occurs
once. Let D(j) be the minimum cost through a prefix of sites against the
first j target records. D(0) and threshold planes for

    a(j) = 1 + D(j-1) - D(j) in {0,1,2}

determine the row. Editing the last target record by insertion or deletion
bounds adjacent differences by one. Pointwise minimum preserves this
property. For one new token let M be its target match mask. Savings E from
the delete-everywhere update satisfy

    E(0) = 0
    E(j) = max(0, max(E(j-1), 2 M(j)) - a(j))
    a'(j) = max(a(j), 2 M(j), E(j-1)) - E(j-1).

The recurrence minimizes deletion, insertion and exact match. Savings of
two start at matches with slope zero. Savings of at least one start at
matches with slope at most one or when slope one follows savings of two.
Both propagate through zero slopes. Adding the union of seed and propagation
bits to the seed yields exactly these carry-outs. Scalar scans merge arms.
The trace saves one winner bit per prefix at each join and one positive
saving bit per token and nonempty prefix. When deletion loses, the rightmost
equal token k at or before j is optimal because D(k-1)-(k-1) is nonincreasing.
Insert the remaining target suffix and resume at k-1.

With target length n, total emitted records r, h sites, u distinct target
records and Q=ceil((n+1)/w) words at width w, one pass costs
O((r+n)Q+h(n+1)) word operations besides hashing and input. Trace and match
planes take O((r+h+u+1)Q) words. The history of candidates is never enumerated.
Compare [graph alignment](https://pmc.ncbi.nlm.nih.gov/articles/PMC6761980/)
and the independent [pairwise LCS check](https://www.cantab.net/users/mmlist/ll/Publications/1986IPL/).

## Bounds and search

Project a path objective f onto the variables mentioned by clauses. Start
with residual f and minimum m. For each such site i and value b in sequence,
subtract its current conditional minimum minus m from that arm. Both arms
now have conditional minimum m. The new residual keeps global minimum m.
Thus m plus the extracted unary prices is a pointwise lower bound. A single
reverse pass provides the suffix row at each site. The conditional minimum
is the minimum prefix plus suffix over cuts of the target. All earlier
subtractions are in the prefix. Row offsets can be negative. This is a
specialized [cost projection](https://www.ijcai.org/Proceedings/09/Papers/099.pdf).

Optimize the sum of these bounds by the existing closure cut. Pending
clauses are relaxed. On a violation split a free literal both ways.
Otherwise optimize all unpriced choices independently for a legal witness.
Let U be the incumbent and G the current cut bound. If G is already at
least U the node closes. Otherwise every strictly better solution preserves
each residual arc of capacity at least U-G. Indeed the outgoing residual
capacity of its cut equals the unary cost minus G. Reachability from the
source and to the sink fixes necessary pins. See also
[graph-cut min-marginals](https://radar.brookes.ac.uk/radar/file/99ce2936-544b-b4a3-9438-8451ab4045ff/1/torr2008measuring.pdf).

For each path where the witness exceeds its unary bound, minimize that
nonnegative excess under the pins by alignment with the unary costs
subtracted. Add these independent minima to G. Never add them to a stronger
ancestral bound, which could double count. If still open, branch on a free
priced choice on an excess path. If none exists, each such path has its
priced choices fixed and its exact excess is already included, closing
the node. Pins inherited by both children need hold only for improvements.
The incumbent never increases. At a node boundary the lesser of U and the
least queued bound covers every solution. An empty queue proves optimality.
Each split fixes another variable, so unrestricted search terminates, with
exponentially many nodes possible. Structural savings depend on how much
alignment cost the unary lower bound captures, and on implication strength.
