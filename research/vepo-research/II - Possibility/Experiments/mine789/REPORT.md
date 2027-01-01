# Mining directed substitutions before observing a price frontier

Private 5123e855cebe7a7e6ef1620980d2f3d2cb416c7768f5a1cc6bb36c396330103d. mate788 5bab6a3dfbfaa58c161226fc270e445a205cf1743c1b8ba8b322edbd358cc741. Direct runs, bash "$E/replay.sh" in Slot.

Combine [neighborhood substitution](https://www.sciencedirect.com/science/article/pii/S0004370296000185) with local minimum-witness costs. Connect clauses through hidden variables only. For one visible representative or a pair appearing together on a component boundary, gather every component touching those targets. Keep up to 12 total variables. Tabulate local minimum internal costs by target and exterior visible boundary. Infer a directed flip from pattern x to its bitwise complement when all locally possible boundary rows at x have identical minima at the complement. This sufficient condition guarantees an injective substitution preserving all remaining representative signs and each minimum degree. Grouping clauses through hidden variables keeps every outside term independent of internal choices for each boundary. The conclusion holds for every source output matching x, even when outside clauses forbid many boundary assignments.

For one sign its mate has at least as many votes by injection. For two signs with equal numbers of occurrence aliases, each vote of a third pattern has identical distance to both. Votes at the original pattern pair off with distinct votes at the complement. Thus total disagreement cannot increase. Require a strict bill decrease too. Then we can exclude all matching candidates simultaneously, preserving the original electorate when scoring. Each exclusion is individually impossible for a lexicographic winner at any upper bill cap, so overlapping cuts pose no problem. Sol's unequal multiplicity counterexample {101,011,110} weighted by 2,1,1 raises loss from 5 to 6 on the cheaper move 101→011. All 167 tiny inferred rules checked on 401 grids, 164 equal-multiplicity applications.

Double and greedy recovered the 7112 transition independently, with 1 admissible local row mapping to one of 32. Its forward direction raises bill so the rule itself does not yield this cut. Results at the 12-variable limit follow.

|fixture|single and pair scopes tested|wide singles and pairs|large component pair incidences skipped|literal test allowance used|rules|strict cuts|
|---|---:|---:|---:|---:|---:|---:|
|double|534 + 121|441 + 441|9527|1890784|113|21 + 37|
|greedy|474 + 71|492 + 470|10983|709504|79|32 + 19|

Skipped incidences may overlap other scopes. Counts measure discoverable local certificates. Next determine whether adding these cuts reduces actual compiled circuit work at fixed distance, even if it reduces the candidate population exponentially.

Inputs windows635/fixed.log b2c38cfe42b7cb5e0ea035be3d9d79c2e09d16c9e4af16991f020539644d2c8f, seams636/scan.log 78106b97324039e1ca0c7219952da19c020a84d9499ff2875e311716863a26ca, paths646/fix.log e955a22add2bc3ce8c766cc41012f1602211d999731f96aa783690f4270b8136, rescue645/native.log 257c168a1a7806d175098cc37bf7cfaaf3b4fe780b4d826d40a25776bcb456bc. Git pairs and file counts, 16→0 joins last two.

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

Evidence 7307d4613e18e44206fc511fdda858b9a0a5b9ae59ee19a029198d0dc56e4c21.
