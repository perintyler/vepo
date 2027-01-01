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
