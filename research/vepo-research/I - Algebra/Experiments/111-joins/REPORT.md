# Separate completion bounds miss the value of hierarchy

A hierarchy is a sequence of successively coarser partitions of n
opaque token slots. Report the first partition whose blocks are not
all internally constant, or success. This models every rank chain of
SURGERY.md. Initial equality classes and known inequalities can cross
the target blocks. At each overwrite of an announced slot permit two
arbitrary comparisons between current tokens. Initial comparisons cost
one each. No finite bound on future steps or alphabet size.

## A necessary bound

Pick a target partition P. Erase any t slots, giving each a new
singleton equality class. Form the join of the resulting knowledge
partition with P, i.e. close under both sets of required equalities.
If a surviving known inequality is internal to a join component skip
this choice. Otherwise let k be the knowledge block count after erasure
and c the number of join components. Then k−c−2t lower bounds the
initial worst-case cost. Take the maximum with zero over all choices.

Assign distinct symbols to the join components. Give erased old
classes having no survivor their own fresh symbols, preserving all
initial evidence. An erased member of a surviving class shares its
old symbol until overwritten. After the t overwrites, all targets
through P pass. Within each join component the k blocks must have
been connected by positive comparison facts or a split would defeat
the answer. Initial equalities are free. Old versions in surviving
classes are already counted with that class, and entirely erased
classes cannot bridge positive paths. At most 2t queries were
available after initialization. This is the static completion bound.

## Failure even to decide safety

On A,B,C,D,E require ABC first and then all five. Know only A≠B
and C≠D. The static bound is zero. The first target needs one erasure
and at most two links, the second needs two erasures and four links.
But overwriting A leaves only C≠D. Two queries cannot restore safety.

On a completion with ABC equal the next two probes must connect
ABC and can use no outside comparison because D and E may be fresh.
If the first pair involves C, take inequality. The other four
vertices remain mutually unconstrained, so OPAQUE.md applied to the
last target requires at least two more comparisons. If the first pair
is AB, take equality. The next comparison must link that block to C.
Take inequality. AB, D and E are now independent with total weight
seven, so even the last target needs one further comparison. This
proves positive cost. The exact solver gives one query now.

## Unbounded separation

Fix h levels and K≥1. At level j add t_j+K+1 slots where t_j counts
all earlier slots. Require the union through j to be one constant
block, leaving later slots unconstrained. Every pair from distinct
levels is known unequal. No internal facts are supplied. For target j
the surviving prefix can use only one level, so at least t_j erasures
are needed. Its required join always costs 2t_j+K links. Thus the
static maximum is exactly K, attained by retaining level j.

On the initial assignment give each level its own constant symbol.
Consider h different continuations of the same initial transcript,
as suggested by independent Sol joinrank. For continuation j overwrite
all earlier slots with level j's symbol. At the end all slots through
j must be connected by positive facts. Only initial comparisons
internal to level j can contribute, since all other original symbols
are different. Its continuation can add at most 2t_j links. Hence at
least K initial comparisons must already be internal to each level.
These sets are disjoint. The true cost is at least hK, with
(K+1)(2^h−1) slots. This proves a growing ratio for this lower bound,
without claiming the best possible ratio or a matching upper bound.

## Small exact strategy synthesis

Universe enumerates partitions of values, not individual alphabets.
Each belief is the set of partitions consistent with a conjunction
of comparison outcomes. Overwriting one slot projects it away and
allows every placement of its replacement. With unbounded fresh
symbols this removes exactly the incident information, retaining
implied facts on the survivors. Partition beliefs are therefore
closed under both comparison and reset.

Ranked starts with every belief forcing the current answer. For each
candidate safe set compute distance by setting cost zero inside it
and otherwise minimizing one plus worst successor cost over informative
comparisons. Both successors are smaller beliefs. Remove candidates
with any reset of distance above two. Iterate to equality. Every safe
strategy survives by induction, and the fixed point gives a strategy
by following the stored minimizing pairs. This is a finite safety
game. See [Reif on games of incomplete information](https://doi.org/10.1016/0022-0000(84)90034-5)
for the broader setting. Here comparison branches and overwrite
projection give concrete finite transitions. Initialization has the
computed distance. Apply reset[belief][slot] before each later repair.
The state space grows very quickly. The implementation is an exact
oracle for small systems, not a scalable production planner.

## Evidence

Sat Dec 19 17:22:34 UTC 2026 Slot 19 op 3289 e4a91cd040cbdbe121d2691b9c84b0b7668cddc0d33ca6e55bd3271b798a48b5 parent 828d4be4b40e206f6079a2b4467e097e046629a3ec379829d42ff8cd9e26cf47. Synced 251 retained and three new paths, scoped fmt only with host lock advisory, 243 direct tests passed. Usage 58 batch edits, one earlier missing read and no bypasses. Replay probe.py check.py policy.py from Slot with research/delta-algebra on PYTHONPATH and python3.13 -B -P. Saved check and policy replays matched byte for byte. Sol joinrank validated the gap and simplified the proof to separate continuations.

The original set-valued probe evaluated 210,874 cases, all chains of nontrivial targets on two through four slots, representative partitions and seeded chains on five. Static bound underestimated in 6,707 false-safety ranked cases, 4,479 ranked positive-bound cases and 12 single-partition positive-bound cases. These counts include repeated sampled templates. Four slots already separate costs: require AB then ABCD with B unequal to C and D. Static one, actual two. The first probe must compare AB, but inequality leaves three independent singleton leaves needing another probe. With five slots even a single target ABC and DE with B=D and C unequal to E shows static one vs actual two, so the absence of cross facts in OPAQUE is important.

The new bitset solver on selected one- and two-level templates reproduced the small false safety witness, plus the six-slot two-level K=1 example (53,071 beliefs, static one vs exact two). Through five slots passed 16,447 compatible policy replies on 2,041 beliefs for successively growing initial segments and 2,500 sequential updates. No claim of a tractable unrestricted solution. Experiment 112 redirects to practical reuse when price changes alter the hierarchy while the underlying code stays fixed.

Evidence manifest SHA-256 0ed0ab454cb0cecfd21c57a478ffa10025b6a0b546c7401dbc9a858cf47f89c2.
