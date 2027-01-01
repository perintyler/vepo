# Chronology is a complete price test for chain-local charges

Fix a partial order on n jobs and number them in one linear extension.
Legal labels 0 through h−1 are nondecreasing along the order. A price
is a sum of arbitrary integer functions, each supported on a chain of
at most d jobs. Include constants. Two such prices agree on **all**
legal schedules iff they agree on the following special schedules in
the one chosen chronology.

## A canonical basis

For each chain i₁<…<iₖ of size k≤d, use all products of tests x_i≥t_i
with strictly increasing thresholds from 1 through h−1. Include the
empty product. The number B is the sum over k of the number of k-job
chains times binomial(h−1,k). Test each product on its least
chronological satisfying profile. Start at zero, stepping up to t_i
at each indicated job and maintaining that level until the next step.

Arbitrary functions on a chain extend to its full label product.
Expand by finite differences on thresholds in each coordinate. If an
earlier job already requires at least as high a label, a later
threshold is redundant on all legal assignments. Drop all but the
strict record highs. Thus the listed products span the price class.
Every product is itself an allowed term.

The step profiles are distinct, since their jumps recover the product.
Product A is true at profile B exactly when A's profile is pointwise
at most B's. Therefore the evaluation matrix is the incidence matrix
of this order with ones on the diagonal and zeros above it in any
linear extension. Lexicographic order suffices. Integer forward
substitution recovers unique coefficients. This is an application of
finite partially ordered sets to order-preserving labelings. Compare
[Stanley's order polytopes](https://math.mit.edu/~rstan/pubs/pubfiles/66.pdf).

Even adaptive integer scalar queries on arbitrary legal profiles need
B calls in the worst case. On the zero transcript fewer rows would
have a nonzero rational kernel, and clearing denominators gives another
integer price consistent with every reply. This concerns unrestricted
coefficients. Sparse or physically constrained objectives may cost less.
Chain locality is essential. On incomparable binary jobs i before j in
the chosen chronology, the charge [x_i>x_j] vanishes on chronological
tests yet equals one on a legal assignment.

Call chain.recover(n, h, order, arity, quote) where order supplies pairs
in topological order. The dense reference uses pairwise comparisons
of profiles and products. Expansion.price assumes legal labels and the
original poset. Run python3.13 -B -m unittest test_chain here.

## Collapsing all contiguous batch prices to pairs

A path's touches form a chain, so its jobs in a given phase form one
interval or are absent. Give a nonempty interval [a,b] a cost g(a,b),
possibly different for each phase. Set empty interval costs to zero.
chain.intervals returns

    c(i,j) = g(i,j) − g(i+1,j) − g(i,j−1) + g(i+1,j−1).

Summing c over a≤i≤j≤b telescopes to g(a,b). Thus the entire cost is
a sum over endpoint pairs in the same phase, with diagonal terms unary.
For a fixed phase t the indicator for both endpoints is

    [x_i≥t] (1−[x_j≥t+1]).

Only adjacent threshold pairs are needed, even for arbitrary functions
of the ordered edits inside the run. This requires phase-independent
path order and known run prices. It cannot directly price interactions
between unrelated files in the same phase.

## Net writes after composition

Use exact guarded transitions on globally prefix-incomparable names,
one change per job and path, with absence an ordinary state. Include
type, mode and identity in state equality. For each job i form a sparse
vector v_i over (path,state) coordinates, adding one at each new state
and subtracting one at each old state. Within a phase the changes on
each path telescope to the run's final state minus its initial state.
Half the squared norm of the phase sum is exactly the number of net
leaf writes. Sum over phases and expand the squares to obtain

    writes = writes for one phase
             + sum over i<j of (−v_i·v_j) [x_i<x_j].

Only jobs sharing paths can contribute. Keep the original order rules
even for zero coefficients. A three-step alternation A→B→A→B gives
weights 2, −2, 2 on pairs (0,1),(0,2),(1,2). All three steps in one
phase cost one write. Isolating each costs three. Alternating forever
makes the explicit expansion quadratic, whereas endpoint comparisons
or sparse vectors allow one schedule to be priced in a linear scan.
chain.writes constructs the pair representation by indexing the sparse
coordinates. Shape checks and guard reads are separate costs. The
observer is the exact partial tree function of the entire transaction
and the cost counts net writes of the compiled phases.

## Evidence and certificate transfer

On 520 seeded posets, 3,625 chronological probes recovered prices on
all 40,955 legal assignments out of 165,810 vectors. For 1,089 words
of up to five transitions on three states, 51,255 schedules checked
the interval identity for arbitrary costs and the signed write formula.

On Git d6036f206787580a4b0f6d8548b43e1579589ecf, 15 schedules including
nine nonchronological orders checked actual index writes against the
formula, the final typed snapshot and the normalized guarded plan.
The one-phase cost is 425. Every job in a separate phase costs 1,756.
There are 774 distinct pair weights, all positive here. Relative to
guard-root split multiplicities only two changed. Jobs (50,74) have
weight two instead of one and (55,74) have twelve instead of six.

Let D denote displacement as in OPTIMA.md. Write G for roots and W
for net writes. On **every** legal schedule in this history,

    D+W = D+G−7 + [x_50<x_74] + 6[x_55<x_74].

This lower bound becomes equality on every certified root optimum.
Checking the filtered winners shows that all 8 schedules at three phases
and all 216 at four preserve both ties. Thus exactly the same schedules
minimize the new price, with minima 559 and 600 respectively. No new
search was necessary. This transfer follows from nonnegative corrections
vanishing at all old optima. It is specific to the history and the
stated costs. Arbitrary signed changes need separate analysis.

Sat Dec 19 19:33:06 UTC 2026 parent 8dc284af68d36ddb5fdf19e37326b5301de3d83e49e84674da5c9b5577b9124e new 3bf24262eae1927bf23697ba5a362dc7d87c1bf18345f3c908c22c91d701298e op 3340, clean Vepo CLI MCP 2bb27f6. Sync lifted 0. Verified 337 retained and 3 additions modes bytes. Scoped vepo check passed fmt only with host lockfile advisory. 353 Python direct tests passed and three saved replay byte matches. Replay python3.13 -B -P on oracle.py panel.py transfer.py from Slot with PYTHONPATH absolute paths research/delta-algebra and this folder in order plus pinned earlier test paths as in ledger runs. Fresh Sol chain_review, cost unknown, confirmed and sharpened adjacent threshold system and sparse inversion. Pilot solve.py deliberately unrun because transfer proved both exact optima without optimizer. Next extend to all index operations.

Evidence manifest SHA-256 462463fe835e76645fb655dd7082a886a4448af09d8aa8e2611534e2f877bac2.
