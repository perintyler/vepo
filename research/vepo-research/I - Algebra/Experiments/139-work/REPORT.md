# When one optimization proof prices the whole index

Consider successful execution of compiled phases on git_replay.Index.
Each path has a consistent chain of exact transitions, including typed
values, mode and absence. A job can touch a path once. The distinct
paths are globally prefix-incomparable. Phases are ordered on each
chain. Within a phase use the original chronology. This preserves the
transaction's partial function on all prefix-free input trees because
disjoint incomparable path edits commute, including their guards.
Intermediate results, execution costs and failed validation order are
outside that observation.

## Vector law

On a path of depth d (component count), each maximal run of one phase
incurs one root. Its initial state selects either one typed read or d
shape checks for absence. A changed endpoint costs one write. Changed
presence costs d subtree count updates. There are no prepare_count
operations under these assumptions. This follows from the guarded
normal form in GUARDS.md and the exact loops in Index.execute.
An identity edit can still cost a guard.

These five totals are jointly affine in the strict splits of pairs
of touches. The base vector comes from the one-phase case. A new run
starts precisely on a strict split of consecutive touches, so charge
its guard and checks there. Charge write splits by CHAIN.md. For
presence increments a_i in {−1,0,1}, the number of count updates in
a run is d times the square of their sum. Expansion adds −2d a_i a_j
to each split coefficient relative to the one-phase base.
work.account builds this table and keeps order constraints even on
zero-cost pairs. It takes quadratic space in the worst case, with
pair generation limited to shared state columns and presence changes.
Use account(jobs).price(phases) with git_replay.changes triples.

## A common optimum for a cone of prices

On d6036f206787580a4b0f6d8548b43e1579589ecf from the empty tree, define
S as the 774 weighted guard splits from OPTIMA.md and let

    E = [x_50<x_74] + 6[x_55<x_74].

Here S denotes the sum of charges. Exact comparison of every coefficient
over 249 jobs gives the entire vector on every legal assignment

    roots, value, shape, write, count_update
    (432+S, S, 1612, 425+S+E, 1598+4E).

For nonnegative unit prices r,v,s,w,c add displacement D priced at
a = r+v+w. The total up to a constant is

    a(D+S) + (w+4c)E.

When a>0 exactly the same assignments minimize every such objective
at three phases, and likewise at four. Indeed D+S is certified by
OPTIMA.md, E is nonnegative and E vanishes on every old minimizer.
When a=0 all old winners still win but any legal E=0 assignment ties
and every assignment ties if c=0. The calibration of D matters.
This uses standard [linear scalarization, Boyd and Vandenberghe
§4.7.4](https://web.stanford.edu/~boyd/cvxbook/bv_cvxbook.pdf).
The specific result is the exact reduction to two schedule-dependent
quantities for this executor and history, allowing reuse of both
certificates without another solve. S and E are independent directions
modulo constants for h≥3. For i<j the split indicator is a sum over levels t
of (1−[x_i≥t])[x_j=t]. In particular its coefficient on the basis
product [x_i≥1][x_j≥2] is one. No other pair contributes there.
The unique threshold expansion in CHAIN.md recovers these weights. E has two
nonzero entries and S has 774.

An independent challenge shows why the reduction needs proof. Even
without recreation, take absence → A → B → A, with A and B differing
only by mode, and preferred labels 012. Both 002 and 011 minimize
absolute displacement plus guards at three. Only 011 cancels the two
mode edits inside one phase. Its write count is one against two at
002. No common displacement multiplier can keep both tied with a
positive write price and otherwise equal costs.

## Checks

Across 702 short chains including identity puts, deletions and
recreations, all 12,624 ordered three-label assignments agreed with
actual index counters. On Git the 15 controls and all 224 optima
matched every counter, final typed snapshot and composed transaction.
There were eight winners at three phases with D from zero to six
(excluding three), and 216 at four with D from 115 to 120. The
chronological four-phase reference uses 631 guards, 199 reads, 1612
shape checks, 631 writes and 1626 count updates. Each winner at D=120
uses 487, 55, 1612, 480 and 1598 respectively. There are 24 such
winners. These are logical operations. Compilation, cache effects and
verification of the optimization proofs cost additional work. A
validator sharing checks across paths requires a new analysis.

Run python3.13 -B -m unittest test_work from this directory.

Sat Dec 19 19:37:18 UTC 2026 parent 3bf24262eae1927bf23697ba5a362dc7d87c1bf18345f3c908c22c91d701298e new 08f62dce125847e728cc1972923200f017c21ae40352f4b05278e3c3875591ac op 3342 clean CLI MCP 2bb27f6 Slot19, retained 340 added 3 verified byte and mode. Vepo sync lifted zero. Scope three saved paths, vepo check fmt only passed with host Cargo.lock advisory. 356 Python tests passed. From Slot export PYTHONPATH="$PWD/research/delta-algebra" then python3.13 -B -P on oracle.py and panel.py here. Both saved replay outputs matched. Pilot printed all residual charges before extending same script. Independent Sol work_review supplied the adversarial mode case and interval proof. Inference costs unknown. Next optimize across paths where independent chain pricing no longer applies.

Evidence manifest SHA-256 f45c7521dbdafd2a6587fd719157599235685f4f3bfcf4a1d9e35db82d57c1eb.
