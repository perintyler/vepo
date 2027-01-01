# The price of refusing to trust a predictor

Saved e8621a9f541c29985d0952be6771b0356eb395ee08373a4e24bcb7ddd7e7b9f3, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 5eeca00bb2da12e12f23fb768de8ea5d0b4f6836a6eadc905333327d6d037e55.

On indices 1 through 3k, decide whether A_i=B_j=1 somewhere with i≥j. We predict one whole marked block among three consecutive equal blocks per side, possibly different blocks. Two committed batches must answer correctly on every input. Minimize the worst number of individual bits read on predicted inputs. The exact deterministic optimum is

    min(4k, 3k+ceil(k/3)+2).

This is an absolute cost for a predicted family. [Learning-Augmented Query Policies](https://arxiv.org/pdf/2011.07385) studies competitive guarantees for other uncertainty problems with value predictions. Here the shape of the predicted support matters even with unrestricted cost on prediction failures. Trusting that shape costs three in F538, and the unrestricted worst-case two-batch optimum is 4k in F533.

## Proof

Once the first batch returns, stop if two marked sites already conflict. Otherwise all unknown neighbors of observed marks are forced. Each alone could change the result, with all other free bits zero. Remove those forced positions and all purchased positions. In the remaining graph both endpoints of every edge are relevant, by setting just the partner to one. The forced and relevant queries suffice too, since any marked forced site causes conflict. Every such probe must go in the last batch irrespective of what the prediction says.

Let s,x count first A probes in blocks 1,2, and y,t first B probes in 2,3. On the safe input with A block 1 and B block 2 marked, all A above k and B up to k must be checked by sensitivity, costing at least 3k+s+t+y. Similarly the safe pair (2,3) costs at least 3k+s+t+x. On (1,3), every untouched middle diagonal pair needs both endpoints as neither is forced. Every diagonal requires at least one zero, and the s+t extra probes are ones. Thus the cost is at least 3k+s+t+k−x−y. If s,t≥1 take the maximum.

Suppose s=0. If all B in block 1 are queried, (1,1) still has no acquired A mark and all A have become forced or already bought. This costs at least 4k. Otherwise on (1,3) some unknown B in block 1 is unforced. Thus every A from k up must be probed, as each is purchased, forced or adjacent to that free B. Also every B through 2k−x must be probed, by a free A at least that high among the last x+1 positions through 2k. Hence at least 4k+1−x+t reads. Averaging with (2,3) gives 3k+ceil((k+1)/2)+t after rounding, sufficient when t≥1. Reverse the order and swap sides for the other case. If s=t=0 and neither opposing block is fully bought, the two free extremes give at least 4k+2. Sol independently supplied this endpoint argument.

For k≤4 use F533 at 4k. Otherwise query A at k,3k and B at 1,2k+1, plus the last c A and first c B of the middle block for c=ceil(k/3). Every predicted conflict is immediate. On the safe pairs (1,2),(2,3),(1,3) the last-batch rule above costs in total respectively 3k+2+c, 3k+2+c, 4k+2−2c. This proves equality. The k=3 fixture of F538 has no worst-case gain under this contract.

## Replay

Python3.13.12 -B offline.py reproduces first.txt, 961536 presummed units inclusive. Enumerate all first batches for k=1,2, check every partial first transcript for k=1 by independent sensitivity over all completions, and test the construction on the nine patterns through k=64. Inference unknown. Next ask how much unrestricted worst-case overhead these savings require.
