# Generate a smallest exposed interface counterexample

```lean
import ArtifactLaw
open Envelope Envelope.HistoryArtifact
#eval run 1 2 [[0,1]] [[0,1]]
#eval run 0 0 [[0,0,1]] [[0,1]]
#eval atCap 1 0 0 [[0,0,1]] [[0,1]]
#eval run 1 1 [[0,0,1]] [[0,1]]
#check absent
#check minimum
#check empty
#check found
```

Give `run` a source parent allowance, target parent allowance, source list and target list, in that order. For `atCap` supply the cap on exposed old IDs first. Each allowance applies per fresh vertex.

* `none` from `run` means universal transfer at every finite cap. From `atCap` it means transfer at that cap.
* `some p` gives two finite DAGs. Use `p.ids` for the exposed vertices. Interpret `p.high` and `p.low` by membership in the lists of directed edges. The latter omits exactly the hidden edge from `p.source` to `p.dest`. Every graph endpoint and exposed vertex is strictly below `p.bound`.
* For this pair the source policy agrees in all allowed continuations and the target fails in at least one. The duplicate-free interface has the minimum possible size among failures. Its length is the first failing cap. Graph vertex and edge counts, the numeric bound and the choice among ties are separate matters.

The first example emits the detour pair. The second emits a graph with one comparable exposed pair. Both have two exposed IDs. The third has a cap of one and returns none. The fourth allows unary source and target continuations and returns none globally.

## How to replay

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryArtifact.minimum
python3.13 -B research/lean/historyartifact_controls.py
```

See [single deletions](HISTORYCUT.md) and the [threshold procedure](HISTORYBUDGET.md). The proof of `correct` checks graph validity and equality with the old threshold. The packet contains graph data. The proof stays in Lean. There is no general printed separating continuation or standalone verifier here. Enumeration can be expensive. Disposable ranks in the controls label synthetic graphs, with no claim about producing chosen IDs or editing a repository.
