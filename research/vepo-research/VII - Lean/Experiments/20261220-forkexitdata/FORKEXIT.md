# How many input positions does a joint call need?

On the [common-parent class](FORKDUAL.md), a successful single call needs at least **2N distinct input IDs** in the regime below. Repetition, arbitrary extra fresh nodes, and even revealing exact scores cannot lower this bound. If the observer only gives the ordered maxima and the two winner IDs or absences, the printed construction attains 2N positions when h+1 ≤ N.

## Scope

Use N ≥ 3 distinct visible ranks, an invisible target i, and room for an invisible j < i. All are below B ≤ T. The question uses a legal extension with fresh ranks at least T and a raw list of at least two visible or fresh IDs. It must decide membership for every admissible old DAG using that one fixed extension and list. The admissible graphs have at most h ≥ 2 hidden ranks covering all hidden edge endpoints, reserving one for i. Every visible walk ends below T. Smaller ranks win ties, and paths include zero self distance.

## Why the two sets of IDs are necessary

Start with only the direct edges to i. For each input take the set of visible ports closest to it. Removing any one direct edge and adding a smaller shared parent on any pair leave the ordered maximal list unchanged. Only the two comparisons could distinguish these changes.

1. Each port must be the unique closest port for some input. Otherwise deleting its edge to i changes no relevant shortest cost.
2. Adding the shared parent on a pair can change a comparison only if every input in that comparison has a closest port in the pair. The shared parent cannot have a lower total than i. A unique closest port outside the pair rules out a raw change. Thus every pair must be detected on the maximal list, and each surviving input omits at most one port from its closest set.
3. Every port must be omitted somewhere on the maximal list. Otherwise it would beat i by one edge per surviving input, so the shared parent could never win. This argument uses minimum total alone and allows i to lose on a rank tie.

Hence at least N surviving IDs each omit a different port, and at least N other distinct IDs disappear in reduction.

## Replay

```lean
import ExitPrice
open Envelope
#check ForkExit.counts
#check ForkExit.price
#eval ForkDual.report [(2,1),(3,1),(4,1)] (ForkDual.packet [2,3,4] 5 1 3)
#eval ForkDual.report (ForkExit.both [2,3,4] 5 1 0 3 4) (ForkDual.packet [2,3,4] 5 1 3)
```

Both examples have six inputs, three survivors, and raw winner 1. The second maximal winner changes to 0. For this extension every shorter multiset of size at least two fails to distinguish some deletion or pair insertion.

```sh
python3.13 -B research/lean/library.py check Envelope.ForkExit.price
python3.13 -B research/lean/forkexit_controls.py
```

`counts` bounds the maximal length and distinct raw length separately. `positions` applies to separation of the baseline from every admissible nonmember even with scores. `tested` transfers it to faithful Boolean decisions. `price` proves exact thresholds in the matching regime for both interfaces. Outside that regime, `feasible` gives N+max(N,h+1) positions. This result leaves the exact longer-path price open.

The Vepo fixture supplies old parent edges and ID order. The added extension, modified rivals, and observations are simulated. This theorem concerns abstract calls. It does not certify rank selection or a native Rust API.
