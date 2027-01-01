# Optimize with grounded Rust names

Use the revision pair and prerequisites in [caller retention](CALLER_RETENTION.md).
This additional screen also requires Cargo and the three cached archives
listed in `rust_observations.py`. It builds a separate offline Syn reader in
a temporary directory with private build intermediates. The donor and
selected source files are inert input. Run from the repository root.

    python3.13 -B research/possibility/grounded_callers.py --verify-formatter
    python3.13 -B research/possibility/grounded_callers.py --per-byte 1 --omit 1601
    python3.13 -B research/possibility/grounded_callers.py --reward 199=2500 --reward 1286=-15/2

The objective, original voting population, 617 caller indices and argument
conventions are the same as [mixed caller rewards](MIXED_CALLERS.md).
An optimal response includes one witness ordinal, exact objective,
retained labels, discovery work and full-file audit. Infeasible applies
to the strengthened constraints. A work limit yields unknown. A failed
parser or witness check raises an error. The selected composition has no
guarantee of compiling or preserving behavior.

## Grounding

The original clauses remain in force. The second reader adds direct
function calls including generic paths and named-field constructors.
A functional update needs a subset of the declared fields. Ordinary
initializers need the same field set. A second pass traces imports,
including aliases, relative child paths, re-exports and globs. For each
file, local spelling and signature, maintain minimal sets of chunks
that suffice to connect that name to a declaration. An import extends
a set by its own chunk. Smaller sets safely replace supersets because
all further extensions are by union. A cycle alone cannot generate
a proof. Distinguishing arity and field sets before absorption matters.

Each request needs a possible proof in every donor containing it.
Unsupported requests are skipped. Disjoin the proof conjunctions,
guard with the caller, and distribute to clauses. Proof families and
this distribution can both be exponential. The program verifies the
selected files by translating all recorded occurrence positions, checking
multiplicities, and independently traversing the reparsed file graph
back to matching declarations.

The graph uses file scope and existential paths. It does not model
visibility, unique Rust binding, lexical shadowing, conditional
compilation, inline module scopes, arbitrary prefix aliases, macros
or type checking. These restrictions permit false acceptances and
false rejections. The two formatter checks are optional.

## Exact optimization

A conjunction of two indicators equals their sum minus one when at
least one is provably true. Expand the weighted objective into linear
and quadratic terms. A literal whose worst possible gain is nonnegative
can be set true if no hard clause resists. If only one binary clause
resists, set the literal equal to the other literal in that clause.
The clause forces it off when the other literal is false. Otherwise
turning it on cannot hurt. Simultaneous choices share no term or
clause. Unwind substitutions in reverse to recover one optimum.
Other optima may be lost. Recompute reductions for every reward query.

Eliminate early variables with additive diagrams, retaining a Boolean
rule for each maximizing decision. Leave the final min-fill width plus
25 variables, up to the whole graph. Group residual factors greedily
at support limit 14. Larger indivisible factors stay intact. At each
search state propagate the signs common to every feasible path in
each factor until stable. Any joint solution respects them. Summing
conditional maxima bounds the best attainable score, with equality
at a terminal. Search by this bound and retain the best prefix for
each identical multiset of suffix nodes. Intern blocks of eight while
preserving node multiplicity. The first completed state removed from
the queue attains the optimum. Recover the physical model and check
the original clauses and signed value exactly.

For repeated optimization within the lifetime of a reader, use
`Grounded(Problem(), binary)` as the inventory and pass
`optimizer=reduced_maximum` to `mixed_callers.choose`. The
`grounded_callers` command additionally validates the selected files.
