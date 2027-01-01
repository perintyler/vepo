# How much cache capacity must survive a key change?

```lean
import ViewBundleLaw
open Cache Cache.ViewBundle
#check ViewBundle.fixed
#check ViewBundle.atDepth
#check ViewBundle.initial
#check ViewBundle.test
#check ViewBundle.law
#check ViewBundle.shortLaw
#eval requests Unit false [0,1,2] |>.map (fun x => (x.1.toOption,x.2))
```

Start with a refinement of the key and apply the equality test from HISTORYVIEWSPLIT.md. If it passes, replace the comparison of the two cache limits and individual weights with this exact test.

1. Choose permitted hit inputs with distinct target keys. For source and target entry limits s and t, only lists of length at most min(s, t + 1) matter.
2. Check if their source keys fit together. If so, their target keys must fit together too. Include both total bytes and entry count.

If a set fails, acquire the inputs in order in a single original trace. For each input, add a copy of that trace with one hit on the chosen input appended. At depth zero, that same final original prefix must supply every alternative. A silent original trace has first feasible depth zero. Allowing a different target depth therefore cannot save this batch. The length bound is on the acquisition list. Each added trace has one further event.

For example, three distinct keys of weight three under five slots and six bytes have exactly the same feasible sets as the same keys of weight two under two slots and four bytes. Conversely, making every key fit by itself may still lose the pair. For arbitrary key changes see HISTORYVIEWUNIVERSAL.md.

The finite controls compare weight sums with the Lean policy test, including aliases derived from graph winners. Disposable Vepo IDs provide rank order only.

```sh
python3.13 -B research/lean/library.py check Cache.ViewBundle.shortLaw
python3.13 -B research/lean/historyviewbundle_controls.py
```
