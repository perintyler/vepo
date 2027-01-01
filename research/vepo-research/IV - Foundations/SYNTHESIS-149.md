# Adaptive inspections can count the same evidence twice

Continuation of [fixed dependencies](SYNTHESIS-142.md). In a trial tree, an observation can decide which input to inspect next. A source is an independent random coordinate, possibly reused across trees. The results require a fixed design and valid conditional forecasts.

## What fails

Three fair bits suffice. Each marked root checks for a second mark, stopping at the first other one. Every input has at most two readers, yet the chance of no flags is 1/2, greater than the naive (5/8)^(3/2). This is minimal in number of trials, coordinates and maximum depth. Static incidence can still be conservative by an unbounded factor. [F143](Experiments/F143-adaptive/REPORT.md) [F145](Experiments/F145-order/REPORT.md)

## How much is lost

Divide the sum of marginal transcript divergences by twice the joint input divergence on a circle. The supremum over input tilts equals the largest ratio between predicted and actual negative log probability of simultaneous success, with repeated independent circles and arbitrary events on each trial's own repeated transcripts. [F144](Experiments/F144-loss/REPORT.md) gives a lower bound above 1.105. Its first exact series check reversed two interval endpoints, corrected in fixed.py.

* Two adaptive reveal strategies bound this ratio by 1.5 uniformly in size. [F146](Experiments/F146-wrap/REPORT.md)
* Optimizing over input distributions and accounting for unused reads improves the universal circle bound to (3+√5)/4. For a single circle with input divergence D growing, the unweighted excess above 2D has sharp leading upper envelope ln D. [F147](Experiments/F147-skip/REPORT.md)
* For Boolean events on one circle with simultaneous probability h, the positive part of the corresponding log excess is only O(h^(1/13)). It can remain positive at arbitrarily small h, including three inputs with odds m,m,1/m and excess asymptotic to h²/16. A small-set estimate for a single experiment need not survive repetition. [F148](Experiments/F148-events/REPORT.md)

## What to implement

[reads.py](Experiments/F149-reads/READS.md) chooses a provable exponent before running adaptive inspections on immutable targets. Caching lets trees share observations. It checks consistent paths, reveal strategies and a specialized scan shape. In exact finite tests all 256 routed or cyclic panels improved on static incidence, while 256 arbitrary panels reverted to it. These two fixed strategies have limited reach. The first native probe failed outside the Slot, replay from Slot succeeded and diagnostics were improved. The final native run read two of three possible saved inputs and used the shared root twice. Forecasts were synthetic.

At f5923902bc16cb51ab46e6a71b7ca5cd17bac52e9c3ed06061c714289bd303fb, the direct suite passed 152 tests and syntax checks reported 72 clean paths. Configured checks ran formatting only. [Audit](verify-through149.py) with --recent and [receipt](verify-through149.log) verified 142 frozen continuations, 335 ledger rows, 17 seals, 16 releases, 107 saved paths and 13 offline replays.

Next derive the smallest possible cost of a reveal strategy for given query paths. Compare adaptive order, entropy inequalities and the intrinsic statistical obstruction. Does failure to find a sharp proof resemble inability to schedule executable work?
