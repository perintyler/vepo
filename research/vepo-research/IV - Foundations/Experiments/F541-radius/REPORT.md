# The exact cost of a prediction error

Saved e8621a9f541c29985d0952be6771b0356eb395ee08373a4e24bcb7ddd7e7b9f3, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 09cf5b7b03c0cec0854bc3dcc8c018b5170a80e5a54a90d9e021ece7532bae5b.

On 3k indices a hazard is A_i=B_j=1 with i≥j. As in F539 require two batches and correctness on every input. Charge worst reads on all inputs within Hamming distance e of a pair of whole marked blocks (one among three per side). For every integer e≥0 the optimal deterministic cost is

    3k + min(k, ceil(k/3) + 2(e+1)).

Thus even though each individual prediction may fail, two more probes per unit of tolerated error preserve the savings until saturation. This is an exact absolute cost for Hamming balls around a family, related to the prediction-error approach of [Learning-Augmented Query Policies](https://arxiv.org/pdf/2011.07385).

## Lower

Assume price 3k+p with p<k. Write first counts A=(s,x,v), B=(u,y,t) by block. At zero flips the safe pairs from F539 force p≥s+t+max(x,y,k−x−y). If s,t≥e+1 we are done.

If s≤e, erase all s first-probed marks of A on patterns with A block 1. On (1,1) there is then no observed A mark. Every A must be purchased, since B at index one is marked or free. Hence u+y+t≤p. On (1,3) with the same erasure, all A above u are needed or purchased via an unknown B at or below u+1. Every B through 2k−x is needed or purchased via an unknown middle A at least that high. Also t B purchases in block three are separate. Thus 2k−u−x+t≤p. Combining both bounds gives 2p≥2k+y−x+2t. If t≤e, reversing and swapping sides gives 2p≥2k+x−y+2s, contradicting p<k. The two erasures occur on different inputs. Otherwise adding p≥s+t+x gives p≥ceil(2k/3)+t. For t≥e+1 this is at least the claimed minimum, by separating e+1≤floor(k/3) from larger values. The remaining case is symmetric.

## Upper

Use F533 when the minimum is k. Otherwise put c=ceil(k/3), g=e+1. Buy A suffixes of sizes (g,c,k) and B prefixes (k,c,g). As c≥g, every charged tape still gives at least one observed mark per side. Thus no free A in block one can matter, since a greater observed A dominates it. No free B in block three matters either. Stop if there is a known conflict.

If any B mark lies in block one, every remaining middle A is forced. All purchased middle A are zero and no further B matters. Querying k−c sites finishes. Likewise if A has a mark in block three. Otherwise only middle interactions remain. The F533 first batch on the middle has already been bought. Its second batch needs at most max(k−c,2(k−2c))=k−c sites. This proves the price. Always use the F539 relevance rule on arbitrary transcripts. The guarantee in fact holds whenever both sides expose any marks in the first batch.

Sol first included edges through vertices already forced zero, corrected this after challenge and subsequently recovered the same upper construction at radius one for k≥6. See review.md for the initial failure. No assumptions on which side prediction errors favor.

## Evidence

Python3.13.12 -B offline.py reproduces first.txt. Presummed 1296000 units inclusive. All tapes at distance at most one for k=1 through 22 and at most two for k=10,12. The first saving at radius one is k=8. Inference unknown. Next separate the geometry of forecast errors from the number of ways a prediction can fail.
