# Optimize retention rewards across all newer callers

Run from the repository root with Python 3.13 and the pinned inputs in
[ALL_CALLERS.md](ALL_CALLERS.md).

    python3.13 -B research/possibility/all_rewards.py --per-byte 1 --verify-formatter
    python3.13 -B research/possibility/all_rewards.py --keep 924 --per-byte 1/3 --reward 1605=5000

To reuse the index across queries, add `research/possibility` to the import
path and construct `engine = Optimizer(Selector(Retention(Problem())))` with
the names imported from `all_rewards`. Call
`engine.optimize({1605: 5000}, required=[924])`. It returns the exact
objective, raw loss numerator, canonical assignment and actual retained set.
Supply nonnegative integer or Fraction rewards in mean labelled bytes.
In the CLI, `--per-byte` multiplies each caller chunk's labelled length.
An override replaces that caller's entire reward. Unlisted rewards default
to zero. The optional formatter check applies only to the selected map.

The objective is mean labelled byte loss minus total reward for the actual
retained caller labels. These are syntactic labels, with the spelling and
arity restrictions of the underlying selector. No behavioral claim follows.

## Exactness

Let v(S) be the minimum raw loss for demanding S. Any program can demand
exactly the labels it actually retains. Conversely, a witness returned for
S may retain a superset. The extra rewards can only improve its objective.
Thus optimizing v(S) divided by the population minus reward(S) gives the
actual optimum. The returned program must match that optimum exactly.
A penalty for an always-present label would invalidate this argument.

The weighted sum of payment bits is compiled using
[edge-valued decision diagrams](https://mpedram.com/Papers/kluwer_evbdd_chap.pdf).

* Connect variables sharing a price predicate. Split on a vertex of
  maximum degree and recur on the components. Rebuild the Boolean roots
  in this order by Shannon expansion.
* A memo key tracks the current decision of each unresolved price term.
  On each branch pay every term reaching true and drop resolved terms.
  Separate labels preserve weights even when two terms reach the same
  underlying Boolean cofactor.
* Recursion returns a base value and a residual node for each child.
  Factor out the low base and store only the difference on the high
  edge. Equal children with zero difference can be skipped. Induction
  on remaining variables proves the exact cost at every assignment.
* Initially credit all rewards. Each low edge gives up the corresponding
  reward and is forbidden if mandatory. Keep skipped variables, including
  those absent from the graph. Minimize once in children-first order,
  then check the selected cost, requirements and actual rewards with the
  verified physical selector.

Building the graph may take exponential time and space. Queries make one
decision per node, plus input handling, mask arithmetic, exact integer
costs and physical verification. No call to a solver is needed per query.

## Pinned result

The 503 inputs produce 941 decisions after compiling 1,274 nonterminal
memo states. The reordering stage allocates 3,074 Boolean nodes. Upstream
selector work is separate. The first command retains 478 callers on 134
paths with mean loss 1,280,436.3445777008 before rewards. Both formatter
controls passed. Nonnegative reward optimization on the earlier restricted
domain remains available in [CALLER_REWARDS.md](CALLER_REWARDS.md).

Run the focused tests with

    python3.13 -B -m unittest discover -s research/possibility -p test_all_rewards.py
