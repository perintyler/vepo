# Which line identities changed on a single undo?

Use Switch(history) from the all-active UNDO.md state. Each flip(job)
toggles that job and returns an unordered list of changed IDs with
their new visibility. No stable IDs are returned. Materializing a
new ordered file, locating byte offsets, checking authorization and
testing downstream behavior are separate operations.

One-ended atoms always change on their job's flip. For each distinct
two-ended pair of jobs keep a single edge carrying all its IDs. Let
m count these edges. Each endpoint contributes a local condition,
active at birth or inactive at death. Both must hold for visibility.

## Orientation and sparse changes

Orient each edge independently of chronology. Its tail maintains
the edge in a ready list at its head exactly when the tail condition
holds. When flipping a vertex, report every ready incoming edge, since
the head condition now flips. Visit every outgoing edge, toggling its
membership at the head and reporting it iff the head condition holds.
A ready list occupies a preallocated array with an active prefix,
one slot pointer per edge and swap deletion. No search or scan of
empty buckets occurs during a flip.

For maximum outdegree p the flip takes O(1+p+k) work reporting k
changed IDs, in a unit-cost array model with linear output construction.
Input storage plus linear extra space suffices. The Python counters
exclude allocation and bit costs. The best possible worst outgoing
load in this one-endpoint scheme is the pseudoarboricity. This uses
classical [orientation methods](https://doi.org/10.1137/1.9781611974317.10).

To add an edge search from both endpoints along current outgoing edges
for a vertex below capacity. Reverse that path to free a slot and
charge the new edge there. On failure all reached vertices are full
and none has an edge leaving the set. Including the new edge they
capacity by one. The last failed set certifies optimality since each
internal edge must be charged somewhere in it. The prototype can
take quadratic setup work in m. For s vertices the induced density
is bounded by both (s-1)/2 and m/s. Hence p is O(1+sqrt(m)).

## Why an output charge does not remove the dense barrier

Assume the randomized [online Boolean matrix-vector multiplication
conjecture](https://people.csail.mit.edu/virgi/6.s078/papers/omv.pdf).
Even with polynomial preprocessing, a general exact enumerator cannot
guarantee amortized O(1 + m^(1/2-epsilon) + k) for fixed positive
epsilon below 1/2. This is conditional and concerns dense worst cases,
not the observed sparse histories.

For a d by d matrix use one birth per row followed by one death per
column, with one record per 1-entry. Turn all rows off while all deaths
are active, emitting nothing. At the start of each online vector mark
all rows unresolved. Sample the vector's support independently at
rates starting at the largest reciprocal power of two at most 1/d,
doubling through 1. Each stage uses new independent samples. Disable
just the sampled columns, changing no line since all rows are off.
For each unresolved row turn it on and back off. Mark it resolved
positive if there was output. At rate 1 the remaining rows are zero.

For a row with h witnesses the initial expected output is at most two,
including both flips. At subsequent rate r the row survived the
preceding sample with probability at most exp(-hr/2). Expected output
is thus at most 2hr exp(-hr/2). Summing over doubling rates is bounded
by a constant, by geometric growth below hr=1 and exponential decay
above it. So one product takes O(d log(2d)) flips with O(d) expected
output. Vector installation and reading the lists are included.

For an n by n instance partition into square blocks with side d about
n^delta. If setup per block is O(d^C), total setup is O(n^2 d^(C-2))
plus reading the matrix, truly subcubic for sufficiently small fixed
positive delta. Apply the amortized bound to each block's complete
sequence, combining block answers by OR before the next vector.
Expected online cost is O(n^3 d^(-2 epsilon) log(2d) + n^3/d) up to
sampling bit overhead logarithmic in n. This is truly subcubic.
Timeout at three times the expectation bound yields error at most
one third. The reduction relies on exact reports and the ability to
request arbitrary individual flips, including dense histories.
