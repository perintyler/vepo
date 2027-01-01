# The exact number of lanes that replace full identification

Saved e834a50666ba34435ccfd0cf2e4f54222eb27c30a38e85c01499c6e62a633c46, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 535a1d67f0141394294cf9a2b9ef7d7bde00e43234f5fb36e7f57daee7c93e89. Fix d≥4 and a constant s≥d lanes in the F426–427 model. Write W(2k)=2^k, W(2k+1)=3·2^(k−1) for k≥1, W(1)=1. The one-batch pooled query complexity is Θ(n log n) for s<W(d) and Θ(n log log n) for s≥W(d). Both statements include randomized constant worst-instance success with a worst-case budget. Thus a sixth lane saves a factor Θ(log n/log log n) at d=5. At d=6 the threshold is eight.

## Coexistence graph

Color all nonempty bit strings shorter than d so leaves of every ordered full binary d-leaf tree have distinct colors. Two paths a,b can coexist exactly if incomparable, |a|+|b|−lcp(a,b)≤d and they are not the pair 0,1 when d>2. The union of proper prefixes is the required internal nodes. Filling the empty branches gives one more leaf than internal nodes. Any spare leaf can be expanded repeatedly. At even d all length-k words form a clique. At odd d take all words of length k+1 beginning with 0 and length k beginning with 1. Their minimum common prefixes within each side and length sums across sides give the clique of size W(d).

## Opposite palette construction

Include the empty path as a dummy root. At budget h=1 use color zero. To extend from h−1, take the existing palette ordered by earliest depth of use. Map child color c to c on the left, W(h)−1−c on the right. Give the root color zero. Reorder the whole palette by earliest depth of use before the next step. Inductively the number used through depth t is at most min(2^t,W(h)), since the root shares a child color and both child profiles double at most. Within either child the stronger invariant holds that all incomparable pairs with length sum minus common prefix ≤h differ, including both one-bit paths.

Across children take suffix lengths i,j with i+j≤h−2. For h=2k, if both ≤k−1 their combined initial segment lengths are ≤2^k. Otherwise the shorter is ≤k−2 and the longer palette uses at most W(2k−1)=3·2^(k−2) colors. For h=2k+1 one length is ≤k−1 and the other side uses at most 2^k colors. In all cases the two segments from opposite ends are disjoint. This proves the matching upper bound even with the extra edge. Sol lanes428's alternative XOR construction covers the deep even case but leaves shallow paths open. [Palette-alternating tree codes](https://drops.dagstuhl.de/storage/00lipics/lipics-vol169-ccc2020/LIPIcs.CCC.2020.11/LIPIcs.CCC.2020.11.pdf) also vary palettes with depth, with a different objective of cumulative path distance.

## Translation into one-batch costs

Recover occupied divergence levels by F426 disjunct tests on ceil(log2 n) positions with sparsity d−1. Use the palette on the resulting path. Below W take one full d-leaf witness tree per clique edge and a distinct site per leaf occurrence. As in F427 swap identical paths between trees, keeping one representative per clique vertex. Each required pair can now co-occur, yet each site keeps its complete divergence profile. The block is constant in n. F427's recursive dependent random choice embedding and independent random blocks give the logarithmic lower bound, matched by identifying all partner IDs.

For any fixed s and d≥4 the F426 Ramsey obstruction still costs Ω(n log log n). Use a homogeneous block of g groups with (d−2)g>s interior vertices. Pair one of the g smallest with one of the g largest in each group, then distribute the interiors arbitrarily among equal slots. Each interior pair can co-occur and the entire block transcript is fixed. Conditional failure probability on uniform block partitions is bounded below by a positive constant. Replace eight by dg in the Ramsey size and averaging steps, which remain n^o(1). This establishes the second lower bound. Neither theorem covers growing d or s.

## Evidence

Python3.13.12 -B offline.py reproduces first.txt. All ordered full trees through nine leaves, all candidate path pairs and explicit cliques checked. At d=9, 1430 trees produced exactly the predicted 7422 edges on 510 paths and a 24-color assignment. 525008 charged units including replay. Inference unknown. Next implement a bounded planner using implicit divergence pools and compare it with feedback.
