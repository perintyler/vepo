# Decide full membership under marked losses

Use the visible-word observer with unit parent edges and zero self. The target graph has one edge from each visible ID to a common hidden terminal i. The input may be any finite DAG with at most h hidden IDs including i. This checker decides whether its visible history is substitutable for the target under every legal continuation.

## Exact attempt counts

Let N ≥ 2 be the number of distinct visible IDs. Let b count those below i in the common ID order. Use h ≥ 1. Define C by the following table.

| Hidden supply | C |
|---|---:|
| h = 1 | N(N−1)/2 |
| h = 2 | N(N−1) − b(b−1)/2 |
| h ≥ 3 | N(N−1) |

With up to e marked erasures across the entire run, the least worst-case adaptive count is **C + e**. The least number of fixed positions is **C(e+1)**. Each attempt counts once regardless of its word length or outcome. The lower bounds allow arbitrary visible word lengths. The upper bounds use at most h+1 letters per word. These are deterministic query counts for one specified model, excluding reading the graph, verifying resource bounds, and native execution.

## Calling the checker

Use the `ForkLoss` namespace. Pass distinct visible ranks and i below B with i outside the visible list. Ensure the DAG and hidden budget promises separately. Understating h can cause a false positive.

```lean
import LossCompare
open Envelope.ForkLoss
#eval size [1,2] 0 3
#eval queries [1,2] 0 3
#eval play (read [1,2] [(1,0),(2,0)]) (adaptive [1,2] 3 0 3 2) [true,true]
#eval do
  let ws := batch [1,2] 0 3 2
  let tape := send (read [1,2] [(1,0),(2,0),(1,2)]) ws [true,true]
  IO.println (ws.length,decode [1,2] 3 0 3 2 tape)
```

Here C is two. The adaptive run accepts after four attempts. The fixed list has six positions and rejects the added edge. A true mask entry marks an erasure. Unspecified later entries are false. The outer `none` is an erased attempt, `some none` is a delivered absence, and `some (some (id,cost))` is a delivered winner. Words shorter than two or containing an invisible ID always yield a delivered absence if the reply arrives. Arbitrary wrong answers and loss of more than e attempts are outside the guarantee.

## Why the bounds differ

The [bounded schedule](FORKLIMIT.md) at k = h+1 decides full membership by the [DAG length bound](FORKCAP.md). A private path supplies a wrong graph for each required test. Two different required tests have disjoint sets of distinguishing words, even if the words are very long. The adaptive validator retries only erasures and can reject at the first delivered mismatch. Erasing the first e attempts forces the remaining accepting path to cover all C requirements. A fixed decoder must handle erasing every disagreement with any one wrong graph, so each requirement needs at least e+1 positions. Repeating each word e+1 times suffices.

`correct` connects the executable acceptance function to substitution. `adversary` and `modelPath` prove the loss-free obstruction. `verified` checks adaptive logs. `fixedWorks` checks fixed tapes. `comparison` states both optimality equivalences. The correspondence control acquires Vepo parent rows in a disposable fixture and models every reply, change and erasure in memory.

```sh
python3.13 -B research/lean/forkloss_controls.py
python3.13 -B research/lean/library.py check Envelope.ForkLoss.comparison
```

The first command audits the closure and runs the controls. The second independently checks the proof closure.
