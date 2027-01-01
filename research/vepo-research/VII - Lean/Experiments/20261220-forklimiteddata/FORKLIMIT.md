# Minimize a fixed panel under a hidden-ID budget

Use this case when the graph is a DAG and the number of hidden IDs is bounded independently of the test length. Compare a candidate graph with the common-parent model of [FORKCLASS.md](FORKCLASS.md). The model has a direct edge from every visible ID to a single hidden terminal i.

## Interface

Pass `schedule ids i h k` a list of N distinct visible IDs, the model parent i, the hidden budget h ≥ 1 including i, and the maximum query length k ≥ 2. The list must have at least two entries and exclude i. All visible IDs and i lie below a common cutoff B. Higher candidate IDs are allowed. The helper assumes these preconditions.

For each word in the list compare the least total unit distance to a common destination, then the least ID among minimizers. Preserve multiplicities and count self at cost zero. Use `ForkClass.outcome`, whose successful output is (ID, cost). Every scheduled word should yield i and its own length. Failure identifies a distinguishing visible word.

```lean
import LimitedSupport
open Envelope.ForkLimited
#eval schedule [0,1,3] 2 2 4
#eval predicted [0,1,3] 2 2 4
#eval prune [0,1,3] [(0,2),(1,2),(3,2),(10,3)]
```

The example needs five tests. The ports 0 and 1 share a two-letter test. Each pair involving 3 gets two tests, one in each orientation, with one copy of the first port and three copies of the second. The last call removes the row from 10, which is invisible and has no incoming edge.

## Exact count

Let b be the number of visible IDs below i. The minimum number of fixed tests needed to certify agreement through length k is

| Conditions | Number of tests |
|---|---:|
| k = 2 or h = 1 | N(N−1)/2 |
| k ≥ 3 and h = 2 | N(N−1) − b(b−1)/2 |
| k ≥ 3 and h ≥ 3 | N(N−1) |

A two-step path to a lower-ranked port can already win a two-letter tie. Thus two such ports can share one test when at most one hidden interior vertex besides i is available. For the lower bound, add a path from one port to the other of one, two or three edges. Only words on those two ports can expose it. The multiplicities needed in the two directions are incompatible except on pairs allowed to share a test.

## Proof map and scope

* `sufficient` and `optimal` prove the upper and lower bounds for a fixed list of visible words with lengths two through k. `bill`, `formula` and `priceLaw` give the count.
* `Fits` covers invisible edge destinations with i and at most h−1 further IDs. `Small` covers both endpoints. All vertices used in the lower-bound constructions respect the latter condition. Isolated unused labels have no role.
* `preserved` proves that pruning hidden sources that never occur as destinations retains every walk from a visible ID. `interchangeable` and `strictPrice` transfer the optimum to both-endpoint accounting.
* The length test and the hidden count have different roles. See [FORKCAP.md](FORKCAP.md) for a sufficient length to conclude full agreement. Testing against the empty model, changing the model parent in response to answers, and implementation costs are outside this fixed-panel statement.

```sh
python3.13 -B research/lean/forklimited_controls.py
python3.13 -B research/lean/library.py check Envelope.ForkLimited.strictPrice
```

The first command audits the proof closure and runs the controls. The second independently checks the closure. The controls use a disposable Vepo history for graph acquisition. All changes to that graph are hypothetical.
