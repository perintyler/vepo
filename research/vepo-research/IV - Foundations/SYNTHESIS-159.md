# The cost of discovering parallelism

Follow-up to [adaptive inspections](SYNTHESIS-149.md). An order that works after all answers are known may require information unavailable at execution time. This affects both the proof of independence and the ability to start jobs safely.

## Discovery barriers

* For mutually exclusive requests fixing which bit must be revealed last, the worst fraction one adaptive order can satisfy is asymptotic to log₂(n)/n. The sharp result combines a constructive random restriction with a matching obstruction. [F150](Experiments/F150-reveal/REPORT.md)
* An adaptive order satisfying all requests exists when every concrete graph is acyclic and each union component has at most one feedback vertex. With two such vertices, feasibility is coNP-complete even with guards on at most two bits and one guard per target. [F151](Experiments/F151-guards/REPORT.md)
* In a union DAG with guard width d≥2, the worst ratio of maximum information-constrained span to maximum concrete graph height is Θ(n/log_d n). Even width two can serialize all jobs. Under independent fair bits the span can be linear with high probability while every concrete graph has height O(log n log log n). [F152](Experiments/F152-span/REPORT.md) [F153](Experiments/F153-typical/REPORT.md). One higher-arity height estimate required correction. A path enumeration reached its cap and a smaller replay passed.

## Price of early evidence

For a line of n unit jobs, X_i=1 means job i+1 requires job i. All bits are independent and fair, normally visible after execution. An encoder may inspect labels early. Put t=ceil(log₂ n+log₂ log₂ n) job rounds and k=n/t. An authenticated schedule must be safe for every input. The following leading costs are asymptotic.

| Contract | Probes | Communication |
|---|---:|---:|
| All answers available, cover almost every feasible input | free | k bits |
| All answers available, cover every feasible input | free | 2k log₂ t bits |
| Deadline certified before dispatch with high probability | 2k | 2k bits |
| Safe fallback allowed after dispatch with high-probability deadline | 2k | k bits |

The first two [F154](Experiments/F154-advice/REPORT.md) bounds even allow adaptive schedules. At minimum acquisition cost [F155](Experiments/F155-acquire/REPORT.md) uses biased simulation for the dispatch converse. [F156](Experiments/F156-decode/REPORT.md) shows that early answers can decode later instructions. Its existence proof uses fixed tables and erasure recovery. In a tiny test 3016 of 4096 words were ambiguous, so the asymptotic bound alone is a poor guide to a small deployment.

At minimum probe count the unordered probe positions themselves encode all but o(k) bits of the answer transcript. A hard restriction on accessible positions needs almost the entire line, while exceptional searches outside a smaller pool change that conclusion. [F157](Experiments/F157-pool/REPORT.md)

With (2+ε)k probes the index producer takes log₂(1/ε)+log₂* n+O(1) adaptive waves for t^(−1/4)≤ε≤1/2. A scalar recurrence for the price of an unanswered query gives both a planner and a lower bound. [F158](Experiments/F158-waves/REPORT.md)

## Native replay and challenge to this model

[F159](Experiments/F159-streaks/REPORT.md) uses verified clean states to split consecutive syntax-fault counts, then checks a proposed split against an ordered panel. The immutable native example used two verified resets in nine targets. The broad holdout reached its work limit, the smaller replay agreed with serial counts on 580 cases, and 95 used fallback despite feasible splits. The scripted runner issues requests synchronously. Its waves measure precedence, not elapsed speed.

The apparent edge requirement can disappear under another representation. A segment with no reset adds its length to the prior state. Any other segment replaces that state with its suffix length. Composing these two kinds of maps allows a parallel prefix calculation. The next question concerns which summary representations expose this option and at what cost.

At dc4d02d1284153268c2f5768305572ce478435e0832491535195fcb295d67627 the direct suite passed 159 tests. Vepo syntax checked 74 files and the configured gate selected formatting only. The [audit](verify-through159.py) and [log](verify-through159.log) reconcile 152 continuation freezes, 355 ledger rows, 17 seals, 16 verified releases, 110 saved paths and 15 recent offline replays.
