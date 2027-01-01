# Minimum number of surrogate labels

```lean
import NumberLaw
open Cache Cache.Numbering
def logbook : List (List (Event Nat Unit)) :=
  [[(.ok 0,true),(.ok 0,true),(.ok 1,true),(.ok 2,false),(.ok 3,false)]]
#eval (Support.entries logbook).map (number logbook (fun x y => x==y))
#check Numbering.faithful
#check Numbering.coarsest
#check Numbering.smallest
#check Numbering.minimumLabels
```

The numbering example emits [0,0,2,3,3]. It illustrates label construction independently of cold feasibility. The first hit in this example would be impossible at a cold start.

List successful events requiring hits in order, including repeats. For each successful entry return the index of the first demand with the same key, or the length of the demand list if none matches. This needs a Boolean test that compares keys correctly when the first entry is demanded and the second was successfully acquired anywhere in the corpus. See HISTORYCORPUSRECODE.md for the exact faithfulness contract.

Every faithful replacement refines this partition on acquired entries. One distinct label per distinct demanded key is necessary. One further label is necessary and sufficient if any acquired key was never demanded. This includes zero labels for empty support and one for nonempty support with no hits.

The theorem counts distinct labels in use. Indices can have gaps. It gives no lower bound on slots or bytes and no promise of answer equivalence for the fallback label. The optimum exists classically even without a computational equality test. HISTORYCORPUSQUERIES.md shows how ordinary observations can provide comparisons.

```sh
python3.13 -B research/lean/library.py check Cache.Numbering.minimumLabels
python3.13 -B research/lean/historycorpusnumber_controls.py
```
