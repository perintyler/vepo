# Exact schedules by support multiplicity

Private 5123e855cebe7a7e6ef1620980d2f3d2cb416c7768f5a1cc6bb36c396330103d. trees798 82f70ab8db25fcd2c133b21814415c1071e7d6a619e60fcf7633c0edfacf5760. Direct runs, bash "$E/replay.sh".

In a binary unshared product with nonnegative coefficients charge full rectangular forward scans and forecast797 reverse degree scans. Group leaves by identical support including holes. A submultiset has one Minkowski support regardless of its internal tree. Its exact demand is that support intersected with root requests minus the support of the complementary submultiset, by independence. Thus only the type count vector is needed as a state, even for multiple root requests. Minimize over unordered proper splits the two child optima plus local scans. For multiplicity multiply child counts by the product of binomial choices for assigning distinct labels to the left counts and halve this assignment factor for identical child vectors. Sum at equal optimum. Sol confirmed the division rule. Type multiplicities m_i yield ∏(m_i+1) states and at most ∏((m_i+1)(m_i+2)/2) split visits. Distinct supports can still make this exponential. The fundamental rival is [Huffman merging](https://facultyweb.cs.wwu.edu/~wehrwes/courses/csci241_23s/lectures/L20/L20A.pdf).

The explicit oracle matched optimum and multiplicity across 21383 labelled trees on 100 random small fixtures and the three-leaf counterexample. In each real case largest group and largest gapped group happened to coincide. Count only one copy, at the central reachable degree and all degrees. Only 7 of 26 groups completed both queries. Eleven exceeded the type-state precheck and eight the offer precheck. All 14 solved queries beat span-first greedy, with 40529 combined split slots instead of 40997 total. For 96→80 case 5, 67 labelled leaves give a 112-digit tree count. 2700 states suffice, central target 4519 vs 4637 trials. DP overhead is substantial relative to the single planned calculation. Treat these as isolated kernels, not whole graph improvements.

Every panel maximum consists of dense positive spans, zero spans, and 3 to 21 exceptional factors. Every exception has support {0,2}, except one {0,1,3} in greedy. Next exploit the fact that appending any such support to a positive dense range restores contiguity. Can we optimize over partitions of exceptional factors while eliminating all ordinary factors analytically?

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

Evidence 90b79df11d4de543ca43e448f793e52f7ede5277662a19326933438dc085a93c.
