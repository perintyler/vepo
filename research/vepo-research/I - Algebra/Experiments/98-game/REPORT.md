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

## Evidence

Guarded op 3260 from 92451f38cf0e27e1a63dbccf9d919da6c4827c7de25589ad0cf3f1c007c8c313 to 10e1528cedd1e7215204c26bbfcb2662c5e13f2eca05915cdb5329d40328ee83. Clean CLI MCP 2bb27f6. Explicit sync, byte and mode audit 212 retained plus three new files and digest verification. Scoped check formatting only with lockfile advisory. Direct 187 tests passed. From Slot 19 with research/delta-algebra and providers of 87 on PYTHONPATH run python3.13 -B -P on oracle.py and panel.py. Saved replays matched. Fresh Sol viability independently confirmed the exact safe set and whole-rank cuts. The current minimax cost argument above also determines when to stop early. Telemetry 338 MCP and 15,312 CLI, known absent read only.

* Exhaustively solve a greatest fixed point starting from current answer certainty. Compute repair depths by full binary decision-tree recursion, then remove states having an invalidation requiring more than b queries. Through five tests used all contiguous tie patterns, all 1≤d≤b≤n and all ternary knowledge vectors. Added n=6,7 with three tie patterns and four budgets. Every predicted safe state and every current worst-case repair cost matched. 375 configurations, 100,497 states, 40,698 safe, 1,304,769 invalidation transitions. All-pass achieved each predicted maximum.
* Same 71 Git cases of 96 at d6036f206787580a4b0f6d8548b43e1579589ecf, 1,591 provider reads of 48,886,358 bytes. On 21,148 point changes per variant, tested path-edge status invalidations at d=2 with b=2,3,8 using fine and grouped ranks. All answers matched direct comparison. Split cases all used 5,056 initial and 20,224 update probes. Reversed cases used 6,617 then 26,468, 4,512 then 17,882, and 1,727 then 6,734 respectively. No aggregate improvement from ties here. Budget 8 saved just four update and one initial probe against 97. Main gain is the exact adversarial rule for any d, with no evidence of better runtime.
* Next parameterize by the declared sets of tests a single change can invalidate. The adversary then has less freedom.

Evidence manifest SHA-256 5571586cb98fbd3fdb141a7a5a1e264b1f999b2ffc313b63dff4dffbeaf744ee.
