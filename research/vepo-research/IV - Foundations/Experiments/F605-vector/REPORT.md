# Exact two-wave capacity for a shared vector of comparisons

Saved e75a4cc97bf289e8d9104cdfe6cc6953f8573699d267272d3e2b585f2bc55397, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 2b1bf780cb87123809cec822c66d60f1f7baf34142b6af4c8fcdd430caa0f8ca.

There are h≥1 labeled observations. Each changes once among n ordered transitions, independently in the sense of unrestricted input combinations. A comparison of any two snapshots returns the vector of h difference bits. Allow a≥1 comparisons in parallel then b≥1 conditional on all first answers. There are no span limits. This joins F604 to [ordered search with rounds](https://arxiv.org/abs/2012.00738) through a shared vector oracle.

Let k=min(n,2a), s₁≥...≥s_k balanced positive integers summing to n. Exact localization of all changes is possible iff

    s₁ ≤ 2b   and   sum_{i≤min(h,k)} (s_i−1) ≤ 2b.

The same holds for arbitrarily many labels promised to occupy at most h different transitions. The upper algorithm uses just that promise. For necessity, duplicate representatives in fixed known groups to reduce the unrestricted h-label problem to the promised one.

Join the last and first transitions around a circle. A comparison changes its membership bit across at most two circular boundaries. Thus the first wave gives at most k constant-answer arcs, counting even repeated answers as separate arcs. Any one arc must fit in 2b second answers for a label there. Choose up to h arcs with largest internal boundary counts and put a label in each. Every such internal boundary must be cut in wave two, since moving the matching label across it alone must be distinguished. The costs padded with zeros to length k sum to at least n−k, and balancing minimizes the sum of any fixed number of largest costs. This proves necessity even when first answers interleave. Sol independently handled the extreme runs by charging an external endpoint.

For sufficiency, if either wave can distinguish n positions alone use a truncated 2a or 2b pattern layout. Otherwise form 2a balanced consecutive arcs and pair opposite starting boundaries in circular order. The intervals between each pair of ordered endpoints are legal snapshot comparisons. Any nonempty proper consecutive segment of the endpoints contains just one endpoint of some pair, since the shorter of that segment and its complement cannot contain an opposite pair. Hence the arc signatures are distinct. In wave two include every internal boundary of an occupied arc, pad to 2b distinct circular boundaries, and again pair opposite endpoints. Between any two different positions within an occupied arc the segment of endpoints traversed internally is nonempty and has at most 2b−1 elements. Every label is therefore resolved. This can exploit both endpoints of a single comparison in different cohorts.

For a=b=3 and h from one to six, capacities are 36,24,18,14,13,12. The last value persists. Python3.13.12 -B offline.py compares the formula against brute force panels at n=2..6 and a,b=1,2 using all circular boundary pairs and all occupancy subsets. It also verifies explicit nontrivial two-wave constructions through n=11 and a,b≤3. 359402 comparison units inclusive. Inference unknown. Next characterize whether tracking only the sizes and occupancy of arcs suffices at greater depth.
