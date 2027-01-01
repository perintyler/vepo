# Exact fresh budget for a pair

```lean
import PairProbeSolve
open Envelope Envelope.HistoryPairProbe
#check law
#check full
#check decision
#eval minimum 3 2 2 2
```

Both policies consist only of [0,1]. Each test uses two distinct named inputs on a legal common extension. C bounds shortest distances in the old unit rows, k caps the number of exposed sites, m caps source parents and n caps target parents. Only source probes have a fresh-site budget. The target observes the ordered survivors and both winner IDs including absence. Smaller IDs win ties.

| Condition, in order | Minimum source budget |
| --- | --- |
| Any of k, n or C below two | 0 |
| m below two | No finite budget |
| Otherwise | 2C + 1 |

Use `minimum C k m n`. For example, at C = 3 with two exposed slots and two parents on each side, seven fresh sites are necessary and sufficient. This counts vertices across the entire extension. It does not count how many probes are needed.

## One chain exposes the price

For a winning old ID c at score s on x and y, choose x different from c, swapping inputs when needed. Use x and a fresh tip. The tip has an edge to y and a chain of L edges to x. Old candidates reached through y pay one extra step. The chain offers x at price L. The old winner remains exactly when (s + 1, c) precedes or equals (L, x) in lexical order.

For two possible prices s < t, choose L = s + 1 if c < x and L = s + 2 otherwise. This stays within 2C + 1 sites. At the highest possible price 2C with c > x the old winner may never appear within budget. That outcome identifies the maximum. Equal old inputs have known price zero. See HISTORYPAIRCOST.md for the necessary bound and the importance of input length.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryPairProbe.decision
python3.13 -B research/lean/historypairexact_controls.py
```

The joint replay includes lower-bound controls, a sweep over all directed graphs on three named sites without loops, and ranked examples. The graph and history experiments are separate from a proof about any Rust implementation.
