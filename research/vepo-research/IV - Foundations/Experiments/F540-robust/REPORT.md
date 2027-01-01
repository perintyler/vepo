# An exact frontier for mistakes in predicting changes

Saved e8621a9f541c29985d0952be6771b0356eb395ee08373a4e24bcb7ddd7e7b9f3, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 628b96724e551f9b8e386dcd11e68f2c9f5a5ddc546bddc767e194c279f384ab.

F539, two deterministic batches on n=3k, flag A_i=B_j=1 with i≥j. Correct everywhere. Require worst cost on one marked block per side to be at most 3k+p. Denote optimal unrestricted worst cost under this constraint by R. At p=k we have R=4k. For feasible p<k put

    d=k−p, M=d+2, P=p−2, H=ceil((M+2)/3),
    G=max(ceil((M+4)/4), M−P+1).
    R = 4k + min(H,G).

Feasibility is M≤2P by F539. At maximal savings the price of robustness above the unrestricted optimum is 2k/9+O(1). Even saving just one on predicted inputs costs two on the worst input. This derives both absolute guarantees jointly for a predicted family in the spirit of [learning-augmented queries](https://arxiv.org/pdf/2011.07385).

## Three extremal replies

Fix first sets X,Y, using their names also for their sizes. Let Z be the total cost when first replies are all zero, under the optimal second batch of F539. Worst total is exactly max(Z,n+X,n+Y). Marking all purchased A and no B forces each matching B there and a zero on every other diagonal, costing at least n+X. Reverse for Y. For the converse, stop on a conflict. If the greatest observed A mark exceeds every unqueried A, no further A matters. Cost is at most n+X. Dually a B mark below all remaining B gives at most n+Y. Otherwise every unknown site forced by an observed mark is also adjacent to an unknown site on the opposite side. Every unforced site still needed likewise had a free edge on the zero path. Thus cost is at most Z. Sol independently reduced the inspection to pairs of extremal marks. This further collapses their maximum.

## Lower bound

Write first counts by block as A=(s,x,v), B=(u,y,t). Let h=R−4k. On safe pairs (1,2), (2,3), (1,3), F539 gives max(y,x,k−x−y)+s+t≤p.

First dispose of s=0. If u=k, (1,1) costs at least 4k, impossible. If u<k then on (1,3) all A above u are needed or purchased via an unqueried B at or below u+1. Also all B through 2k−x are needed or purchased via an unknown middle A at least that high. Count t too, giving 2k−u−x+t≤p. This forces u>0. On (1,1) every A is needed or purchased, since B at index one is either marked or free. Thus Y≤p. If v<k, Z≥6k−u−v by the free extremes, giving h≥d+1≥H. If v=k, h≥x≥2d by the displayed inequalities. Reverse for t=0.

Now s,t≥1, x+y≥M and x,y≤P. If u,v<k then Z≥6k−u−v, so h≥(k−u)+(k−v). Meanwhile n+X and n+Y give 2h≥x+y+2−(k−u)−(k−v). Add to get h≥H. If u=v=k, h≥1+max(x,y)≥H.

Suppose v=k and u<k. We have h≥x+1 and h≥y+1−(k−u). Also Z≥(3k−u)+(2k−x)+1, via free extremes as above plus a purchased B in block three. Thus h≥k−u−x+1, so 2h≥y−x+2. Combining gives 4h≥M+4 and h≥M−P+1. The mirror case is identical.

## Achievability

Probe suffixes of each A block and prefixes of each B block. Set s=t=1. If H≤G take h=H, x=floor(M/2), y=M−x and k−v=max(1,x+1−h). Otherwise take h=G, x=h−1, y=M−x and v=k. In both cases set k−u=max(1,y+1−h).

These are positive counts with x,y≤P and x+y=M≤k. In the balanced case the two deficits sum to at most h by M+2≤3h and the balanced split (h≥2). In the asymmetric case k−u≤h+x−1 by M+4≤4h, and x≤P follows from G<H and M≤2P. The first two robust bounds n+X,n+Y therefore fit. The all-zero costs equal the corresponding Z lower bounds, so they fit too. Predicted positives are witnessed immediately. On (1,2),(2,3),(1,3) the extreme probes resolve both boundaries and the three F539 bounds are attained. Their maximum is 3k+p. This proves the formula.

## Replay

Python3.13.12 -B offline.py reproduces first.txt. Presummed 1094020 inclusive units. All first masks through n=5 compared against Sol's extremal-pair maximum. All feasible frontier points for k through 80 tested for attainment. Inference unknown. Next test the fragility of the gain to even one wrong bit inside the predicted release.
