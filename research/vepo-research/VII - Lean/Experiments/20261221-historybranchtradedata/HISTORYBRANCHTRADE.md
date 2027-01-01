# Choosing between fewer questions and shorter transcripts

```lean
import BranchTradeLaw
open Envelope Envelope.HistoryBranchTrade
#eval red (fun i : Fin 3 => i.val == 0)
#eval HistoryBranchTest.plan (fun i : Fin 3 => i.val == 0)
#eval HistoryBranchJoint.probe (fun i : Fin 3 => i.val == 0)
#check HistoryBranchTrade.same
#check HistoryBranchTrade.rawLaw
#check HistoryBranchTrade.redLaw
#check HistoryBranchTrade.law
```

Fix a target with k missing shortcuts on n leaves. Test equality over the full family of HISTORYBRANCHJOINT.md. Let B = n+k+[k<n]. Count each word as one question and each site occurrence as a symbol. Brackets are one for true and zero otherwise. Each row gives the smallest feasible pairs of caps. Larger budgets also work.

| Interface | Questions | Total symbols |
| --- | ---: | ---: |
| Reduced | k+[k<n] | B |
| Raw | [k>0]+[k<n] | B |
| Joint, except k=1<n | [k>0]+[k<n] | B |
| Joint, k=1<n | 2 | n+2 |
| Joint, k=1<n | 1 | 2n+1 |

An accepting trace of a correct deterministic tree is a fixed identifying list. Comparing to target replies in order and rejecting on the first mismatch meets both caps on every input. The same pair of caps therefore works for the target trace, the worst case for this target test and fixed certificates. The result does not give one tree that identifies an unknown arbitrary input.

Use the pair for each expected missing leaf in the reduced model. In the raw model combine them into one word repeating the tip once per leaf. Both use the present group with one tip when nonempty. Use the raw plan for joint replies unless a one-question cap calls for the special probe in HISTORYBRANCHJOINTLENGTH.md. The example with three leaves needs either two words of total length five or one of length seven.

HISTORYBRANCHSYMBOLS.md supplies the common lower bound. The controls compare predicted budgets with exhaustive small graph responses and acquired ranks under synthetic edges. The two costs omit distance computation and are independent of native latency.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryBranchTrade.law
python3.13 -B research/lean/historybranchtrade_controls.py
```
