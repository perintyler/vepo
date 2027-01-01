# Exact deferral under an adversarial invalidation budget

There are n tests of nondecreasing rank. Observe the first rank
containing any failure or report success. Each current test is
known to pass, known to fail, or unknown. At each step any set of
at most d tests may become unknown, with new values independent and
unconstrained. The indices are announced, all other values persist,
and an adaptive deterministic inspector may read up to b current bits
before answering. Assume 1 ≤ d ≤ b and unit inspection costs. The
strategy must work forever. This is a conservative model for the
ranked path in SURGERY.md where one edit invalidates at most two edges.
It also applies to other ordered checks with reliable invalidation
and a uniform bound. Dependencies among values can lower true cost.

## The theorem

Consider all prefixes ending at a rank boundary, including the whole
list. For each let m count tests, u unknowns, f known failures. Define

    D = u                         if m ≤ b and f=0
        0                         if m ≤ b and f>0
        max(0,u−(b−d)ceil(f/d))   if m > b.

Then max D (zero on an empty family) is the **exact minimum worst-case
number of probes needed now** to answer and be ready for every future
step. This value can exceed b only outside a properly maintained run.
In particular the safe states after answering are exactly those with
max D zero. Within a tied rank one known failure already proves failure
of that rank. Cutting through a rank can introduce false obligations.

### Necessity

If f=0, any unknown in the prefix leaves the current answer uncertain.
For a long prefix with positive D and f>0, invalidate d known tests
there each turn, prioritizing failures, and return pass on every fresh
inspection. If fewer than d known tests are available invalidate them
all, leaving m>b unknowns with no known failure. Otherwise each turn
reduces the unknown count by at most b−d, and after ceil(f/d) turns
there are no known failures and still some unknowns. This indistinguishability
argument allows any amount of history or auxiliary state. Finally,
to reach a safe state now, on all-pass responses each probe reduces
each positive D by at most one, proving the minimax lower bound.

### Sufficiency

Test the earliest unknown until max D becomes zero. Each positive
term concerns a prefix containing that test and drops by at least one,
regardless of the response. No zero term becomes positive. With
max D zero the first known failure is definitive, since any earlier
unknown rank without a prior failure would give a positive term.
If there are no known failures all tests must pass.

On an invalidation a short prefix can never require more than b.
In each long prefix at most d tests become unknown and the ceiling
can fall by at most one. Thus the increase is at most d+(b−d)=b.
The same procedure restores the invariant within budget after every
invalidation. Compared with DEFER.md this accounts exactly for short
prefixes and ties, and handles arbitrary d. It optimizes worst-case
repair cost at each step. It need not minimize work on an actual trace
where future invalidations or likely failures are known.

## Implementation

Audit.needed returns max D. repair reads by callback until ready.
step accepts a set of at most d invalidated indices from a ready
state, settles them as necessary and returns the rank or None. The
caller must include every possibly changed result and provide stable
boolean responses. A new instance without status starts all unknown.
The implementation uses a segment tree with a maximum for short
prefixes containing no failure, and one maximum signed long-prefix
deficit per possible incoming failure residue modulo d. Shifting the
residue by a segment's failure count updates the ceiling difference
exactly. Costs are O(nd) auxiliary space, O(d log(n+1)) integer work
per status change and constant time to read the repair cost. Constructing
the tree takes O(nd) summary work plus rank validation.

For a related setting see [Deshpande, Hellerstein and Kletenik](https://arxiv.org/abs/1303.0726)
on stochastic Boolean function evaluation. Here arbitrary invalidations
continue after each answer and there is no distribution on the bits.
