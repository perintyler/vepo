# Fork membership with unreliable replies

Use the [one-or-two rule](FORKONE.md) to obtain the number p of required questions. Suppose at most f delivered bits are silently wrong and up to e other attempts are marked erased. Both allowances are global across the entire decision. Count an attempted question even if its answer is lost. A fresh attempt can be made for the same question.

| Base questions | Adaptive worst case | Fixed attempts |
|---|---:|---:|
| One | 2f+e+1 | 2f+e+1 |
| Two | 3f+e+2 | 4f+2e+2 |

These are exact deterministic prices in the Boolean question model. Each attempt asks one legal extension question against the same history and returns a bit respecting its scored response, or incurs a fault. A fixed strategy uses the same ordered questions on every branch. Adaptive strategies can use all three replies, including the erasure marker.

## How to decide

* With feedback, repeat the current question until it has f+1 positive replies. Skip erasures. Count negative replies across all questions. Reject immediately on negative reply f+1. Accept once every question has enough positive replies.
* With a fixed list, send each question 2f+e+1 times. Require at least f+1 positive replies per block. Count every position, including those after a decisive failure.

A matching graph can give at most f negative replies. A wrong graph has a question where every positive reply costs an error. Thus f+1 positives there are impossible. In the two-rival case every allowed question agrees with the reference on at least one of two wrong graphs. The fixed list must separate each rival in at least 2f+e+1 positions. An adaptive adversary can follow the reference until only one rival remains possible, then use the reference's remaining error allowance. The proofs also work when questions inspect an arbitrary Boolean property of the scored winner.

## Run the model

```lean
import ReplyAttempts
open Envelope Envelope.ReplyCost
#eval log [true,true] 1 1 false [.erase,.flip]
#eval log [true,true] 1 1 true [.erase,.flip]
#eval run [2,3,4] [(2,1),(3,1),(4,1),(2,0),(3,0)] 5 1 2 false false 1 1 [.erase,.flip]
```

The first two examples accept in six and eight attempts. The third rejects a shared smaller parent. Logs contain a zero-based question index and a delivered bit or `none`. A finite event list defaults to truthful replies after it runs out. Excess events can remain unused. The proof counts flips and erasures on the whole supplied event list.

`both` proves both minimum budgets under the DAG and cyclic domains of FORKONE.md. `verified` proves the graph decision and log length bound with the corresponding source isolation and placement assumptions. `attempts` guarantees valid indices and exact length in fixed mode. The executable `run` computes the cumulative noiseless packet trace once and replays noisy observations of those bits. This models repeated observations of an unchanged result. It establishes no network, retransmission, timing or Rust API guarantee.

```sh
python3.13 -B research/lean/library.py check Envelope.ReplyCost.attempts
python3.13 -B research/lean/forknoise_controls.py
```

The five controls include bounded transcript enumeration, an independent decision-tree adversary and a disposable Vepo graph. Only the original parent data and ranks are acquired from Vepo.
