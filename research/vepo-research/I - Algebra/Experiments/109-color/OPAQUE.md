# The exact cost of testing opaque tokens after edits

Take n current slots in c nonempty public groups. Ask whether each
group is internally constant. Values come from an unbounded alphabet.
An overwrite of a single announced slot forgets its old value. Each
probe compares any two current slots for equality, even across groups.
Answer after each overwrite and allow at most two probes per step
forever. Count the worst-case probes required now to establish this
guarantee. The initial information consists only of within-group
equalities and disequalities. Arbitrary consistent values remain
possible. The upper bound uses only within-group probes.

Contract proven equality classes. Build a graph of known disequalities
between the resulting blocks, of weight one plus their slot count.
Let M be the maximum weight of an independent set. The exact cost is

    max(0, M − n − c).

The signed quantities add across groups. In contrast, when the goal
requires a single common value across all groups use c=1 even if the
knowledge graph has several connected components.

## Necessity

Fix a maximizing independent set S. It meets every group. In each
group assign its selected blocks one common symbol, different across
groups. Give every other block its own fresh symbol. Overwrite the
t slots outside selected blocks once each with that group's common
symbol. Before the last answer, all selected blocks and fresh versions
in each group must be connected by positive comparisons or initial
equalities. Otherwise split their disconnected components into distinct
fresh symbols, preserving the full transcript but changing the final
answer. No discarded old token can be a positive bridge since it had
a different symbol. Cross-group queries cannot help on this input.
For q current probes this gives

    q + 2t ≥ |S| + t − c,     q ≥ |S| − t − c = M − n − c.

This includes t=0. In particular the lower bound allows unrestricted
adaptive comparisons and memory of previous answers.

## A deterministic optimal strategy

Within a group with positive signed debt take the intersection I and
union V of all maximum-weight independent sets there. Write m for
their common weight. The weighted form of
[Hajnal's lemma](https://arxiv.org/pdf/0911.1741#page=3) gives
w(I)+w(V) ≥ 2m. Indeed add the sets one by one. If the new set is A
and the old intersection and union are J and U, then (J minus A)
together with (A intersect U) is independent. Every member of A in U
occurred in some old set containing J. Thus the intersection loses
at most the weight gained by the union. Sol color independently
verified this argument and the lower bound.

If I were empty the sum would be at most twice the group's slot count.
If I consisted of one block with s slots in a group of h slots, the
group would have at most h−s+1 blocks. The sum would be at most
(s+1)+(2h−s+1)=2h+2. Positive debt therefore forces two distinct
common blocks. Compare them. Inequality destroys every old optimum.
Equality merges them into one block with combined weight minus one.
Any independent set using it lifts to one containing both, and one
avoiding it already missed the optimum. Thus M falls by at least one
on either response. The code can take any two core blocks in the same
group, since global optima are products of the group optima.

Nonpositive total debt forces the answer. A disequality proves failure.
Without one, M=n plus the block count, so every group must be one
block. An overwrite removes one slot from a block, possibly deleting
the block and its incident edges. This cannot increase M. Adding a new
singleton raises it by at most two. Hence two comparisons suffice
forever. This proof uses the actual logical implications of token
equality, beyond the independent-bit game in DIRECTED.md.

## Hardness of the initial evidence problem

Zero cost is coNP-complete already for one group of singleton blocks.
For an independent-set instance on n vertices with target k add a
disjoint clique of size a=max(1,2k−1−n) and b=a−(2k−1−n) isolated
vertices. All weights are two. If the original independence number
is α then the signed debt becomes 2α−2k+2. Positive cost is exactly
α≥k. See [Karp's clique problem](https://www2.seas.gwu.edu/~simhaweb/champalg/tsp/papers/KarpOriginal.pdf)
by complementation. An independent set witnesses positive cost.

The reference implementation branches on a vertex, splitting
components and memoizing subproblems. Its worst-case time and space
are exponential, with Python recursion limits. This does not imply
that verification from a blank slate requires exponential planning.
It asks for optimal reuse of arbitrary preexisting comparison facts.
