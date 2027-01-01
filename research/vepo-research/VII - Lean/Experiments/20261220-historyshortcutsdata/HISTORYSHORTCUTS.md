# Known line of descent

```lean
import ShortcutLaw
open Envelope Envelope.HistoryShortcuts
#check law
#check sufficient
#check unchanged
#eval HistoryShortcuts.schedule (fun i => [3,0,2,1][i]?.getD 99) 4
```

Take the parent-closed histories and paired raw queries in HISTORYEDGECOUNT.md. Suppose n sites are ordered by known ancestry, with edges increasing in rank. Every site except the last has its immediate successor as a parent. Any subset of longer forward edges is allowed. The public rank map and its inverse can order IDs differently from the tie rule.

The exact deterministic worst case for full substitutability is **(n−1)(n−2)/2** paired attempts, zero through n = 2. Scan the nonconsecutive rank pairs using the length-two or length-three edge probe. Direct parent links for consecutive ranks are already guaranteed.

For necessity run any tester on two graphs containing every forward edge. Remove one shortcut on the second side. Every other unordered pair retains its direct edge, hence its price-one winner. Self-pairs also remain unchanged. Any affected query has to use the removed shortcut's own unordered endpoints. Thus the equal-input trace must cover every shortcut even when the tester can choose arbitrary legal lengths and different questions on the two sides.

At five visible sites this takes six attempts. Without ancestry information HISTORYEDGECOUNT.md needs twenty. The lower family here allows vertices with many parents. Controls include a path induced by the disposable ranked fixture with synthetic shortcut variations.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryShortcuts.law
python3.13 -B research/lean/historyshortcuts_controls.py
```
