# Replace adaptive comparisons by static keys

```lean
import ViewStaticLaw
open Envelope Envelope.HistoryAdaptiveStatic
#check HistoryAdaptiveStatic.pin
#check HistoryAdaptiveStatic.describe
#check HistoryAdaptiveStatic.realize
#check HistoryAdaptiveStatic.transfer
#check HistoryAdaptiveStatic.law
```

For each reader choose a center input and a legal question list, possibly empty. Give the same key to all inputs agreeing with the center on every question. Give each remaining input a unique key. If the identification requirement is active, discard a choice whenever a permitted input shares a key with a different input. Compare every remaining pair of choices independently, using the same sample and hit predicate.

This decides the same uniform validation property as quantifying over all allowed adaptive strategies under the hypotheses of HISTORYVIEWFOCUS.md. A strategy with at most one nonsingleton class supplies a list on a path in that class. In the fully identifying case any path works. Conversely an identifying fallback realizes each eligible list as a strategy. Equality classes determine the validation verdict even across different event and key types.

Only the validation property transfers. A list's raw reply vector may merge inputs outside the chosen class. The result gives no bound on the length of the realizing adaptive strategy or the number of legal questions to consider.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryAdaptiveStatic.law
python3.13 -B research/lean/historyviewstatic_controls.py
```
