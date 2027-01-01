# Maximum length of the grouped schedule

```lean
import PeakLaw
open Envelope Envelope.HistoryPeak
#check HistoryPeak.plain
#check HistoryPeak.law
#eval (List.range 11).map HistoryPeak.limit
```

The selector in HISTORYREFERENCE.md has a sharp worst-case list length under any valid naming of n sites. For n ≤ 2 it asks nothing. For n = 3 it asks once. From n = 4 onward the maximum is ⌊(n−1)²/4⌋ + 1. This counts list entries. Other schedules can do better for particular references.

On a line with no shortcuts each source pairs consecutive targets starting two ranks later. A row with m targets costs ⌈m/2⌉. Summing gives ⌊(n−1)²/4⌋ with natural subtraction. The count holds even for invalid names. The correctness guarantee uses valid names.

Add a single shortcut from rank n−3 to n−1, counting from zero. That row still costs one, while the row just before it has to split its only pair. This realizes the extra question for every n ≥ 4. PeakModel proves that the witness is valid, PeakCost counts the entries and PeakLaw combines attainment with the general upper bound.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryPeak.law
python3.13 -B research/lean/historyreferencepeak_controls.py
```

The finite controls also test other maximizers. Their classification is experimental. See HISTORYTERMINAL.md for a single longer probe on a plain reference.
