# Two parents recover unrestricted observations

For a fixed pair of bounded history rows and a fixed word, agreement under every extension with at most **two parents per fresh vertex** is equivalent to agreement under every legal extension. Both rows share a bound and an exposed interface. The result needs no unit-row hypothesis.

The threshold is sharp for every word with at least two distinct symbols. The same pair of histories, with two exposed sites at distance one or two from a common root, agrees on every unary observation and separates at two parents. Individual pairs can need fewer parents.

## Why two stages suffice

1. Pick the raw word or a selected list of first occurrences, with at least two distinct symbols. Assign the selected symbols to exposed IDs. Test that comparison using an old entry and a path to a new competitor per tip. The competitor can be priced at the winning old score. A tie favors the lower old ID.
2. Make the probe tips available as old entries to a [unary extension](HISTORYLINE.md). Give every original symbol a distinct new ID, with discarded classes on the first retained tip’s path. On the selected arm this preserves the first-stage winning ID. All discarded classes receive fresh names, even if the first-stage entry assignment merged some labels.

The union of the two stages is legal. Every second-stage name is separate from the updated interface and the paths of the first stage. The union has exactly the sequential path relation, including nonminimal lengths. A per-vertex parent bound holds through both stages. Vertex counts and path lengths can grow.

In one direction, a winning score in the first history gives an upper bound on the score for the same ID in the other. Exchange the histories to get equality. This recovers the [fixed-word key](HISTORYSHAPE.md) for mixed words. The repeated-site case already follows from unary tests.

## Policy implication

Let m and n be positive parent bounds for source and target, respectively. For universally quantified bounded unit histories with at most k exposed old IDs, [coverage at k](HISTORYINTERFACE.md) is the criterion except when m is one and n is at least two. In that case implication holds exactly when k is below two or the target has no mixed word. See [the unary case](HISTORYBOTH.md).

```lean
import JoinLaw
open Envelope.HistoryJoin
#check paths
#check again
#check face
#check complete
#check sharp
#check law
```

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryJoin.law
python3.13 -B research/lean/historyjoin_controls.py
```

The controls print the two stages separately and compare their union in a graph evaluator. On a graph acquired from a disposable fixture and its modeled edge subdivision, the raw winner and ordered maxima agree while the maximal winner changes at the same score. The native graph acquisition does not certify hypothetical appends or the Rust comparison implementation.
