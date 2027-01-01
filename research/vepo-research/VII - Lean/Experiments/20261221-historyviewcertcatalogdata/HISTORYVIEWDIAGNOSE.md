# A checker that reports why a key change fails

```lean
import ViewCertificateScan
open Cache Cache.ViewCertificate
#check ViewCertificate.law
#check ViewCertificate.reject
#check ViewCertificate.refutes
def twoSlots : Cap Nat := ⟨2,2,fun _ => 1⟩
def oneSlot : Cap Nat := ⟨1,1,fun _ => 1⟩
def aliasKey (x : Nat) := if x==2 then 1 else x
#eval scan [0,1,2] (· == 0) aliasKey twoSlots id twoSlots
#eval scan [0,1,2] (fun _ => true) id twoSlots id oneSlot
#eval scan [0,1,2] (fun _ => true) id oneSlot aliasKey oneSlot
```

Use a Boolean predicate for permitted hits and list the inputs available for acquisition. Include values that cannot be hits. Only the two encoded key types need decidable equality. The result is either none or a failure with actual inputs.

| Result | How to reproduce the failure |
|---|---|
| split a i j | Acquire a and i, then hit a. Add a copy with j replacing i. |
| load l | Acquire l in order. For every entry add a copy ending in that hit. |
| merge i j l | Use i and j to signal the selected input, then acquire l. Add copies ending with each selected hit. See HISTORYVIEWUNIVERSAL.md. |

Every returned failure refutes universal transfer, even on an incomplete sample. A none result is conclusive with a complete input list. The natural-number examples above illustrate failures, so their finite lists suffice. HISTORYVIEWSAMPLE.md gives a weaker exact condition for relying on a partial sample across budgets.

The checker filters permitted source-affordable hits and keeps one representative per target key. It tests equality changes on the original unfiltered list. In the equal-class branch it examines bounded sublists of the representatives. A merge instead triggers a fit check on the entire live collection. The implementation may enumerate many sublists. It makes no runtime guarantee. The tests use synthetic cache inputs, including modeled graph replies with projected ID order.

```sh
python3.13 -B research/lean/library.py check Cache.ViewCertificate.law
python3.13 -B research/lean/historyviewdiagnose_controls.py
```
