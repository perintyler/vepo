# The cost of resolving only action-changing differences

Saved e75a4cc97bf289e8d9104cdfe6cc6953f8573699d267272d3e2b585f2bc55397, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence ab307e078c271312a11adefb8f2c40c76b2315c4307554016f9fe2d73cce356c.

Let D be arbitrary pairs of transition positions whose distinction still matters. Delete all pairs already distinguished. Extra distinctions are permitted. The simultaneous [test cover](https://users.dimi.uniud.it/~giuseppe.lancia/psdir/TestCover.pdf) cost using unrestricted interval comparisons is exactly

    ceil(τ/2) = ceil(W/2),

where τ is the minimum number of gaps hitting both directed arcs between the ends of every demanded pair and W is its fractional relaxation. W/2 is also the fractional minimum test cost. This combines [circular piercing](https://www.ee.bgu.ac.il/~segal/shoot.pdf) with opposite endpoints from F605. It works for arbitrary prior evidence if representable by deleted pairs.

Each separating test has one endpoint in each arc, giving the lower bounds. Conversely pair opposite hitting points as in F606, duplicating one if odd. Both directions for each demanded pair meet this list, so some test separates the pair. For fractional gap masses of total W≥2 represent gaps by consecutive intervals of their masses on a circle of circumference W. A uniformly random antipodal pair splits the arcs with probability 2 min(z,W−z)/W where z is one arc's mass. Weight this distribution by W/2. Since both masses are at least one, every demand is covered. Constant tests may be dropped. Empty demands cost zero.

For integrality write x_i for cumulative mass by position i in increasing order with x₀=0. Impose nondecreasing order including wrap of width W, and for each i<j in D impose 1≤x_j−x_i≤W−1. These are longest-path constraints. Use weight zero on consecutive forward steps and −W on wrap. Add weight one on each forward demand and 1−W on its reverse. Feasibility is equivalent to every directed cycle having nonpositive weight by summation and longest simple path potentials. Thus W at optimum equals the maximum ratio of demand-edge count to backward-step count on a simple cycle. Rounding W up preserves feasibility and gives integer longest-path potentials, so τ=ceil(W). At five positions demanding all distance-two pairs gives W=5/2 by uniform half-masses and summing the short-arc constraints. This is the sole noninteger case through five positions by enumeration.

Sol supplied a diminishing-returns counterexample from four disjoint adjacent pairs. In fact take one center demanding distinction from each of s leaves. Singleton leaf observations are available. Every proper subset of these s observations saves zero tests because a singleton center still suffices and one demand remains. All together save one. Even fractional savings can require the whole team. A rule ignoring investigations of zero individual value can miss all benefit. This is about the residual optimum, distinct from the submodular count of pairs already covered.

Python3.13.12 -B offline.py compares unrestricted test optimization, integer gap covers and cycle ratios for all 1098 simple demand graphs on two through five ordered positions. 382668 inclusive units. Inference unknown. Next establish what changes when investigators may fail and repeated tests share a snapshot.
