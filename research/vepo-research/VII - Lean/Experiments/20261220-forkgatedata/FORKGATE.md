# Decide fork membership from one bit per packet

Suppose each old test can tell you only whether a particular ID won. For ports 1 and 2, compare the edges (1,0),(2,0) with (1,0),(2,3),(3,0). On a word containing both ports the only common candidate is 0. On a constant word the port wins. Every old winner agrees. The scores on [1,2] are 2 and 3. The theorem `ForkGate.separation` proves agreement on every old word, failure of substitution, and opposite bits after adding a small graph.

## How to run it

```lean
import GateExample
open Envelope Envelope.ForkGate
#eval make false 5 0 [1,2]
#eval KeepTrial.observe detour (make true 5 0 [1,2])
#eval KeepTrial.observe straight (make true 5 0 [1,2])
#eval probeAll false [1,2] 5 0 2 detour
#eval bill false (ForkLoss.queries [1,2] 0 2)
```

The three answers are false, true, false. The full lexical list consumes 12 rows and 16 edges. Use `packets` to precompute each block and `trace` to keep previous insertions. The original rank order must be consistent. Use `KeepTrial.startAt es B` or a supplied T above the target, visible IDs, all visible walk destinations and all existing edge sources. The automatic choice inspects the graph. A supplied reserved block can be independent of the hidden graph. Reusing even an unreachable source can corrupt a result.

## Why it works

For word length n ≥ 2 create a fresh root T, then a chain back to T. Give each occurrence a distinct tip with one old parent and one chain parent. The first tip sees T directly, ruling out every other fresh common candidate. Under lexical order the remaining tip distances to T are 3,2,2,... . Every old score rises by n. The fresh score is 2n, so an old target wins precisely when it won at cost at most n. For an invisible target on unit edges this forces equality.

| Mode | Rows | Edges | Root cost |
|---|---:|---:|---:|
| false, old IDs first | n+3 | 2n+2 | 2n |
| true, doubled word | 2n+4 | 4n+3 | 4n+1 |

The second mode doubles each old score, adds 2n and uses distances 1,4,2,... to T. The abstract theorem `strict` allows any tie decisions against fresh competitors, preserving the target's comparisons with old IDs. The executable observer uses numeric rank in both modes. Each fresh row has at most two incomparable parents. This construction needs a fresh root with no old attachment. See [EMIT.md](EMIT.md) for a different construction under attachment requirements.

## What the classifier guarantees

Use [the bounded DAG assumptions](FORKLIMIT.md) on the original input. There are at least two distinct visible ports, each below B. The invisible target i is below B. At most h hidden IDs including i cover the hidden edge endpoints. Pass the correct bound h ≥ 1. The reference graph sends each port to i. `membership` identifies full substitutability for this reference. The test list uses [the loss-free schedule](FORKLOSS.md), accumulating previously printed edges and retaining all tips at every step. `bill` sums the table over the words. Cost optimality for arbitrary graph extensions remains open. The classifier assumes faithful replies.

```sh
python3.13 -B research/lean/library.py check Envelope.ForkGate.separation
python3.13 -B research/lean/forkgate_controls.py
```

The second command audits the closure and runs five controls. The disposable fixture provides real parent edges and rank order. Packet emission, accumulation, and winner checks are modeled locally. No Rust equivalence is implied.
