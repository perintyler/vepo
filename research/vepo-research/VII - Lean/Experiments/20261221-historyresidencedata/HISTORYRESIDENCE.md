# Exact cache budgets for selected hits

```lean
import ResidenceLaw
open Cache Cache.Residence Envelope
#check Cache.Residence.horizon
#check Cache.Residence.witness
#check Cache.Residence.first
#check HistoryResidence.factor
#check HistoryResidence.law
#eval (twice Nat [2,4,1]).map fun e => (e.1.toOption, e.2)
```

A cold cache has slot and byte limits. Each event carries a fresh acquisition result and a flag. A true flag requires success and prior residency. False permits bypass, even for a resident item. After an event keep any fitting subset of the previous entries and the new acquisition. Encode each successful acquisition by a fixed key, preserving errors and flags. The plan may use the full trace.

**Every feasible trace of length at most n has a feasible encoded plan exactly when every fitting source set of at most ⌊n/2⌋ entries has a fitting image.** Each distinct key is charged once. For unbounded traces drop the cardinality restriction.

To see sufficiency, at each cut discard source entries absent from the remaining trace. The remaining set fits, has at most one member per preceding event and at most one per future event. Store its image. The next hit is preserved and nothing is introduced before acquisition.

For necessity, load each member of a fitting set once with the flag off and then require each to hit. All distinct keys must be present at the midpoint. One representative per key suffices to exhibit failure. The shortest failing trace has twice the size of a smallest offending set. This concerns plan feasibility alone.

## Applying the result to tagged histories

For n ≥ 1 the recognition and capacity requirements are independent. Apply HISTORYFRONTIERTAGS.md with the same history assumptions. Active tests must cover each minimal bad history, and fitting sets up to the stated size must have fitting encoded images. These two conditions together are necessary and sufficient. A recognition failure already appears on one bypassed event. At n = 0 there is no answer to check.

Three source entries weighing 1, 2 and 2 can fit in five bytes. If the first two share a key, the two destination keys can each weigh two and fit in four bytes. This sharpens the sufficient pointwise assumptions of FrontierReuse.lean.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryResidence.law
python3.13 -B research/lean/historyresidence_controls.py
```

The fixture uses ranked parent data. Weights, events and changed histories are synthetic. A single policy acting on prefixes alone is a separate question.
