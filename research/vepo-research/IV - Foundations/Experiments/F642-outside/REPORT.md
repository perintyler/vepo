# When outside evidence first becomes available

Saved 2af64d6196312a3829ef1438d011618b5407687ef91fbfa43714d4664bd70cb7, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 4e02733f7076cd1aea4cd11b739586b50140ebd229e6970a6765e3b7ab76258c.

At r=k=2D+1≥5 the F641 comparison price still holds, with s=(k−1)/2 and B=1+k+...+k^s. F639 demonstrates the exception at k=3. The construction using well-separated roots from F641 gives the upper bound without exterior help, since its small-set proof used only the girth and distance conditions. Here we show that exterior witnesses do not improve the lower bound.

## A sharp local constraint

Let a set of k vertices support a tree T whose degree at each vertex v equals its graph degree minus k plus one. No member witnesses k outward edges. A witness w must be outside and adjacent to all k vertices. By Sol's argument every such w has degree at least 2k−2. Replace the endpoints of a tree edge by w, obtaining k−1 vertices. Each remaining tree member loses at most one tree neighbor, as the tree has no triangle, and gains w. Hence all still have too few external neighbors. Only w can witness, and it has k−2 neighbors inside. This bound is attained by joining any k-vertex tree to a clique on k−1 vertices. On the smaller cut side a clique vertex is universal, and a proper tree subset has a member adjacent to a missing tree vertex as well as the clique.

## Charging outside witnesses

Compute the directed messages of F640 on the original graph with cap k+1, with no degree truncation. The [fort](https://arxiv.org/abs/math/0311125) projection argument shows that one plus the sum of the smallest j+1 incoming messages at degree k+j must be at least k. Anything smaller requires an interior witness. Apply the F641 prices w_i, with w_s=1 and w_i=0 for i>s.

The vertex inequality of F641 still holds for j=0, since all incoming messages are at least k−1. It holds for j=2 because three unit inputs would give a forbidden size four. At j=1 the two smallest must sum to at least 2s. A failure of the price inequality therefore requires at least two inputs equal to s and no smaller inputs. Its excess above the allowance of one is at most k, since each such message has price one. Joining two minimal branch witnesses of cost s at this vertex gives a tree of size k. The projection is injective, else its image would be a smaller forbidden set. Each tree degree is exactly the required internal threshold.

Charge this excess to one external witness w across the edge from the failing vertex. By the local constraint w has j≥k−2≥3. Each incidence can carry at most one charge. The incoming message there comes from a degree k+1 vertex, hence is at least two. Its price plus charge is bounded by w_2+k≤w_1 as w_1=1+k w_2 and w_2≥1. The F641 high-degree argument already allowed price w_1 on every incidence. Thus all excesses fit, and summation gives the unchanged average degree lower bound k+1−1/B.

Python3.13.12 -B -P offline.py. Verified all nontrivial cuts of the 125 labeled five-vertex trees joined to four universal witnesses. For k=5,7,9 and 0≤j≤4, grouped price checks confirmed the only potential deficits occur at the indicated j=1 types and higher-degree slack covers every admissible charge. 1471974 inclusive units. Inference unknown. Next test how widely exterior repairs can propagate beyond this first threshold.
