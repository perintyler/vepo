# Feedback pays the action penalty primarily in the first round

Saved 66b4bcda957573143e99c7c797dc681fef42260ab61777100a2c73c9a967da24, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence de7c3811e7abb39e36db76d0c2cdd71f667b8227ff84790250cd651969219859. F409 assumptions, R fixed positive rounds with a common worker cap q. For guaranteed identification the least q satisfies

    q = Θ_R(max(r, (r log N/log(er))^(1/R))),    r=N/S.

When r→∞ and r^(R−1) log r=o(log N), the sharp asymptotic is q∼(r log N/(2 log r))^(1/R). These statements count only workers, allowing adaptive menu design between rounds. This combines the [bounded separating system](https://www.sciencedirect.com/science/article/pii/S0166218X19304974) resource with the F400 feedback mechanism.

## Lower bound

The all-zero path requires RqS≥N−1. With uniform hidden index, F409 bounds first-round information by q(2 log r+O(1))/r. For later rounds use F400's conditional entropy recurrence. If D is information so far then D_next≤(1+q)D+Kq for an absolute constant K. Guaranteed decoding requires final D=log N. Using q=Ω_R(r) in the additive terms yields the stated order lower bound. In the sharp regime the implied q/r diverges. The later additive terms are then negligible, giving the factor two. Equivalently follow a largest compatible class at each stage. Sol round410 independently gave the sharp bound and a constant-weight construction.

## Explicit matching construction

Use k=floor(q/d) first-round groups of d=max(2,ceil r) workers and label range 1..b=floor r as in F409. Use full cycles of the word set of size (db)^k followed by a partial cycle in cyclic-orbit order. Each worker has at most ceil(N/d) active candidates, and the largest class has size ceil(N/(db)^k). If q≥d this is ≤S. This is the only round that needs to encode information in which worker activates.

For each remaining class of size m use q digits in base floor(N/m)+1, spreading candidates as evenly as possible. Every worker obeys both constraints. Unless already finished the log reduction x=log(N/m) evolves by x_next≥(1+q)x−log 2. Initially, unless finished, x≥k log(db)−log 2. Taking q a sufficiently large constant times the stated maximum proves the order upper bound by iteration. In the sharp regime at any fixed relative surplus over the predicted q, k∼q/r and log(db)∼2 log r. The rounding terms are negligible and the final reduction would exceed log N if identification were still incomplete, proving the sharp result.

## Checks

Python3.13.12 -B offline.py reproduces first.txt. Explicit balanced assignments at every cap through N=25, R=1,2,3. Larger tests use the class-size recurrence with capped powers for catalogs through 2^16384. At that largest size construction widths divided by the asymptotic estimates are approximately 1.001,1.041,1.076 on the chosen sparsity sequences. 273116 units with replay. Inference unknown. Next build a policy generator with an explicit tradeoff between per-worker actions, feedback depth and useful concurrency.
