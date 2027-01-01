# Decide cache policy existence for a supplied trace list

```lean
import CompilePreview
open Cache Cache.Compile

def sample : List (List (Event Nat Unit)) :=
  [[(.ok 0,false),(.ok 1,false),(.ok 0,true)],
   [(.ok 0,false),(.ok 1,false),(.ok 1,true)]]
def one : Cap Nat := ⟨1,1,fun _ => 1⟩

#eval preview sample id 0 one
#eval preview sample id 1 one
#eval rule sample id 1 [(.ok 0,false),(.ok 1,false)] [(.ok 0,true)]
#check Compile.law
#check Compile.witness
#check Compile.minimal
#check Compile.exactPreview
```

Expect false, true and [0]. The common prefix alone leaves two possible hits. One event of preview identifies the key to retain.

For any observation function g on original prefix and remainder, use `Compile.test ts g f dst`. It compiles one edge per original event and one start per trace. The destination key map f may merge successes. Errors and flags survive. Empty traces still contribute starts. All cuts sharing a label receive the same resident list. A stop alone imposes no empty-state requirement. See HISTORYOBLIGATIONS.md and HISTORYOBLIGATIONFINITE.md.

On success, `policy ts g f` works and its keys at each label belong to every feasible policy there. List order is immaterial. Generic compilation requires decidable equality of labels and keys. A generic label may use future data. For the full encoded prefix and next d encoded events use `preview` and `rule` with decidable equality of keys and errors. Pass the exact truncated preview to the returned rule. Payloads can matter even when neither error acquires a key.

```sh
python3.13 -B research/lean/library.py check Cache.Compile.exactPreview
python3.13 -B research/lean/historyobligationcompile_controls.py
```

The decision covers the supplied corpus. Coverage of actual workloads and semantic safety of the key map require separate arguments. The fixture provides ranked IDs and parent edges for modeled workload examples.
