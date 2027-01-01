# Validate against identity across all legal menus

```lean
import ViewAllSelect
open Envelope Envelope.HistoryAllMenus
#check HistoryAllMenus.general
#check HistoryAllMenus.law
#check HistoryAllMenus.inclusion
#check HistoryAllMenus.simultaneous
#eval packedSample 2 false false 12
#eval packedSample 2 false true 12
#eval packedSample 1 false true 2
#eval packedSample 2 true true 2
```

The same catalog must validate transfer for every legal list of queries, including the empty list. A permitted hit may collide with any other input. The first argument is the shortcut width. Set the first Boolean to true for identity to menu validation. Set the second to true for joint raw and reduced replies. The final bitset marks permitted packed masks.

Include every permitted input. In the forward direction include the following additional inputs if any hit is permitted. In reverse include them if at least two distinct hits are permitted.

* For raw replies include every mask.
* For joint replies at width at least two include every nonzero mask. Below width two include every mask.

A sample works exactly when it contains this list. A sole raw collision can force either endpoint. In the joint case a collision from zero to a singleton propagates to a parallel edge with two nonzero endpoints whenever another coordinate is available. At width one the empty menu can force both inputs. A common sample for all four modes is determined by the raw forward case.

HistoryAllMenus.general uses existence of one identifying menu to derive coverage. The concrete menu families supply that witness. HISTORYVIEWMENUS.md addresses the separate case where each menu must identify permitted hits.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryAllMenus.contrast
python3.13 -B research/lean/historyviewall_controls.py
```
