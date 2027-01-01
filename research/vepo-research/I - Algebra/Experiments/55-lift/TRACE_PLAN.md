# Factoring common subsequence guarantees

Each trace is a finite sequence of immutable hashable event tokens. A requirement
holds if it is a subsequence of every trace. The empty requirement always holds.
Extra occurrences and intervening events are allowed. Alternatives at different
stages are chosen independently.

    from trace_plan import compile_traces

    plan = compile_traces(['abbc', 'abbac', 'bacb'])
    assert plan.avoids('ac') is None
    assert plan.avoids('ca') is not None

A returned counterexample belongs to the compiled plan. The plan can synthesize
new traces and forget old traces. To obtain original provenance, recheck the
failing requirement on original traces. This model is unsuited to exact files,
adjacency, failure order, probabilities, availability, or shared choices across
stages. It makes no authorization or runtime execution decision.

## Why stages work

For a demand, consume as long a prefix as possible on each first-stage option.
The least progress controls the rest because the next choice is independent.
Thus the language of guaranteed subsequences of a product is the product of
the guarantee languages. These languages are closed under taking subsequences.
Every nonempty finite one is identified by its maximal words. Finite nonempty
antichains under concatenation form a [free monoid](https://arxiv.org/abs/1705.09750).

Build reachable greedy cursors on all traces and merge states with identical
continuation languages. The height of a state is the longest remaining demand.
For a proposed suffix of height r, all prefixes reaching states of height at
least r must be in the first factor. Choose a longest demand as a reference
path. Its state at height r must recognize the suffix factor. Every transition
from height at least r to below r must agree with the reference state on that
symbol, including missing transitions. Conversely this suffices by splitting
at the first such transition. If a suffix demand stays in high states for
several symbols, the remaining part is still in the suffix language by closure.

On the reference path, residuals are nested. For each symbol each target
appears on an interval of heights. Each explicit edge can therefore exclude
at most two intervals. For all missing edges at a state it suffices to find
the first missing symbol in order of appearance from height zero upward.
All valid cuts take expected linear work in states plus edges once the
minimal partial automaton is available.

At each cut take the maximum reached cursor per trace among the high states.
The maximum is attained for a prefix demand. Every continuation in the next
factor must then fit before that next cut. All pieces contain their required
subsequences. Any extra guaranteed subsequence could be extended on both
sides by longest demands from the other factors, contradicting the original
guarantee. Pruning supersequences within a stage preserves its guarantees.

For many traces the cursor product can be exponential. State and edge limits
are per compilation. They do not cap input storage or alphabet scans. Pass a
collections.Counter as work to measure raw and minimized graph counts.
Run python3.13 -B -m unittest -v test_trace_plan with this directory on PYTHONPATH.
