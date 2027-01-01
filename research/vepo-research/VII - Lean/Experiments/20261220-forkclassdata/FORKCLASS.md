# Recognize a fork history and get a shortest counterexample

Use this specialization of the [general history comparison](WALK_LAYERS.md) when one side is a [ranked fork model](RANKED.md). Supply the visible IDs, the actual child-to-parent edges, the old model cutoff B, and either one model label or a candidate list. IDs are natural numbers in one common tie order.

```lean
import ForkShortest
open Envelope.ForkClass
#eval classify [1,3] [(1,2),(3,2),(2,2)] 4 [0,2,4]
#eval first [1,3] [(1,2),(3,2),(2,3)] 4 2
#eval distinguish [1,3] [(1,2),(3,2),(2,3)] 4 2
#eval distinguish [1,3] [(1,0),(3,2),(2,0)] 4 0
```

The loop in the first graph preserves class 2. In the next graph, the word [1,3] gives 2 at total cost two, tied with 3 and ahead by ID. But [1,3,3] gives 3 at cost two, beating the model cost of three. The final graph agrees on the winning ID 0 and differs on cost for [1,3].

## Preconditions and outputs

* Use at least two distinct visible IDs, all below B. Each candidate is at most B and outside the visible IDs. A candidate i below B denotes direct edges from each visible ID to terminal i. B denotes the empty graph.
* `classify` checks the whole domain including a nonempty list of distinct candidates. It returns [] on invalid input or no match. Use `Envelope.ForkPlan.ready` to distinguish these cases. On valid input at most one class matches.
* `recognize`, `first`, and `distinguish` assume the single-label preconditions. They return membership, the minimum distinguishing length, and one shortest word, respectively. A word distinguishes on winner ID, total, or absence. Both optional answers are empty exactly on class membership.
* The actual graph may contain loops, duplicates, and vertices above the cutoff. Each arc costs one. Paths of length zero are allowed. Reachability includes self.

## Why the test works

For label B the reachable sets of the visible sources must be pairwise disjoint. For i below B three conditions are jointly necessary and sufficient.

1. Every visible source has a direct edge to i.
2. No invisible ID smaller than i has incoming edges from two distinct visible sources.
3. No visible source can reach any other visible ID.

Constant words always select their repeated ID at cost zero. On a mixed word a hidden competitor pays at least one per letter. Equality requires a direct edge from each source, so the second condition eliminates any winning tie. A visible competitor y can instead benefit from repeats of y.

For exact agreement through length k ≥ 2, replace the third condition by a distance check. Each distinct visible x and y must have distance from x to y at least k if i < y, strictly greater than k if y < i. An unreachable destination passes. Equivalently, test only x followed by k−1 copies of y for every ordered pair. The test on words of length two alone can miss a longer disagreement.

If a direct-edge condition fails, two letters suffice. Otherwise each finite distance d between distinct visible IDs contributes a candidate failure length of max(2, d + 1) for i < y and max(2, d) for y < i. Take the minimum and check just the ordered probes of that length. The implementation uses verified shortest-path tables. It does not enumerate all words.

## Proof map

| Declaration | Scope |
|---|---|
| criterion, sparse | Bounded agreement on arbitrary length relations satisfying UnitRows for the common-parent model. |
| common, independent | Structural characterizations for unrestricted visible words in both models. |
| agreement, classLaw | Executable finite graph tests and their link to substitution under legal extensions. |
| boundary, agreementBelow, noDifference | Exact length threshold, including the no-witness case. |
| allProbes, found, shortest, complete | Search succeeds at the first failing length. No shorter visible input distinguishes. |

The result concerns a visible word with repetitions and its winner and score. It does not minimize the packet size needed to turn a score difference into a binary observation. All modified fixture edges are simulated. No claim of native query support or timing follows.

```sh
python3.13 -B research/lean/forkclass_controls.py
python3.13 -B research/lean/library.py check Envelope.ForkClass.complete
```

The first command audits the closure and runs all controls. The second independently checks the proof closure.
