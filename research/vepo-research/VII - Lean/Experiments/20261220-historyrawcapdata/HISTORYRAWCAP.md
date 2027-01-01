# When can raw assignments replace the full test?

For a [bounded interface](HISTORYINTERFACE.md) let k be the cap on old exposed IDs. A shortcut tests each target word under every symbol map using at most k labels. It ignores further tests from filtered first occurrences of the target. On the **source** side it still allows both raw and filtered words.

## Sharp cutoff

The shortcut is valid for all sources if each target word meets at least one of these conditions.

* It has at most k distinct labels.
* Its total length is at most k+1.

For k below two there are no mixed images and the shortcut always works on unit rows. For k at least two, increasing both bounds by one permits a failure. The bounds guarantee validity uniformly. Individual policies can exceed both and still work.

## Why it works

If a target has at least r distinct labels and 2 ≤ r ≤ k, one raw assignment uses all r labels. A match forces some source word of width at least r. Its [first occurrences](HISTORYWIDTH.md) cover all mixed images of length at most r. This supplies each missing reduced test under the first condition. Under the second condition any face different from the original is a proper sublist of length at most k.

## A failure at the boundary

At k = 2 take target [0,0,1,2]. Allow every four-position word using at most two distinct symbols as the source. Every raw assignment passes. The target also has a three-position first-occurrence face. Assign it counts 1 and 2. The source cannot produce this split. Its faces have length four or at most two. A positive representative would require length divisible by three.

In general use a target of length k+2 with one label repeated, and all source words of that length and width at most k. The missed split has counts 1 and k. Two exposed IDs already realize a counterexample. The graph construction changes one hidden edge. A bounded control also checks a positive exception beyond both limits, counts 2,2,2 at k = 2.

```lean
import RawCapLaw
open Envelope.HistoryRawCap
#check law
#check sharp
#eval twice 3
```

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryRawCap.law
python3.13 -B research/lean/historyrawcap_controls.py
```

The native fixture supplies parent relations and five ID ranks. Generated comparisons and policy observations remain modeled.
