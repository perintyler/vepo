# Exact portfolios of contributions

Run from this directory with Python 3.13 and the standard library. Use trusted, valid inputs. A bit can represent a pinned Delta, a repair or a proposed test suite. Assign each distinct benefit or cost a scope of contributors. Selecting any of them activates the row once. For example, two tests catch the same defect, require the same setup, and have different individual costs.

    from planner import plan
    from explain import explain

    signals = [((0,), 3, 0), ((1,), 2, 0), ((0, 1), 5, 1)]
    assert plan(2, signals, [], 8) == ((0, 0, 0), (7, 1, 2))
    assert explain(2, signals, [], 3) == ('P', 10, 1, (('P', 3, 0), ('P', 2, 0)))

Each signal is (scope, nonnegative integer cost, signed integer value). Empty signals never activate. Duplicate rows count separately. Use one unit of cost consistently. A rule is (scope, table) with one P, U or F for each local assignment, indexed with the first listed member as the low bit. For instance ((0, 1), 'PFPP') requires bit 1 whenever bit 0 is selected. Each scope is a tuple of distinct indices in range(n). An empty rule has a one-character table. Failure outranks unknown, which outranks pass. Only unanimous passes qualify.

plan(n, signals, rules, budget, permutation=None) returns all nondominated (cost, value, mask) points within a nonnegative integer budget, ordered by increasing cost. Ties choose the smallest original mask. The last point maximizes value and then minimizes cost. An empty result means no eligible choice. explain returns the verdict, total cost, total value and one entry per bit. Each selected entry gives the new verdict, cost saved and value lost after removal. An unselected entry is None. Zero loss can mean redundant coverage.

## How the graph stays small

The compiler retains exactly the assigned bits still needed by a rule and a single triggered flag per open signal. Equal states admit identical future increments for every suffix. Thus a dominated passing prefix can never improve a frontier. Equal points retain the smallest original mask because any common suffix sets the same disjoint bits. Restoring the mask only after pruning can discard the correct winner.

The planner sums equal signal scopes and visits connected components consecutively. Within small components it tries a greedy order and uses it only if the peak count of live bits plus flags drops. Supply a tuple of all indices to override the layout. A cut with w live bits and flags has at most 2**w states. Both state counts and the number of nondominated points can be exponential. Large rule tables are explicit. Use bounded inputs. This is an offline analysis tool with no resource enforcement.

Rules and coverage are declarations. Missing interactions, stale evidence and inaccurate forecasts can invalidate a recommendation. Bind inputs to the revisions and environment observed, encode uncertainty explicitly and independently verify the selected composition before adoption.

Run python3.13 -B -m unittest discover here.
