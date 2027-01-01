# Estimating a monotone outcome from a row missing one bit, locally

Saved 844511ba1d54bac9ff7a8d0b429b670d27a3e901d0be2c5b864731f31c9a98cb, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence eb8d40d2cfab8ac286a62698b52a2f79cce019ed0c4c66b4cb8aedec5c2e92a0.

Let g be a known monotone Boolean rule on m≥1 bits. A history erases one uniform location among those bits and one additional ignored location. The complete row can have any distribution. F319 used a flow on a cube of size 2^m. The following randomized estimator has conditional mean g(x) given each full row x, conditional second moment ≤104, and O(√m) expected calls to g on hypothetical inputs. The oracle evaluates the rule from hypothetical outcomes. This requires no additional physical checks. The result is per target and per row. It does not eliminate the mask search in F320. Compare [local solution of linear systems by random walks](https://devavrat.mit.edu/wp-content/uploads/2017/11/Solving-Systems-of-Linear-Equations-Locally-and-Asynchronously.pdf). Here the field is chosen to keep the estimated divergence bounded in second moment under the observation law, and the local sampler avoids enumerating even a single transition row.

## Construction

Set s=ceil(√m), B=5s, σ(x)=(−1)^|x| and ψ(x)=clip((2|x|−m)/s,0,1). Use divergence as total signed outflow. For neighboring cube vertices define

    F(x,y)=σ(x)(g(x)+g(y))/2,
    H(low,high)=(g(low)+g(high)−ψ(low)−ψ(high))/2,

extending H antisymmetrically. Orient H along its positive current, writing O,I for total outgoing and incoming magnitude at a vertex. With c(x) the number of neighbors differing in g, the outstanding demand after F is

    d=(m+1)σg−div F = σ [g+(2g−1)c/2].

Add an outward drain B at each vertex. Direct counting of edges increasing and decreasing Hamming weight, using monotonicity, gives

    Q = B+O−I = q+c/2,
    q = B+(m−2|x|)(g−ψ)−(1/2)Σ_neighbors |ψ(x)−ψ(y)|.

The second term is ≥−s by clipping. The half sum is ≤m/s≤s. Thus 3s≤q≤B+m. Only weight and g(x) are needed for q, since ψ has only two possible neighboring levels.

At x use the following alternatives with probabilities proportional to their indicated weights totaling B+O. All returns are in [−1,1].

* Weight q returns σg/q.
* Each crossing edge (g changes) has weight 1/2 returning σ(2g−1).
* Each positive incoming current has its own weight and moves upstream to its tail to repeat.

To sample without scanning edges, propose the three groups at weights B+m, m/2 and m. Accept the first with probability q/(B+m), or draw a uniform incident edge in the latter groups and accept respectively on crossing or with probability equal to the incoming magnitude. Rejections stay in place. Each proposal takes at most a constant number of oracle calls, and the probability of immediate return is at least 3s/(B+5m/2), even conditional on all past moves. This gives the stated expectation and a geometric tail. The exact sampler needs only rational branching. A hard cap must signal failure instead of treating an incomplete walk as zero.

Let u(x) be the expected returned value. First-step conditioning gives

    (B+O(x))u(x) − Σ_(y→x) H(y,x)u(y) = d(x).

Thus multiplying every positive current and drain by the value u at its tail supplies exactly the missing divergence. Sol walk321 verified the sign convention, divergence, absorption and bounds for the upstream construction.

## What to compute on an observed row

If the ignored location was erased, x is known. Return σ(x)B times one walk from x. Otherwise the observed coordinate values identify a cube edge (x,y). Pick either endpoint as x and return

    σ(x) [F(x,y)+H(x,y) times a walk from the positive current tail].

Skip zero-current walks. Reversing the endpoint convention negates both signed fields and the parity. The conditional mean over all m+1 erasures and internal randomization is g(x) by adding the expected outgoing contributions. Ordinary-edge outputs have magnitude ≤2 and the drain ≤5s, giving second moment ≤(4m+25s²)/(m+1)≤104. Subtracting two such estimates covers certainty loss on a proposed batch as in F319–320. Query count is distinct from arithmetic cost on m-bit masks.

## Verification

Python3.13 -B offline.py reproduces first.txt. All 197 monotone tables in dimensions 1 through 4. Solved the walk expectations by exact rationals and checked edge consistency, demand and mean at every vertex plus the proposal-weight identities. 89540 units on first run, reserve one replay within 1600000. Inference unknown. Next implement the random transitions and audit them independently of the linear solve.
