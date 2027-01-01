# Which proposed edits make this file?

Use the literal and named Boolean stages of LINKED.md. Keys are
independently choosable but every occurrence of a key makes the same
choice. Given an exact token sequence as target, compile the entire
set of assignments producing that sequence. Charge integer prices per
enabled key, including negative prices, and retain a second circuit
root for all cheapest assignments. Both roots can feed the verifier
of CHOOSE.md to check a downstream rewrite on the surviving histories.

compile_target(stages, target, costs) expects precisely one price per
key. It returns None if the target cannot be made, otherwise a Target
with choices, root, minimum_root, exact counts, minimum price, one
minimizer (ties by integer mask, first cost key least significant)
and structural width. The optional max_width guard raises OverflowError
if planning would need more joining bits. This is about final output
and does not authorize execution, change base assumptions or certify
that intermediate effects are interchangeable.

## Finding equality can be hard even when finding inequality is easy

Decision is NP-complete even on a binary alphabet with literals and
optional single-token insertions. Every key occurs at most twice and
always emits the same token when enabled. Compare [the bounded-occurrence
pattern matching problem](https://mlschmid.de/preprints/journals/2013_IPL_preprint.pdf),
where variables admit word substitutions. Here it suffices to choose
whether each specified single token is inserted.

The following reduction from 3SAT is due to the independent Sol inverse
author. An equality block for k distinct port bits has the following
optional stages, with subscripts giving keys.

    0_a  1_p1 ... 1_pk  0_b  0_w  1_u1 ... 1_uk  0_w

Its target is 0 followed by k ones and 0. All auxiliary keys are
private. With w enabled its two zeros force a,b and all ports off
and all u keys on. With w disabled a,b must be on and all k ones must
come from ports, forcing every u off. Thus either common value is
possible. Use one block per variable polarity, with one port per
literal occurrence and an extra port per polarity. The two extra
ports of a variable must emit exactly one 1 between them in a separate
block. In each clause the three literal ports plus two fresh slack
insertions must emit 111. This requires at least one true literal.
Separate every block in the layout and target with literal 1000001,
whose occurrences in the target are exactly these separators. Their
ordered copies force block boundaries. Every key now occurs at most
twice. A mask is a polynomial certificate. This contrasts with the
polynomial disproof search in LINKED.md.

## Optimizing the order of joining edits

Choose an ordered full binary tree over stage positions. A key is
external to an interval if it occurs both inside and outside. At a
join count the union of the two child external sets. This is exactly
the number of keys in at least two of left, right and rest. Minimize
the largest count w, then minimize the sum of two to those counts
over joins. An interval DP tests each cut using the maximum of local
charge and the two child minima. A second additive DP uses that global
peak bound everywhere. There are cubic many cut evaluations on bitsets.

At a node keep entries indexed by target start, end and external
assignment. Their circuits represent precisely the choices of keys
wholly internal to the interval that emit that slice given its
external values. Leaves match each possible word, charging and
binding the key only for private leaves. Necessary prefix and suffix
length bounds trim the cursor ranges. Join tables on common cursor
and matching common bits. Multiply the two child circuits and a
leaf binding the newly internal keys. These three scopes are disjoint.
Union results having the same output index. This proves the invariant
by induction. Inside a union the alternatives are disjoint because
given a complete assignment, child external bits and split cursor are
forced. Empty words cause no ambiguity about the cursor.

Hence counts add at unions and multiply at products. Cheapest branches
are retained at unions, including all ties, with both cheapest factors
at products. Prices and mask integers add on disjoint scopes. Each
key is bound and paid exactly once. The circuit may include unreachable
intermediate nodes. With m stages and t target tokens there are at most
(m-1) times (t+1)^3 times 2^w compatible join tuples, since the bits
and three cursors fix both entries. The implementation uses indexed
joins. Count token matching, bitsets, circuit and integer costs separately.
For deeply nested keys 1 through d then d through 1 the width is one
while a direct left-to-right frontier has d live keys.

## The width-one criterion

Put an edge between two keys if some four positions read x,y,x,y.
By Sol parse_width, the minimum width is at least treewidth plus
one of this graph restricted to repeated keys, when nonempty. In any
parse tree the minimal subtree joining the occurrences of each repeated
key contains exactly the charged internal nodes for that key, in
addition to its leaves. These internal nodes form a connected bag
occurrence set. Paths for alternating pairs must meet by embedding
the tree with the leaves in order on the boundary of a disk. This
gives a tree decomposition.

In particular width at most one requires no alternating pair. For
sufficiency delete a constant or singleton key, or compress consecutive
identical keys to one. Undoing a step requires just a new binary node
beside a surviving leaf, with at most its key charged there and no
other charge changed. The one-leaf case is immediate. If stuck, a
shortest gap between repeats must contain a key. All occurrences of
that key are inside the gap by nonalternation, so with no singletons
there is a shorter repeat. This proves the converse. The statement
concerns the structural join measure, even when many entries are empty.
