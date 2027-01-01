# All dense product schedules at once

Private 5123e855cebe7a7e6ef1620980d2f3d2cb416c7768f5a1cc6bb36c396330103d. forecast797 82f177ee8cbed78430399ca986430bf12c477191c39bfd00a7f20fd3bc1ec646. Direct runs archived, bash "$E/replay.sh". This is an unshared local theorem.

## Theorem

Let independent leaves have nonnegative coefficient vectors with full supports 0 through integer spans w_i after stripping shifts. Let W be their sum and d a requested degree. Evaluate every forward product by scanning every pair of positions, then differentiate coefficient d, scanning all splits once per requested node degree. Among all unshared binary product trees with these labelled leaves, repeatedly joining the two smallest spans minimizes the sum of forward and reverse trials, simultaneously for every d.

At a merge of spans a,b write s=a+b. Full cost is (a+1)(b+1). All degrees from max(0,d−(W−s)) through min(s,d) are requested, because the outside product also has full support. Reverse trials equal full cost minus, for each r in the list (d,W−d), the term

    T(s−r−1) − T(a−r−2) − T(b−r−2),

where T(x)=(x+1)(x+2)/2 on nonnegative integers and zero otherwise. These terms count the pairs strictly beyond either end by triangular inclusion-exclusion, reversing the rectangle at the lower end.

In twice full cost the product ab sums to a constant over the tree by counting each leaf pair at its lowest common ancestor. Each nonroot internal span s adds 2s. Combining parent and child triangle terms subtracts (s−d)₊+(s−(W−d))₊. Thus all tree-dependent cost reduces to

    Σ nonroot internal s [min(s,d) + min(s,W−d)].

For each k the k smallest internal spans can be performed first, breaking ties topologically. Any k-merge forest has total merge span equal to the weighted depth of its leaves. The two smallest leaves can be exchanged into deepest sibling positions in an optimal forest without increasing cost. Contract the siblings to a leaf of their summed weight, removing exactly this merge cost. Induction proves each prefix optimal for [Huffman](https://facultyweb.cs.wwu.edu/~wehrwes/courses/csci241_23s/lectures/L20/L20A.pdf), whose successive merged weights are nondecreasing. For the sorted m nonroot spans, their sum capped at t is the minimum over k of the k-prefix sum plus (m−k)t. Huffman minimizes each term, hence both capped sums. This uses a [majorization principle](https://arxiv.org/abs/1502.01216). The contribution here is reducing joint degree-scan accounting to those caps. Sol independently obtained the same expression using a third factor for the outside span.

## Checks and limits

Across all multisets of 2 through 7 spans from 0 to 4 and all target degrees, subset recursion checked 10016 instances covering 54190890 labelled nonplane trees with 66885 memo states and 1182300 split choices. Exact triangle formula compared against 2726739 index slots. No combined cost discrepancies. Reverse-only cost loses in 7448 instances, including spans (0,1,1) at 1 with 4 versus 3 trials. Gapped leaf supports {0,1}, {0,2}, {0,1,2,3} at 2 give combined scores 30,29,31 by first pair 12,13,23. Sharing also changes the model as ablate796 shows.

In 22/26 cases at least one isolated dense product of arity two or more was found. The largest selected in 8→0 case 7 has sixteen span-one leaves and spans 3 and 39. The (2n−3)!! labelled trees number 6332659870762850625. At isolated central degree 29 smallest-first costs 1061+281 trials, largest-first 1776+340. The tree count is a combinatorial universe, not the work of an established optimizer. Four cases have no such group. The selected d need not be the actual outside demand in the shared graph. Next optimize arbitrary gapped schedules by quotienting repeated support types and computing complement demand.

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

Evidence 1108de6995ab0121f88b62d9e3139a69ccaaf46bea57e7836a9bf367057270f6.
