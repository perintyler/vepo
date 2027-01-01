# Certify a fixed plan under partial independence

Use `joint.py` with the parent vector of an [ancestry plan](ANCESTRY.md). It bounds the chance that every terminal check fails. Each edge has a common rational survival probability. Under the reference distribution edges survive independently, and a hit requires every edge on the path. The actual distribution must agree with the reference on every joint law of up to `order` terminal hit indicators. Higher dependence is unrestricted.

Run from `research/foundations` with Python 3.13.

```python
from fractions import Fraction
from joint import certify, verify

parents = (0, 0, 1, 1, 2)
survival = Fraction(5, 8)
rows = certify(parents, survival, 2)
upper = verify(parents, survival, 2, rows)
assert upper == Fraction(1521, 4096)
```

Entry i−1 is the parent of node i. Node 0 is the free root. All parents precede their children and all leaves have equal depth. A trusted caller can use `ancestry.plan(...).parents` before launching `ancestry.run` with identical arguments. Bind extensions to the planned parents and immutable revision IDs as in that runner. Certainty about the identity of saved inputs does not establish a probability law. For example, reuse of a common generator or checker could violate the assumed joint laws. Use an independently justified model, chosen before observing outcomes.

## What is proved

For n leaves, row i in increasing leaf ID order gives a rational score g_i(c) at every possible positive number c of hits. For each c the verifier sorts the scores and checks that the c largest sum to at most one. Thus for any hit vector X of total K, the sum of scores over hits is at most the indicator of some hit. The empty sum is zero.

Finite differences check that each row is a polynomial in c of degree less than the order. Consequently the total score is a polynomial of degree at most the order in X, so its expectation is preserved. The verifier computes that expectation under the reference law. For each required hit separately it convolves count histograms up the tree. Failure of an edge on the required path contributes zero mass. Failure elsewhere moves the entire corresponding subtree mass to count zero. All histograms use integer numerators. The returned bound is one minus the expected score, capped at one.

The search first uses a shared score (1−P(c))/c, where P is the product of (1−c/r) over roots r paired at consecutive positive integers, with the last root n for odd order. Then P(0)=1 and P is nonnegative on the count grid. The search changes a polynomial along a Lagrange basis direction, keeping all but one of its chosen tight constraints fixed. It moves until a fresh constraint binds. For an individual leaf the cap at c is one minus the c−1 largest other scores. Each accepted move preserves feasibility and weakly improves the objective. A sweep may skip rows or stop early. Always call `verify` to check the proof. Search does not guarantee a globally optimal certificate. Different scores at different leaves can capture information lost by a total count bound. In the example the best common score gives 1546/4096.

This follows the discrete moment and event union methods of [Prékopa](https://www.sciencedirect.com/science/article/pii/0166218X9090068N), [Prékopa and Gao](https://www.sciencedirect.com/science/article/pii/S0166218X04001386) and [Yang, Alajaji and Takahara](https://arxiv.org/abs/1401.5543). The verifier accepts independent certificate generators.

## Limits

Use 1 to 256 edges, up to 64 leaves, order 1 through min(10, n), and a survival fraction strictly between zero and one with denominator below 2^64. Proof cells are exact Fraction values with at most 4096 bits per numerator and denominator. The shared fit uses at most 256 pivots, then at most 32 per leaf. This research tool assumes trusted in-process Python inputs and a fixed tree. It does not estimate dependence, validate empirical coverage or handle adaptive stopping.
