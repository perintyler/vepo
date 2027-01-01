# One extra label attains the shortest raw query

Use N visible ports in Space, B≤T and one fixed question. Let C=min(h,T−N). Set K=C for the bounded parent DAG family, or K=C+1 for the [larger family allowing returns](FORKRETURN.md). Write m for the number of ports after i.

| Distinct input budget d | Minimum raw length |
|---|---|
| d < 2N | impossible |
| d = 2N | 2N for K≤N, otherwise N(K−N+1)+m |
| d ≥ 2N+1 | N+max(N,K−1) if m=0, otherwise N+max(N,K) |

`dagPrice` and `cyclicPrice` give both directions for deciding the class and for separating the model from all negatives. The thresholds can coincide. They count query labels and occurrences, excluding the cost of the extension and its unqueried vertices.

## Why the last row works

Use the [ladder](FORKLADDER.md) with M upper row indices, where M is the stated raw length minus N. Ask once at every middle tip and every upper tip omitting a port. Fill the remaining M−N positions with the **same** upper tip reaching all ports in one step. Each copy saves each visible rival a step compared with i. Reduction keeps just the first copy. Removing the repetitions before scoring the raw input can hide a crossing.

`law` gives bounded pure agreement through M+1. For a crossing of length exactly M+1, an endpoint before i wins on a tie and one after i loses. The family guarantee uses a crossing of length at most K whenever the direct-parent conditions hold and any crossing exists.

## Three outcomes

```lean
import ParetoRun
open Envelope
#eval ForkPareto.run [2,4,6] 9 3 6 6 9 [(2,3),(4,3),(6,3)]
#eval ForkPareto.run [2,4,6] 9 3 6 7 9 [(2,3),(4,3),(6,3)]
#eval ForkPareto.run [2,4,6] 9 3 6 7 9 [(2,3),(4,3),(6,3),(2,0),(0,1),(1,5),(5,7),(7,8),(8,6)]
```

Expect none, some true and some false. The arguments after the port list are T, i, K, distinct budget and length budget. With six distinct labels this order needs 14 positions. Seven labels allow nine. Use `offer` for a packet or `run` for a decision. The helper `plan` alone ignores feasibility. `supplied` proves both counts fit whenever a packet is offered, assuming distinct ports below T. `spec` assumes Domain at K, B≤T, bounded exposure and the crossing guarantee. It checks the numeric budget only. Global impossibility requires the stronger price hypotheses.

```sh
python3.13 -B research/lean/library.py check Envelope.ForkPareto.spec
python3.13 -B research/lean/forkpareto_controls.py
```

The fixture acquires old parent edges and rank order. Fresh packets and return paths remain modeled.
