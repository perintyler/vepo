# Choose one or two extension questions

The target history has a directed edge from each visible port to a common invisible terminal i. The decision is full substitutability with this history. A question adds a legal fresh graph and observes a word of at least two visible or fresh IDs. The responder minimizes the sum of directed path lengths, breaking ties by the smallest ID. Repetition is allowed.

**Use two questions exactly when all three conditions hold.**

* There are at least three visible IDs.
* There are at least two hidden slots, counting i.
* Some rank smaller than i is invisible.

In every other case use one. This is the exact fixed-list minimum for either graph class below. The upper bound needs just one bit per question, whether i won. The lower bound still holds if the observer returns the winning ID and score or absence. See [the two-rival argument](FORKPOOL.md) for the obstruction. Zero questions always fail because the empty graph disagrees with the reference.

## Inputs and replay

Use N ≥ 2 distinct visible IDs. The ports and i are below B, with i outside the visible list. Use T ≥ B, above all destinations reached by visible walks. The concrete emitter also needs T above all edge sources. Choose T with `KeepTrial.startAt es B` when the graph is available. Otherwise reserve a safe rank block in advance. Use h ≥ 1 hidden slots including i. Count gaps in the shared rank order when checking whether a smaller invisible ID is available.

| Mode | Domain of the minimum | Concrete checker |
|---|---|---|
| false | DAGs, all hidden edge endpoints covered by i and fewer than h other IDs | The same guarantee needs only the hidden destinations covered, with acyclicity |
| true | Directed graphs with that hidden destination cover, allowing cycles | Use this when acyclicity is unknown |

```lean
import OneBill
open Envelope Envelope.ForkOne
#eval price [2,3] 1 2
#eval price [2,3,4] 1 2
#eval program [2,3] 1 2 5 false
#eval play [2,3] [(2,1),(3,1)] 1 2 5 false
#eval play [2,3,4] [(2,1),(3,1),(4,1),(2,0),(3,0)] 1 2 5 false
```

The prices are one and two. The first graph passes. The second fails on a smaller parent shared by two ports. Forcing a single packet there would miss it. A false DAG promise or understated h can cause false positives. The classifier assumes reliable bits.

## Inside one question

Let k be h for a DAG or h+1 for the cyclic mode. Write L = max(N,k). Use N tips with one direct port each and a fallback via a shared vertex to every port. Another L tips each omit one port or none, omitting each port exactly once. Two separate fresh vertices give each group a distance-two path to the same fresh root. That root is the only common fresh candidate. It sets a cutoff at 2(N+L).

An invisible target can meet the cutoff only with all its direct edges. A smaller hidden rival at that cost must also be directly shared by every port. When the one-question rule applies, every relevant earlier pair rival is either impossible or already shared by all ports. A visible port saves one step in the first group relative to the target. In the second group a crossing of length d gives a total of at most L+d for that port. Together these comparisons test the original words through length L+1. Theorems `law` and `horizonOne` make the tie condition explicit.

The combined packet has 4+N+L rows and 2+3N+L+NL edges. The other branch uses the two packets in [FORKPOOL.md](FORKPOOL.md) at horizon k+1. The allowed graph has a fresh root and can contain comparable parents. Maximal reduction keeps all input tips. These are model assumptions and counts. A stricter graph policy needs separate checking.

## Verification

`optimalPrice` and `cyclicOptimal` compare fixed legal questions on the original graph. `length`, `valid`, `check` and `cyclicCase` certify the length and behavior of the concrete program that keeps the first packet during the second observation. `bill` gives the single packet counts.

```sh
python3.13 -B research/lean/library.py check Envelope.ForkOne.bill
python3.13 -B research/lean/forkone_controls.py
```

The controls acquire parent data from a disposable Vepo graph. They model the extensions and score them independently. The checks do not establish Rust equivalence or runtime bounds.
