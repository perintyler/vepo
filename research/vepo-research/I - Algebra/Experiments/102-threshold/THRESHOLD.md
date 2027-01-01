# Exact interfaces for disjoint verification groups

Use SINGLE.md with one pending location and arbitrary ranks. Each
group owns some known failures. Require their supports (unions of
full-size reset footprints touching them) disjoint across groups.
The pending bit and query budget are shared.

On a common scale of R finite ranks plus infinity, give the inspector
a continuation t. It absorbs any pending location of rank at least t
before the current answer is required. This models a separate permanent
failure of rank t. Infinity is ordinary play. Let D_F(t) be all safe
pending locations outside F, allowing imaginary external tests at
each finite rank untouched by resets. Define d_F(t) by the minimum
safe external rank or infinity. Safe external ranks form a final
segment since a later rank only relaxes obligations.

## The product

The public interface consists of the fixed cuts, those t for which
d_F(t)=t. For a disjoint product the interfaces **intersect**. At
continuation t take the greatest common fixed cut s ≤ t. Every pending
location of rank at least s is safe. For earlier locations take the
union of the groups' D sets at s and remove failures. Only the owning
group can contribute a positive answer below s. Thus interface equality
is a congruence for arbitrary disjoint peers observing safety at
locations outside the group. It hides internal choices and does not
cover resets joining groups.

### Proof

Adding failures preserves safety by restoring moves missing the
simulated subset. Reducing t also preserves safety. The map d is
monotone and d(t) ≤ t. If external rank u is safe at t, then D_F(u)
is contained in D_F(t). Run both strategies in parallel with the same
adversarial moves. Follow the real strategy at u until its continuation
fires or the virtual strategy switches. In the first case substitute
the real location for the remaining virtual play since it has rank
at least u and being hit only helps. In the second adopt the virtual
strategy's chosen reset location, available to both. A hit on the
real location already wins. Until the switch the real strategy supplies
the rank check. This argument from independent Sol threshold proves
idempotence of d and equality of D at t and d(t).

Starting at t, take any individual improvement, reducing the cut to
that group's d value. By lifting to the full set and substitution all
such improvements compose. Strict decreases end at the greatest common
fixed cut s since monotonicity preserves all common fixed lower bounds.
Thus every stated positive answer works. This finite fixed-point step
is related to [Apt's constraint propagation framework](https://arxiv.org/abs/cs/9811024).
The game-specific content is the substitution and converse here.

For the converse take x below s that loses in every group at s. If
no group has a failure early enough, the current answer is uncertain.
Otherwise choose a group with an early enough failure. It must have a
losing reset missing x, leaving each possible pending choice unsafe
in its own residual game at s. Retaining x changes no other group.
Any newly deferred location is below s and external to every other
group. It is unsafe there by the fixed-cut property, which persists
under removing failures by subset monotonicity. Induct on total
failures. This proves loss at s and thus at t. Applied to external
tests, it proves that the product's d(t) equals s.

## Tight message size

The minimum cut is always fixed. The remaining R bits are necessary
and sufficient for a deterministic one-way exact summary in the worst
case, even with known pair footprints. For each consecutive pair of
finite ranks put one private pair with endpoints at those ranks.
Failing just the earlier endpoint deletes exactly the later fixed
cut. At that cut its reset allows transfer to the later endpoint.
Above it no transfer can survive, and below it no earlier virtual
rank passes the current gate. A separate permanently failed last-rank
test deletes just infinity. Choose failures independently on this
fixed graph. All 2^R patterns occur. To distinguish a given bit,
attach a permanent failure at that cut if finite and ask about an
external pending test of the predecessor rank. This also proves the
lower bound for ordinary disjoint contexts without a continuation
parameter. For zero ranks the empty message suffices.

## Algorithm

Threshold inherits Single's ordinary locations and strategy API.
fixed returns the R bits. at evaluates a specified continuation.
For each connected failure subset build rows in increasing cut order.
If a child lowers a cut the parent lowers it too. Otherwise each
child is fixed there and an earlier external location can win exactly
if some failure is earlier than the cut and every relevant reset
offers transfer to a safe location. At nonfixed cuts copy the preceding
row by idempotence and monotonicity. At fixed cuts apply the SINGLE
recurrence with immediate accepts. Combine disconnected children by
intersection and local union. Each cached connected subset now costs
polynomial work in input size and ranks. There can still be exponentially
many such subsets. Python recursion depth may limit large instances.
