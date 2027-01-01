# All tied nearest syntax repairs as a small relation

Private 2d173b7cdbd6af7aa0fa782755255e2fc821fe9054c1afb022402bcaf48a73e1. For every old model on each of the ten affected formulas, compute exactly the toggle sets giving a nearest stronger model with the same caller truth vector. These are model bits including gates. There is no claim of minimum byte edits. On 16→0 grounded, only 38 of 1699 inputs occur anywhere in the reduced predicates, at most 33 in one. The ungrounded counterpart uses 35 total. This suffices even when the remaining variables are arbitrarily correlated. No assertion that all 38 are necessary.

## Derivation

A variant of [bounded SAT search in a Hamming ball](https://people.inf.ethz.ch/emo/SatSem05/Papers/DantsinEtal02TCS.pdf) and [knowledge compilation](https://arxiv.org/abs/1106.1819), shared across unknown centers with model-specific caller locks. Partition old models by exactly which new guards they violate, discarding only unit contradictions. Every repair hits each violated scope. Generate inclusion-minimal hitting sets by incremental transversal expansion and subset removal. Write k for minimum size. The repair638 certificate gives a bound b by counting distinct update variables attached to initially violated guards. Check no update makes any guard literal false. Thus an initially true guard remains true. An initially false guard can become true before its turn, which only reduces the bound. Check b ≤ k+1 on every retained partition.

For any optimal toggle set T choose an inclusion-minimal hit H contained in it. Either T equals H or T includes just one more variable v. In the latter case H alone must break a constraint or observable, since otherwise it would cost strictly less. The broken scope contains v, and touches H either because it held originally or because H hits every failed guard. Therefore generate one-step neighbors using **all** hard rows, new guards and conjunctions. As Sol observed, omitting previously satisfied new guards loses the sole correction of 00 under a AND (NOT a OR b). If b exceeds k+1, this particular theorem does not suffice. Generation may be exponential in guard count and failed scope width.

For a proposed toggle set, test all touched rows after sign substitution. A touched observable conjunction cannot be true both before and after since a factor flips. Require it false both times. Untouched rows remain valid, given a hit and membership in the old theory. Use reduced Boolean diagrams over old variables, retain feasible size k and exclude their union from larger proposals, retaining all ties. Some predicates can only be true outside the old theory. The relation must be queried on old models.

## Measurements

Pair | Grounded model bits | Partitions | Unrestricted hit extension proposals | Local candidates | Nodes after compaction | Input support
---|---:|---:|---:|---:|---:|---:
32→24 | 107 | 4 | 6 | 6 | 11 | 3
24→16 | 203 | 2 | 3 | 3 | 6 | 2
16→8 | 1132 | 16 | 61047 | 1377 | 414 | 38
8→0 | 697 | 64 | 70 | 70 | 52 | 10
16→0 | 1699 | 16 | 91665 | 1377 | 374 | 38

Unrestricted proposals count before deduplication and local candidates after. On 16→0 grounded, local generation has 1377 one-extra proposals plus the eligible hits before deduplication. The full ambient radius-five ball contains 117627657478440 subsets per center. Neither comparison is a runtime ratio. Construction costs include 102619 allocated nodes, 244155 Apply entries, 359352 unit lane charges and 174400 literal visits on that instance, plus certificate discovery in repair638. The 189 roots are distinct output masks with nonzero predicates before imposing old feasibility.

Exhaustive comparison on 2292 tiny theories finds 5186 old models with a bounded answer, 167 with ties, 61 feasible only outside k+1. Correctly report empty bounded results on the latter. All ten worst-case witnesses reproduce, with eight cost-five choices on each long interval layer. Explicit counterexamples to pointwise optimality of repair638 in challenge.log for 16→8 and 16→0 on both theories. The sole nearest solution toggles 1419 or 2006 respectively at cost one, versus two for the minimax rule. Next count how often the difference matters under explicit weighting, and separate redundant law effects.

## Replay

Byte-identical bash "$E/replay.sh" from pinned Slot with E here. Inputs windows635/fixed.log b2c38cfe42b7cb5e0ea035be3d9d79c2e09d16c9e4af16991f020539644d2c8f, seams636/scan.log 78106b97324039e1ca0c7219952da19c020a84d9499ff2875e311716863a26ca and repair638/double.log. Git pairs and file counts, 16→0 joins last two.

```
pair 96 80 ffd495f9758eaf8e1b1e7d9485b29f653b8d50e9 0bab9ae8f1c14d7ba657a4d8a75f4e496d6f5857 51 63
pair 80 64 0bab9ae8f1c14d7ba657a4d8a75f4e496d6f5857 53193fa2cc5d39cda0a48a4d8ebea5c1c4f03a99 63 80
pair 64 48 53193fa2cc5d39cda0a48a4d8ebea5c1c4f03a99 d6a66552d3a40af452bba197cec284890bd8ccb9 80 80
pair 48 32 d6a66552d3a40af452bba197cec284890bd8ccb9 1837df17cdfa2d216028bc45863d659facb10549 80 87
pair 32 24 1837df17cdfa2d216028bc45863d659facb10549 551a7f51a598cfb1e99f026dfd95590e8cd4e543 87 88
pair 24 16 551a7f51a598cfb1e99f026dfd95590e8cd4e543 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b 88 94
pair 16 8 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b 20e95f5c848fc0a6a76b78eba51c3ac53ff69f94 94 169
pair 8 0 20e95f5c848fc0a6a76b78eba51c3ac53ff69f94 d6036f206787580a4b0f6d8548b43e1579589ecf 169 195
```

Evidence cd85fbdaf236b9ab34ca2c7013eafe01726500db5129b4418d52bc5cea0234da.
