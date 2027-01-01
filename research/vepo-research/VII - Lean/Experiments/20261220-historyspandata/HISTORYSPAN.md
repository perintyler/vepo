# Recovering full agreement with a distance bound

```lean
import SpanLaw
open Envelope Envelope.HistorySpan
#check law
#check gap
#check fixed
#check localBound
#check finite
#check tightOrder
#check persistent
#check separation
#eval size 3 2
```

Let r count distinct input symbols. With at least two source parents allowed, testing **2C + 1 + 2r** fresh sites suffices to recover the unrestricted agreement key for the word when shortest distances to winners are at most C on both histories. Count only contributions on mixed original or filtered words under arbitrary old substitutions. The histories need a common finite ID bound. The word-level result does not require unit rows. The number of repetitions is irrelevant to this upper bound.

The weaker hypothesis `Gap` needs a separating threshold only when a common winner ID has scores n < t. Assign each symbol an offset in 0 through C, counted once per occurrence. Their sum must fall in [n,t). Require this for either direction of strict inequality. The threshold need not exist for every integer. Two occurrences of each of two symbols give only even sums.

Two chains leading to one fresh root let an old winner compete at that threshold. The old ID wins ties because the root is larger. A distinct symbol lies on each side, excluding internal chain candidates. The second extension selects the desired face. See HISTORYJOIN.md. Unmixed inputs and missing winners are handled before comparing prices.

## Quantifiers

For bounded unit rows, finite source lists T and ordinary transfer, put r equal to maximum source width. If every reachable shortest distance is at most C, this budget works at every parent limit. Conversely, success for every C with its own budget yields ordinary transfer. With at least two exposed slots, an active target and at least two target parents, a successful uniform budget must be at least C − 1. The proof gives growth rates and leaves the constants open.

For arbitrary policies, one fixed pair defeats every budget exactly when ordinary transfer fails. In particular a family tested against itself can have a different witness for every budget while having no persistent witness.

```sh
python3.13 -B research/lean/library.py check Envelope.HistorySpan.separation
python3.13 -B research/lean/historyspan_controls.py
```

The controls include a synthetic edge deletion on a disposable Vepo graph. Only acquisition and rank assignment use the native fixture.
