# Sharp bound on the number of efficient edit bills

Private a496f9b52fa63acc5c1abb4997939b22a556b36812d6ad7092e675a18afb46c1. bytes824 78e079a0724006c761af5b3a4ffd578f0c0b3b10108ebf5db8a43ade2702ba05. Direct serial runs. Replay bash "$E/replay.sh" from Slot. Retained a failed missing-import harness and its repair.

Fix minimum physical distance d. Minimize changed occurrences k and labelled bytes b. Let the two lexicographic endpoints be (k0,b0) and (kB,bB) with k and b primary respectively. Standard [biobjective optimization](https://coral.ise.lehigh.edu/~ted/files/papers/BICRIT2.pdf) gives an integer box with W=kB−k0, S=b0−bB. Each distinct nondominated point has unique k and b, giving at most 1+min(W,S) pairs. Find the second endpoint and reverse tie extreme with signed secondary charges of ±1 per occurrence and byte multiplier one above label count. Check the untied objective separately.

Sol gives a sharp example with totals T(i)=m²+m+1−i² at sizes i+1 for i=0..m. Here is a physical realization using only 2m+1 labels. Take m+1 initially false independent switches, no constraints. Label each i individually at positive charge T(i)−i. For j=1..m observe the conjunction of negated switches j through m at unit cost. The individual labels distinguish every physical input. At d=1 precisely one switch i changes, changing its label and i conjunctions. All pairs are efficient. Interior bills exceed the endpoint chord by i(m−i), excluding every one from positive weighted sums. Linear label count, quadratic total term length. Also test constant T giving varying k on a byte tie. Verified native endpoints through m=16 and direct enumeration through m=7. 402 tiny grids pass.

Of 26 modal cases, 22 have positive W, four zero. The sum of pair bounds is 260. Maximum W=34 on 16→0 case 5. The rival of negligible width elsewhere fares poorly. No observed byte minima have variable k. Double d426 goes from (419,34241) to (431,32797) with 12 byte-minimal edits. Greedy d409 goes from (402,33956) to (416,32229) with 18. Both minimizing witnesses checked directly at 87 paths. 11138786 block charges per price across cases, three passes beyond the preceding endpoints, no speed claim. Next exploit the global box to trim exact local Pareto sets without losing unsupported points or multiplicities.Inputs windows635/fixed.log b2c38cfe42b7cb5e0ea035be3d9d79c2e09d16c9e4af16991f020539644d2c8f, seams636/scan.log 78106b97324039e1ca0c7219952da19c020a84d9499ff2875e311716863a26ca, paths646/fix.log e955a22add2bc3ce8c766cc41012f1602211d999731f96aa783690f4270b8136, rescue645/native.log 257c168a1a7806d175098cc37bf7cfaaf3b4fe780b4d826d40a25776bcb456bc. Git pairs and file counts, 16→0 joins last two.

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

Evidence 18b4c4269243dd26c0a0ff479cd5b31b7fac73f46a718aa6ddac9afa35e7b537.
