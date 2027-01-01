# A complete exchange law over every minimum distance

Private 5123e855cebe7a7e6ef1620980d2f3d2cb416c7768f5a1cc6bb36c396330103d. residual787 7d6f08800b53f72541528b8a68c0b1d87338d682b724a292c5794d3064b3ac2c. Direct runs preserved, bash "$E/replay.sh" from Slot.

For both constructed source inputs consider the change flags 1459 and 1464 of queue.rs. **Every 10 output has an 01 mate of equal minimum physical distance.** In reverse, an 01 output has a mate exactly when none of labels 1416, 1417, 1428, 1449 and 1450 change. No output is 00. The statement holds across all nonempty distance layers. Thus the frequency lower bound on unpaired fraction from residual787 is an equality.

## Derivation

Begin with the reduced exact change clauses in effect_spectrum. The two flags have distinct representatives with no other label aliases. Include every clause touching either, then expand transitively through hidden variables only. Stop on remaining visible variables. No outside clause mentions a variable internal to this closure. For a fixed visible boundary and target pattern minimize the internal additive cost. The outside minimum is the same independent summand for both patterns, including forced constants. Hence a verified equal local minimum and feasible replacement preserve the exact global minimum over *all* hidden alternatives. This is [variable elimination](https://ics.uci.edu/~dechter/publications/bucket-elimination.pdf) used to synthesize a directed substitution certificate. Sol emphasized costs and fixed offsets. A hidden bit equal to the first flag and charged 1 when active makes a logically reversible exchange fail at equal degree. A second control forces closure beyond one hop.

On each input the closure has 11 clauses, two hidden signs, five boundary signs and two target signs. The exhaustive local 128-entry table costs 14336 literal slots after discovery. Only the all-negative boundary admits 10, at internal cost one. The 01 assignment there has identical cost. The remaining boundaries admit 01 with no 10. Local 00 is always impossible. The rules apply even when outside variables themselves have complex coupled constraints. Unattainable boundaries do not create false witnesses because substitution starts with a real member.

At population N, counts u and v for the two labels, each direction of matched pairs has size N−v, fixed points u+v−N, and unmatched v−u by the table. At the 426 mode of double 10.4598% per matched side, 17.5307% fixed, 61.5497% unmatched. At the 409 mode of greedy 10.5076%, 17.5327% and 61.4522%. Rounded here, exact integers in logs. This explains the shared transition observed at optimal prices but makes no general claim about other data. Next mine the laws without preselecting labels and test which of them can remove dominated candidates without changing the electorate.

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

Evidence 8fb567b8bcb4ea9b7d01122f0506a09095be72c7d1d881624c339302a862385e.
