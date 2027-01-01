# Optimizing inspections over a history

Start from fixed statuses. Charge initialization and each step of a
finite trace of singleton or pair invalidations. At every observation
require the DIRECTED.md certificate for **all** continuations, even if
the next edit is predicted. Two probes per edit, unlimited at setup.
The objective is minimum worst-case total probes for the trace.
The offline algorithm knows the edit indices but no query results.

## A cache of pending tests

A worst case is all passing replies. For a lower bound take that
branch. For an upper bound follow its schedule under arbitrary
answers, storing every actual failure until invalidated. Correct each
answer to the earliest surviving actual failure, including initial
ones. The simulation's current information suffices, by monotonicity
of safety under additional failures. A trace prediction error permits
falling back immediately to the two-probe policy on the actual state.

Each initially pending or freshly invalidated bit starts a lifetime
ending just before its next invalidation, or at the horizon. Checking
it once pays for that lifetime, after which it is resolved. At a given
prefix P let c(P)=I+2|L|−|W| as in DIRECTED.md. At most c(P) pending
bits may be exposed in P, meaning present and outside W. Under passing
replies c depends only on the surviving initial failures. It cannot
increase as failures disappear. Removing an isolated failure deletes
one credit or more, and removing one forced edge loses two credits
and releases at most two endpoints.

Within a step the exposed sets grow with the prefix. Across steps an
active pending bit once exposed at P stays exposed there until checked
or invalidated, because W can only shrink. Thus there are no benefits
to paying for a lifetime before it is needed. The precise statement
below also handles payments made too early to respect the step budget.

## Lazy realization

A virtual schedule may delete any number of pending lifetimes at a
step so long as the remaining pending set fits every capacity.
Mark deleted lifetimes, clearing their marks on invalidation. Maintain
the real pending set as a superset of the virtual one. On every
violating prefix some exposed real bit has already been marked, since
the virtual set fits. Check such a bit at the first violating prefix,
repeating as needed. It reduces every positive debt by one, so this
takes exactly the current minimum, at most two after an edit. Each
check uses a distinct marked lifetime. Consequently optimizing even
with arbitrary virtual payments gives the same optimum. This also
works online and does not require inspecting expired marked bits.

## One rank

Only one capacity remains. Exposed lifetimes occupy slots until reset
or inspection. Never pay before exposure. At each overflow inspect
the bits with farthest next invalidation first, using infinity for
no further invalidation. This is optimal. Regard each exposed lifetime
as an interval. Whenever too many retained intervals overlap, any
feasible selection agreeing with earlier rejections must reject at
least one of them. Exchange its rejection for the currently longest
remaining interval. Before now even the full set still under
consideration respects past capacities. From now on the replacement
ends no later, so the exchange preserves feasibility. Induct through
all rejections. The remaining intervals fit and require no payments.
This uses the familiar farthest-future principle with bypass and
time-varying capacity, charging evictions and no terminal flush.

With ranks 0,0,1,1,1 on tests 0 through 4, pairs 02 and 04,
singletons 0,1,3, failures 0,3 and unresolved 1,2, announce 0 then 1.
Farthest next at the first violation chooses 2 at setup, then must
inspect 0 and 1, then 1 again. Instead check 1, then 0, then 1.
At least one is required each time. The strict future ordering fails
because test 1 becomes urgent as the earlier failure disappears.

## A sharp online guarantee even with ranks

Use virtual deletion. At any overflowing prefix of capacity c mark
a group of c+1 unmarked exposed lifetimes, repeating until feasible.
Every feasible offline schedule must pay for at least one of these
lifetimes by that step, and groups never reuse a lifetime. Hence
the number of groups lower bounds the optimum, and lazy realization
costs at most (C+1) times optimum, where C is the largest initial
capacity among prefixes without permanent failures, or zero if none.
The largest group actually marked gives a trace-dependent factor.
Independent Sol paging provided the group charging argument and
adversarial family. Lazy realization is essential to the step budget.

For tightness keep C singleton failures untouched, alongside C+1
initially passing pages, also singletons, all one rank. Always reset
a page outside the deterministic inspector's pending set. Each reset
adds one pending bit. After T steps at most C can remain, so at least
T−C probes are necessary. Offline always probes a least frequently
requested page on its resets and never probes the other C. This
costs at most T/(C+1), ruling out a better universal deterministic
factor even with a fixed additive term.

Compare [Paging with Request Sets](https://www.uni-siegen.de/fb6/aan/optimierung/publikationen/download/pagesets-j.pdf)
on bypassing and [Non-Linear Paging](https://arxiv.org/abs/2404.13334)
on general feasibility rules. The factor for ordinary bypass is
classical. Here the reduction from inspection, changing exposed sets
and realization under a hard two-query budget connect these techniques
to verification. Replay and farthest are reference simulators that
scan the constraints each step, with no claim of logarithmic time.

## Evidence

Sat Dec 19 16:59:08 UTC 2026 Slot 19 op 3277 85c4edb9ded8f8f0ed8ef0af35a41564daf22240bf71764b2d6eb96837722ee6 parent dd75586ebb86dab0ef9605cdac6387554efa3940d68b2e28917e493f5c4dd699. Synced 236 retained and three new paths. Scoped vepo check fmt only with lock advisory, 222 direct tests passed. Usage at 53 guarded edits, one earlier missing read and no bypasses. Run python3.13 -B -P on oracle.py adversary.py panel.py and shrink.py from Slot with research/delta-algebra then 87 providers on PYTHONPATH. The first three saved replays matched byte for byte. shrink.txt predates adding the strict example in shrink2.txt.

Exhaustive traces of length two on all nonempty edge families including singletons through three tests, tied and distinct ranks, all statuses, plus 8,000 seeded traces of length six. 44,726 cases, 233,419 DP states, 195,362 optimal probes using 99 for feasibility. Every online group certificate and plan checked. Farthest used 195,364 and missed twice, both ranked. First shrink depended on tie breaking. The five-test strict example removes this ambiguity. Online used 198,445 probes with 190,353 lower bound groups. On 450 adversarial edits for each C=0..8 the last case cost online 442 and offline 50.

Git 96 layouts d6036f206787580a4b0f6d8548b43e1579589ecf (1,591 reads, 48,886,358 bytes). Start with all tests known and count only updates. Per variant 71 files and 21,148 point edits per replay, comparing forward and reverse position orders. All reported answers with actual values corrected matched scans. Split spent 20,224 inspections by every method. Reversed inputs at one rank spent 26,468 eager, 22,112 forward or 24,047 backward via 103 on passing replies, 20,765 or 21,029 online and 20,661 or 20,296 optimal. Ranked inputs cost 22,364 or 24,119 via 103, 21,036 or 21,142 online and 20,807 or 20,432 by farthest (heuristic only). This is fixed-trace worst-case scheduling, without actual-value adaptation, and not evidence of runtime improvement. Next 107 seeks the exact ranked lifetime optimizer and its hardness.

Evidence manifest SHA-256 9b45843ee6b2cf8cc0a7d56e933d8cce421aaab09c55446b3fd04ff392bbbb34.
