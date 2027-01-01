# When a shortest catalog needs zero or two extra rows

```lean
import ViewProtectedCases
open Cache Envelope Envelope.HistoryProtectedMenu
#check ViewProtected.cost
#check ViewProtected.law
#check HistoryProtectedMenu.raw
#check HistoryProtectedMenu.joint
#check HistoryProtectedMenu.reduced
#check HistoryProtectedMenu.cubeOptimal
#eval sizes false
#eval sizes true
```

For a fixed change from key f to key g, protect the class of each permitted hit. For every permitted x and every y, require that f equates x and y exactly when g does. This allows aliases. A sufficient special case is that both keys distinguish each permitted hit from every other input, including ineligible inputs.

Start with an adequate reference as in HISTORYVIEWMINIMUM.md. Count distinct permitted source keys. That many rows suffice when there are no permitted hits. Otherwise the same count suffices exactly when both conditions hold.

* Equal f keys imply equal g keys everywhere.
* Equal g keys imply equal f keys everywhere, or all permitted inputs have the same g key.

When these conditions fail under protection, exactly two extra rows are necessary and sufficient. Any witness of a disagreement requires two ineligible rows. Without protection a permitted input and one extra row can suffice.

The examples change between legal raw menus inducing the partitions 0,1,2,2 and 0,1,2,3 on masks in packed order. Read the lengths as first to first, first to second, second to first, second to second. Permitting mask 0 gives [1,3,1,1]. Permitting masks 0 and 1 gives [2,4,4,2]. The menu lemmas connect encoded equality to observations on the two-site family. Vepo IDs supply order in the disposable control.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryProtectedMenu.contrast
python3.13 -B research/lean/historyviewprotected_controls.py
```
