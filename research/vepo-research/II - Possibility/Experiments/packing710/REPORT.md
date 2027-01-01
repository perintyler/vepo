# Optimal packing for a restricted synthesis template on real source

Private 947a63d5516d31927df996e07031ff4fdfc8ec8f5a0798a8a888636d82a00960. On the 16→0 problem the maximum number of independently orientable pairs under the context709 template is exactly **55**. This is a maximum for that template. It is not a bound on all possible source repairs, independent effects or source models. The winning B input has 63331869759897600 potentially efficient visible effects by the full weighted symbolic solve, including effects outside the template.

## Upper and lower certificates

Start from the 459 candidates of context709 61bd7c6080555b959d2e6090817a7092e39f1bbc6b83a49e0bdb9b39ec20e77b. Neither gate nor caller coordinates are allowed in a pair. Each pair is supported by a grounding row violated at x, and its two signed literals are opposite to their truth at x. Each member has an occurrence with a true guard. Require disjoint coordinates and universal F when choosing either member to flip in each pair. This means a fixed true literal or a pair covering the row under either orientation. Form710 encodes the full condition and B without a size requirement.

First remove candidates by unit contradiction in the old B or a necessary oriented endpoint F. Run packed independent unit closures in the joint CNF for each remaining selector. A contradiction forbids the selector. A derived negative selector excludes the pair. This gives 225 surviving vertices with 2227 edges. Together with the 141 singleton refutations every edge was checked by paired unit assumptions. The first independent set relaxation has maximum 56. Checking the remaining 22973 pairs against the joint CNF adds 155 edges, lowering the bound to 55. The graph optimizer takes any vertex with clique neighborhood because one such vertex can replace the sole chosen neighbor. Otherwise branch on including or excluding a vertex. The 193 memo states yield an independent set of size 55. Sol's negative ternary clause shows the gap possible even with exact pair conflicts. Here the 55 selected can be extended to a full Boolean model with 5633934 scan charges. Original source checks validate the matching construction. This combines [conflict graphs and propagations](https://www.cs.toronto.edu/~fbacchus/Papers/DB_CP2011.pdf) with universal endpoint constraints.

## Effects are a separate question

Degree greedy reached 50 pairs with all separation checks. Trying the first maximum reached 54 with 51 checks. Double propagation plus retest used 29026432 word-literal charges. The final 55-pair packing passes 54 separation checks, giving an independent bound of at least 2^54 distinct potentially efficient effects. The unproved separation for 1526 and 1527 is deliberately excluded. Symbol707 on the full antichain obtains the count above from 102 states and 46830 scans, then 13228 created and 740 reachable decision nodes in 27900 diagram operation calls. The minimum physical fee is 53. Rank inversions succeeded at zero, middle and last. These possibilities are a union under positive independent fees. Numeric Pareto counts at a single pricing still require evaluation.

All 270 exhaustive small graph comparisons matched. Replay bash "$E/replay.sh" from the Slot with E here. No external solver used. Next attach exact path and occurrence prices, index a selected tie and validate an actual full source repair.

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

Evidence 1ba333a1ffa2b5d79b15a3491b733d9b09a752d842fa691473f1b5db5d200370.
