# One call with both Round 2 winner fields

The Round 2 history observer returns the ordered maximal list and two comparison IDs, one on the raw word and one after maximal reduction. For the common-parent class, **accept if the target wins both comparisons**. This one call works even in the regime where [one scored word is insufficient](FORKPOOL.md). The difference is the second word supplied by the observer.

## Assumptions

Use N ≥ 2 distinct visible ranks and an invisible target i below the common rank bound B. Unit directed parent edges and zero self distance apply. Smaller IDs win equal totals. The original graph is compared with the history linking each port directly to i. Membership means the two histories can be substituted under every legal continuation of the visible interface.

Reserve T above all visible ports, visible walk destinations and i. The abstract comparison uses B ≤ T. The printed graph also requires every old edge source below T. Use `KeepTrial.startAt es B` if the old graph is available. The caller supplies and verifies these conditions.

* For a DAG, k = h+1 where h ≥ 1 covers hidden edge destinations including i.
* Allowing cycles, k = h+2 where h ≥ 1 covers hidden edge destinations. In this case i need not consume a slot if it never occurs as a destination.

## Construction

Set L = max(N,k). Every port x has a fresh middle vertex linked directly to x and through a private intermediate to the fresh root T. Each of N upper vertices links to all middle vertices except one, omitting a different port each time. L−N additional upper vertices link to all middle vertices. The root has no parents. Fresh rows have distinct, incomparable parents, though their number of parents can exceed two.

Use all N middle vertices followed by all L upper vertices. Maximal reduction removes exactly the middle vertices. The root is the only fresh common candidate. It costs 2N+3L on the raw word and 3L after reduction. A raw win forces all direct links to i. The reduced comparison exposes smaller shared hidden parents and visible crossings, by the same argument as the [pooled test](FORKPOOL.md).

The graph prints 1+2N+L rows and 3N+N(L−1) edges. The raw word has N+L occurrences. These counts describe this construction. Rank labels may have gaps.

## Run

```lean
import DualNoise
open Envelope Envelope.ForkDual
#eval ForkDual.report [(2,1),(3,1),(4,1)] (ForkDual.packet [2,3,4] 5 1 3)
#eval ForkDual.report [(3,1),(4,1)] (ForkDual.packet [2,3,4] 5 1 3)
#eval ForkDual.report [(2,1),(3,1),(4,1),(3,0),(4,0)] (ForkDual.packet [2,3,4] 5 1 3)
```

The two winner IDs are (1,1), (5,1) and (1,0). The printed diagnostic also includes totals. `accept` only tests the IDs. The maximal list is [14,17,20] in all three cases.

`twoFields` characterizes agreement through the upper word length. `dagCall` and `cycleCall` use the released observation contract. `outputs`, `check` and `checkCycles` connect concrete edge lists to the report. `gap` separates this call from any single scored-word question under the three-port, earlier-hidden-rival assumptions. `noise` gives the exact fixed and adaptive budget 2f+e+1 if the whole call supplies a single Boolean verdict with up to f silent bit flips and e marked erasures globally. It assumes repeatable questions against one history. Corruption of individual fields and live resubmission are outside that theorem.

```sh
python3.13 -B research/lean/library.py check Envelope.ForkDual.noise
python3.13 -B research/lean/forkdual_controls.py
```

The controls check both winners and first-occurrence reduction using independent shortest paths. The Vepo fixture provides original edges and ID order. Fresh extensions and observations are modeled. This result does not certify native creation of chosen ranks or a Rust observer.
