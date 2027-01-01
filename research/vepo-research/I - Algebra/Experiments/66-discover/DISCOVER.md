# Discover independent binary edit stages

    from discover import discover

    graph = [[('a', 1, 1), ('b', 1, 1)], [('x', 2, 1), ('y', 2, 1)], []]
    plan = discover(graph, {0: 1}, {2: 1})
    assert plan.storage() == 4
    assert len(plan.stages) == 2

Use the acyclic graph format from TRACE_VERIFY.md. Each edge emits one
hashable token. Every output word must have count one. Each recovered stage
is either a singleton word or two distinct alternatives. Before the last
binary choice, neither alternative at a binary stage may be a prefix of
the other. Choosing one word per stage independently and concatenating
must give exactly the original output counts.

Return None if there is no such program. An OverflowError is inconclusive.
The empty program produces exactly the empty word once. The cost minimized
is the sum of token counts over listed alternatives, with no fixed costs.
This does not identify historical choices, provenance, shared work, author
intent, or safe execution. A negative answer does not rule out products
without the prefix restriction.

## Why one path suffices

Inspect the implicit trie of supported output words. A branch is a choice
between different next symbols, including stopping. Record the initial
forced prefix. At each branch inspect the two continuations until their
next branch or end, then continue down just one of them.

In a valid product the two alternatives at a nonfinal branch diverge on
actual symbols. The two recorded strings include all forced text through
the common prefix of the next choice. Both subsequent branches therefore
have identical continuation languages. At the final branch stopping can
be one of the choices. This gives a necessary candidate. Verify it by
propagating pairs of paths on the input and candidate together and testing
the sum of squared differences of word counts. This catches discrepancies
on unexplored branches and all ambiguous outputs.

Each nonfinal pair can give up a common suffix to a singleton stage while
keeping both alternatives nonempty. Transfer the longest such suffix. At
the last pair the shorter alternative can disappear completely. Forced
prefixes are stored once. These choices remove every duplicated separator
allowed by the prefix condition and minimize stored tokens. Equal costs
can admit different boundaries.

A valid product has at most twice its longest output length in recorded
tokens. Bound the candidate by twice the state count. Each frontier scan
and the synchronized verification together take O(N²) arithmetic work
and space in graph size N, assuming constant-time token operations.
The integer bit costs depend on path counts. Limits apply to frontier
scans, reached state pairs and synchronized work. Pass a Counter as work
to inspect operation counts.

Run python3.13 -B -m unittest -v test_discover with this directory on PYTHONPATH.
