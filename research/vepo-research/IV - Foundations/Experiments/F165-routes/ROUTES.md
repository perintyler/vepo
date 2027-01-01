# Which file should the next worker inspect?

Use `routes.py` when the state supplied to a check selects its input. A stage may also supply state to several later checks. For example, a syntax fault can send a review down a diagnostic branch while a clean file sends it to the next candidate. A deadline limits the number of sequential batches. A budget limits the price of requests, including the alternatives checked speculatively.

Run this synthetic example with Python 3.13 in `research/foundations`.

```python
from reads import Source
from routes import Choice, Stage, inspect_tree

stages = (Stage(-1, 2), Stage(0, 2), Stage(1, 2), Stage(1, 2))
def check(name):
    return Choice(Source("a"*64, name + ".py"), clean=0, faulty=1)

menus = ((check("entry"),),
         (check("main"), check("fallback")),
         (check("client"), check("debug")),
         (check("test"), check("fixture")))

def sample(delta, names):
    return {name: name in {"main.py", "fixture.py"} for name in names}

result = inspect_tree(stages, menus, rounds=2, budget=5, inspect=sample)
assert result.schedule.maximum == 5
assert result.states == (0, 1, 0, 1)
assert result.batches == (((0, 0), (1, 0), (1, 1)), ((2, 1), (3, 1)))
```

For native use run from the Slot root with `PYTHONPATH="$PWD/research/foundations"`. Supply immutable full Delta IDs and literal relative paths to ordinary nonexecutable Python files. Omit `inspect` to use Vepo syntax. Each entry chooses the state for a clean or faulty observation. The adapter groups by revision in chunks of at most 64 targets and reads each distinct source at most once within a call. Missing files, incomplete responses or invalid observations stop execution. The menu is checked before the first request. A custom inspector must return a stable dictionary of named Booleans with True denoting a syntax fault.

## Interface and guarantees

* Provide a tuple of 1 to 64 stages in parent-first order, root at index zero with parent −1. Other parents are earlier indices. Each stage declares 2 to 256 possible outputs numbered from zero and an integer price from 1 through 10¹² per request. Its input alphabet is its parent's output alphabet. The root receives zero. Menus are tuples indexed by stage then input. Use 1 through the stage count for rounds.
* `plan(stages, rounds)` returns one-based batch labels and a maximum price. `run(stages, rounds, budget, ask)` handles general tables. The callback takes one tuple of (stage index, input) pairs per nonempty wave and must return a dictionary from exactly those pairs to their integer outputs for stable functions. A trace gives the planned schedule, batches, all realized outputs and actual logical cost. Both executors reject a budget below the maximum before issuing calls. Supply a nonnegative integer budget at most 64·256·10¹².
* Each stage runs once on all inputs possible given earlier answers. A pending parent can yield any state. An evaluated parent can propagate just the image of its current possible inputs. Recompute these sets in parent-first order for each wave. They can only shrink, so every later lookup is covered by the prior table. The actual output trace equals serial evaluation.
* The budget counts logical table entries even when the syntax adapter reuses a file. Batches in this harness execute synchronously. There is no wall-time guarantee. The maximum is sharp for arbitrary independent tables. Binary observations, repeated targets and known relations can reduce the work.

## Planning argument

For each candidate wave at a node, retain the maximum possible size of its input set. At the root every size is one. Choosing wave w makes the entire output alphabet available as a possibility to a child scheduled at or before w. Later child waves use the smaller of the corresponding incoming size and the output width. All these bounds are attained together by mapping x to min(x, output width − 1) at each stage. This follows because a pending stage admits any possible output over completions and each observed table maps initial segments to initial segments.

The tree planner minimizes the current charge plus optimal child costs under the updated vector. At equal width the earlier choice dominates. Memoization can still require many vectors. The planner refuses beyond 300000 transitions, counting each retained choice and each child edge under it. For a chain, a separate interval recurrence picks the first node of the highest permitted wave. Its cost uses the smallest input width back to the start of the interval. The left part loses one available wave, the right keeps all. Raising the first maximum to the permitted top wave preserves all costs. This takes O(rounds · stages³) numerical transitions.

The optimizer minimizes the worst price among fixed labels. On arbitrary maps this also attains the adaptive minimax price for chains and for trees with at most two rounds. With three rounds, guessing different values on sibling branches can already help. For a binary root followed by a node of price two and then two three-node paths with all other prices one, the best fixed cost is 13. Guess opposite inputs at the first nodes of the paths concurrently with the root. Follow both guesses one step concurrently with the price-two node. Finish the matching path with one query and the other with four, totaling 12. The fixed planner reports 13.
