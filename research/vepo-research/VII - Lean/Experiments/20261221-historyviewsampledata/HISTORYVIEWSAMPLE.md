# Which sample catalogs suffice for every cache budget?

```lean
import ViewSampleLaw
open Cache Cache.ViewCertificate Cache.ViewSample
#print ViewSample.Adequate
#check ViewSample.law
#check ViewSample.allErrors
#check ViewSample.detectSplit
#check ViewSample.detectMerge
def single : Cap Nat := ⟨1,1,fun _ => 1⟩
#eval scan [0] (· == 0) (fun _ => 0) single id single
#eval scan [0,1] (· == 0) (fun _ => 0) single id single
```

Fix a sample list, the two key functions and which inputs can be hits. Consider all entry limits, byte limits and key weights, including zero. The checker from HISTORYVIEWDIAGNOSE.md agrees with universal policy transfer for every pair of budgets exactly under these conditions.

1. Every source key with a permitted input has a permitted representative in the sample. If no input is permitted, stop here.
2. If the sample reveals a source key splitting into two target keys, stop here. Otherwise there must be no such split anywhere.
3. If the sample reveals two source keys merging, stop here. Otherwise there must be no merge anywhere, unless all permitted inputs have the same target key.

Both pair searches include disallowed inputs. One witness of the relevant type suffices. The first example above omits the disallowed acquisition 1. It passes, yet the second example returns a valid split. Conversely, a smaller list can be entirely sufficient.

Why require every eligible source key? A weight function can make just that key affordable and the target can have zero entries. A missed merge between two disallowed inputs can still matter. If two distinct target classes may be hit, compare two one-slot budgets and use the merged inputs as signals.

The criterion is uniform over all budget choices. At a fixed pair, a catalog that fails the criterion may still give the correct answer. The error type may be empty. Projected ID tests only provide order for synthetic graphs.

```sh
python3.13 -B research/lean/library.py check Cache.ViewSample.law
python3.13 -B research/lean/historyviewsample_controls.py
```
