# The algebra of first-fit retention

The Director's 129-directory control on 3a2f5a3cdc0ab8059ba497a56c207538a01c665ae699200c4183e4af7a9b2d0d showed the same healthy walks can leave opposite endpoints readable. Our own saved Delta 13913b00c2c9492037253187c1b8052daef1c332a374f0800da8b74766980f1c contains crates/vepo-direct/src/source.rs digest 1f31e3953cd72adf356fe6f6cbffd71b2f033748c3031e11182e4f75e3f3dad1. It limits descendant retention to 128 entries and 4 MiB, charging tree.data.capacity() on each successful miss. Capacity on repeated loads is not established to be constant. These theorems separate two models.

## Constant charge

IDs have fixed nonnegative integer charges. A cache holds at most K≥1 distinct IDs totaling at most B bytes. An absent ID touched successfully is inserted iff it fits both bounds. No eviction. Arbitrary fresh IDs of all charges are available. Observe final resident sets after a history from every feasible seed. This exactly preserves future hit and miss behavior, including future unavailability from an external schedule, if each key can be probed. We do not observe errors or work in the history itself. Actual tree paths can constrain the seeds and possible probes.

First remove all occurrences after the first of each ID. Either it entered or resources have only decreased since it failed. This is a quotient of the [free left regular band](https://arxiv.org/abs/2206.11406), with product given by concatenation and removal of duplicates. There is a further complete reduction.

For x of charge w let S be all earlier distinct IDs of charge ≤w, with sum p. Keep x exactly when

1. |S|<K and p+w≤B.
2. If |S|=K−1 then every earlier heavier charge exceeds B−p.

For necessity consider any run in which x actually inserts. Every member of S is already present since it could have fit when touched. In the last-slot case only S can be present, so any earlier heavier ID costing at most B−p would have been admitted too. Conversely preload S and, if |S|<K−1, add K−1−|S| unrelated IDs totaling B−p−w, allowing zeros. This leaves one slot and excludes all earlier heavier IDs. In the last-slot case preload S alone. The prefix is inert and x enters. This also shows why checking only S can fail. At K=2, B=6 and charges 4,1,2, the last touch never inserts.

Every erased step is inert for every seed. Retained steps stay live after deletion by the same witnesses. At the first difference of reduced words choose the witness for the heavier divergent ID. Neither differing ID has appeared in the shared prefix or as filler. Both fit, and each takes the last slot, distinguishing the two words. A strict prefix is distinguished by the next ID's witness. Thus this is a **unique shortest representative**, and composing summaries and reducing again is associative. If only positive charges are available and there are spare slots, use one filler for any positive residual B−p−w. If zero use none. The lighter divergent touch now spends enough bytes to block the heavier. The result still holds.

## Size and computation

Keep only the K cheapest prior distinct IDs. An ID forgotten earlier is already blocked by K others of no greater charge. For any new candidate with fewer than K cheaper-or-equal predecessors, the retained list contains all of them. In the last-slot test it also contains the minimum heavier predecessor if one exists. Thus a streaming reducer needs O(K) words excluding output, with O(log(K+1)) work per touch using a dictionary and augmented balanced order tree with subtree counts and sums. stream.py uses a flat O(K) list.

For charges including zero the longest normal word has length exactly

    Σ_{i=t+1..B} floor(B/i) + (t+1)(K−1) + [K divides B],   t=floor(B/K).

Above t the per-charge bound follows by bytes. Each lower charge can appear at most K times. If a Kth equal charge occurs no larger charge can occur later. Two light groups cannot both reach K because the earlier larger charge is ≤t and fits B−(K−1)i for the later smaller i. If B has nonzero remainder, a Kth light occurrence even forces the absence of charge t+1, consuming its possible bonus. Descending groups at the stated heavy multiplicities and K−1 for each light charge, with one extra at t when divisible, are all live. For positive-only charges remove K−1 when B>0, and use zero for B=0. Sol retain_review independently checked this proof and the witnesses.

At the native limits the abstract maxima are 22,755,580 including zero and 22,755,453 without zero. Far larger than 128. This is a bound with unrestricted abstract charge values and IDs. For identical charges that never hit the byte cap, only the first K distinct items survive in order. From a cold start their set alone suffices. Varying the initial cache reveals the order.

## Variable charges

Suppose a legal preload leaves one slot and c bytes. Each ID in the alphabet can independently cost ≤c or >c at each miss. Couple alternatives by the same per-ID charge stream indexed by miss number. Require the same final residents for every stream and seed. Now **different words always differ**. Set every miss in their common prefix too large. Let each divergent ID fit on its own next attempt. They take opposite last slots. If one word ends first the other can insert. This is already a free monoid on the affected alphabet. One extra retry can matter. The result needs neither data mutation nor intermediate error observations. No claim that the native allocator supplies arbitrary streams.

## Evidence

Git d6036f206787580a4b0f6d8548b43e1579589ecf, clean 2bb27f6. Run python3.13 -B retain.py and python3.13 -B stream.py here and compare tiny.txt and stream.txt. 15,600 words over three named IDs across small capacities and charge assignments. 318,624 seeded situations, including all exterior filler counts and totals up to permutation, grouped into 7,746 per-instance classes. No discrepancies. Extremal constructions for K=1..7 and B=0..32 and equal-charge 129-endpoint model. Streaming vs direct and split composition on 2,000 seeded words reduced 299,959 touches to 34,221 abstract representatives. Dynamic witnesses separated all 1,953 unordered pairs through length five over two symbols. No native trace calls eliminated or timed. Next determine the intermediate quotient with bounded ranges of admissible charges or fixed fresh-charge laws, and how to preserve the actual availability observer when reordering independent paths.

Evidence manifest SHA-256 738edaa2eb325bc9a132095d44528ab1f552c1c5bab8a81b4141c9b3c4ae3171.
