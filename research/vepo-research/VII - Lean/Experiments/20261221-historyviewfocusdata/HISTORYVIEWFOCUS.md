# Compare adaptive readers one class at a time

```lean
import ViewFocusLaw
open Envelope Envelope.HistoryAdaptiveFocus
#check HistoryAdaptiveFocus.focus
#check HistoryAdaptiveFocus.coverage
#check HistoryAdaptiveFocus.forward
#check HistoryAdaptiveFocus.reverse
#check HistoryAdaptiveFocus.law
```

Fix two readers with decidable replies and one legal strategy on each side distinguishing every input. Use the same sample, permitted hits and identification requirement on both sides. Keys are ordered reply transcripts. The question is whether the sample scan decides universal transfer of feasibility correctly for every pair of budgets, for every allowed pair of strategies.

It suffices to compare strategies each having at most one reply class containing multiple inputs. Include strategies distinguishing all inputs. The one class may have arbitrary size. Keep it intact by following the questions at a chosen input and switching to an identifying strategy on disagreement. The resulting transcript preserves exactly this class and separates all other inputs.

The restricted comparisons force all permitted inputs into the sample. If any hit is permitted, every nonsingleton source class of an allowed strategy has a sampled representative. With at least two distinct permitted inputs the destination has this property too. In fact each such class contains two distinct sampled inputs. To transfer sample agreement to a particular global pair, focus both sides at a sampled representative. For reverse agreement the proof uses both sample implications. It allows a destination constant on the permitted inputs.

Checking just the two directions through identity can miss a change, as in HISTORYVIEWTRIPLE.md. The pair test here still quantifies over strategies. See HISTORYVIEWSTATIC.md for a formulation using legal lists.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryAdaptiveFocus.law
python3.13 -B research/lean/historyviewfocus_controls.py
```
