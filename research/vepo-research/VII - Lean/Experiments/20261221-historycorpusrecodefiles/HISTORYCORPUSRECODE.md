# Replacing abstract cache keys with finite labels

```lean
import CorpusSurrogate
open Cache Envelope

def sample : List (List (Event Nat Unit)) := [[(.ok 0,false),(.ok 1,true)]]
def clockLabel : Obligation.Label Nat Unit Nat := fun q _ => q.length
def one : Cap Nat := ⟨1,1,fun _ => 1⟩

#eval Compile.test sample clockLabel (fun _ => 0) one
#eval Compile.test sample clockLabel id one
#check Recode.transfer
#check Recode.invariant
#check HistoryCorpus.surrogate
#check HistoryCorpus.certified
```

The first check returns true and the second false. The first acquisition must supply the later hit. Giving each entry its own ID breaks this alias.

Fix the labeling of original trace cuts throughout. For each entry x acquired with a required hit and each entry y acquired successfully with either flag, check whether their abstract keys agree. For one-way transfer, equal keys here must receive equal replacement IDs. Require at least the old capacity limits and no higher weight on the demanded entries. For equivalence require equality of those weights and limits, and agreement of the two equality tests in both directions. Aliases confined to keys never demanded need no such check. An acquisition and the demand can occur on different traces sharing a label.

The abstract theorem permits arbitrary languages. On finite lists the checker can use surrogate IDs with decidable equality. The proof of fidelity remains an input. A change to the observation labels themselves needs a separate argument.

## Using the result for joint decisions

Use HISTORYCORPUS.md. Check recognition separately on successfully acquired entries, with the stated improvement assumption for the frontier reduction. Use the surrogate only to decide policy feasibility or compare two observation functions. The decoder still uses the original joint code. With a faithful surrogate, zero and one weights and minimum byte limit one suffice for all-budget comparison on that corpus. This avoids requiring decidable equality on abstract joint codes. A policy check can pass while the reference answer is wrong.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryCorpus.certified
python3.13 -B research/lean/historycorpusrecode_controls.py
```

The ranked examples use real IDs and parents with synthetic variants, status schedules, queries, weights and traces.
