# Adaptive reduced replies and changes of interface

```lean
import ViewAdaptiveDirection
open Envelope Envelope.HistoryAdaptiveReduced
#check HistoryAdaptiveReduced.criterion
#check HistoryAdaptiveReduced.changes
#check HistoryAdaptiveReduced.gap
#check HistoryAdaptiveReduced.direction
#check HistoryAdaptiveReduced.minimum
#eval HistoryAdaptiveReduced.packed 2 false true 9
#eval HistoryAdaptiveReduced.packed 3 false true 128
#eval HistoryAdaptiveReduced.packed 3 true true 128
```

Use the settings of HISTORYVIEWADAPTIVE.md. For reduced strategies only one-bit edges matter. Include all permitted inputs. If any input is permitted forward, or two distinct inputs in reverse, include both endpoints of every one-bit edge. When each strategy must identify the permitted inputs, skip edges touching a permitted input. This also gives the least sample for every ordered reduced strategy change by using the forward setting.

Consider only the all-ones mask as a permitted hit and require identification. For width n at least two, validating all ordered changes between fixed reduced menus requires just that mask. Validating all changes between adaptive reduced strategies takes exactly 2^n inputs. The count is sample length. A strategy may stop at a particular pair and continue distinguishing all other inputs.

For two families with the hypotheses of HistoryAdaptiveSample.Family, validation from the first to the second is equivalent to passing both checks below.

1. Validate each source transcript key against identity.
2. Validate identity against each destination transcript key.

Each direction has its own activation threshold. Take the union of the corresponding required memberships. For all six directed changes between raw, joint and reduced together the forward raw sample suffices and is least. The permitted inputs and identification restriction are shared. Each strategy is independently chosen. The control enumerates bounded question partitions and adaptive refinements on modeled graphs.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryAdaptiveReduced.direction
python3.13 -B research/lean/historyviewmixed_controls.py
```
