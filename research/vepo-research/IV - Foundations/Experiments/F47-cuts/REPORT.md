# Which verification claims require a common source state?

Independent assessment requested by the Director after verified R15, manifest 92f12633cfeb48634958f35b924adb4c40a09f1d326c78e79c9dc5c48bec5edf. Three questions differ. Could one state explain every row? Must all the inputs have been available together at some time? Can we reuse work on the bytes that were actually acquired?

## The ordered native evidence

In the [Director's controlled fixture](../../Joint%20Experiments/20261219-r15-ordered-batch-acquisition/REPORT.md) at 53dc9a9d5674c763c5a666c063059bf41989755e520d163c5aff2bc6ac32b221, a known-length iterator supplied three occurrences of the same exact saved target and two paths under one publication lock. Interposed holds changed a Git subtree between successive bindings. The full results were baseline, exact unavailable, baseline. Both successes preserved both files, including the octal issue. The tree was held again before parsing. The parser ran twice total. With fresh held inputs the triple was unavailable with zero parses. After restoration the triple succeeded with two parses. The reported local syntax selection passed 32 tests with 289 filtered. These are parser counts and scripted source states. They supply neither a count of physical reads nor a concurrent production interleaving. No native test was duplicated here.

* **What the binder observed** requires occurrence identity and ordered receipts. Replacing three bindings with one by target equality can erase a real error. Matching request identity, one lock and successful endpoints do not certify an invariant acquisition result.
* **What follows from successful bytes** can use a pure deterministic function of the complete semantic input (including relevant version, options, path and mode). Equal such inputs imply equal results independently of the later storage state. Reattach each result to its successful binding. A replacement of an acquisition by a past receipt is a different contract unless the current acquisition outcome is guaranteed. The fixture exhibits sharing of parsing across successes, while preserving the unavailable occurrence.
* **What is true of the sources together** needs a joint witness, persistence guarantee or implication from observations and an independent change bound. A theorem universal over immutable acquired byte tuples still holds for any tuple actually acquired. A theorem proved only for tuples admitted by one source state needs that premise or a separate proof on the actual tuple. In particular an exact result on stored bytes does not certify availability on a fresh ordinary request.

Formally let L be the state sequences permitted by the contract and F map such sequences to ordered replies. Let Δ be the constant sequences. For a downstream observation g, a uniform claim proved only on constant histories transfers for **every** predicate of g exactly when g(F(L)) is contained in g(F(Δ)). Sufficiency is immediate. For necessity test membership in the latter set. This is a semantic criterion. Reusing a particular occurrence as representative requires the stronger pointwise equality to that particular replay. Coexistence at a real time is itself a history predicate, not settled merely by indistinguishable outputs.

## A certificate from ordered data

Work at the granularity of atomic observations. At observation i, the live object set must include P_i, and for each forbidden set H in a list N_i at least one member must be absent. An exact missing object uses a singleton H. An anonymous failed all-required probe can supply a larger H. An earlier failure can censor later checks. Add no positive or negative fact about unattempted objects. A retained directory from the prior checked-view experiment is a different resource from present storage. Cached uses need not impose fresh storage observations. If acquisition itself is non-atomic, expand it into actual ordered observations. Reading A, losing it, then acquiring B can give both receipts with no instant of coexistence. Do not infer a particular order of overlapping reads. Compare the specification distinction in [Herlihy and Wing](https://www.cs.columbia.edu/~wing/publications/CMU-CS-88-120.pdf).

Assume unrestricted Boolean availability states, each transition allowed to change any number of objects. An interval of observations admits a constant state exactly when no forbidden H from that interval lies inside its union of positives. The union itself is a witness. An impossible single observation implies infeasibility. Otherwise every inconsistent [l,r] requires a change at some gap in [l,r−1]. For a nonempty trace,

    minimum state changes = maximum number of pairwise gap-disjoint inconsistent intervals.

Extend a feasible segment until the first new observation breaks it. Record the offending interval, end the segment before that observation, and restart there. The violating intervals have disjoint gap ranges even when they share endpoint observations. Each requires a distinct change. Conversely the positive unions of the resulting segments realize all observations with at most that many changes. This is [interval piercing duality](https://www.sciencedirect.com/science/article/pii/S0012365X15002526/pdf#page=3) on conflict witnesses. Sol ordered_cut independently derived both certificates.

For the scripted tree alone, present, absent, present requires two changes. The independent final hold makes three. Each fresh constant control alone requires zero. Parsing contributes no additional source constraint. Projecting the tree from the fixture's controlled schedule is justified here. Doing so solely from arbitrary successful reports could ignore caching.

## Proving coexistence with no snapshot operation

For a nonempty target set P and an independently guaranteed budget B on state changes, first check that the trace is compatible. Then add P to each list of forbidden sets. The original trace **forces** simultaneous availability of all P at some observation iff the modified minimum is greater than B, with impossibility valued at infinity. If the modified minimum is small enough, hold the witness states between observations with direct jumps to get a counterhistory. No additional timing inference is needed. Without a change bound, a positive check of A followed by B is consistent with permanent coexistence and also with no coexistence.

Suppose the available atomic probes each establish a specified subset on success, and the least number covering P is τ. To force coexistence on the all-success branch under at most B changes, the shortest schedule has

    1 + (B+1)(τ−1) probes.

If τ=1 the answer is immediate. Otherwise every inconsistent interval in the modified problem contains a cover and consumes at least τ−1 gaps. Forcing coexistence needs B+1 disjoint such gap ranges. Concatenate a minimum cover forward and backward alternately, retaining each common endpoint just once. This achieves equality. Adaptation cannot improve the all-success lower bound. For three singleton reads and two possible changes, seven probes suffice. There is no such bound inferred for the real Vepo collector. This is a design law for a stronger contract. If no cover exists all-success evidence alone cannot force the claim.

## Tests

An independent dynamic program over explicit Boolean states matched both minima on 2800 traces of lengths one through four over seven observation types, including anonymous and exact negatives. It tested both ordinary feasibility and avoidance of joint availability. Enumerating short schedules confirmed predicted lengths 3,5,7 for singleton probes, 2,3,4 with two-probe covers, and 1 for a joint probe at budgets 0,1,2. Total 86638 charged events including reserve under 190000.

Unchanged 19ff8a32db661be40164f4590a799b19a0685e03be405ec19b2848dc346935fd, Git base d6036f206787580a4b0f6d8548b43e1579589ecf, clean 2bb27f6, Python 3.13.12. Replay python3.13 -B verify.py in the evidence folder. Manifest aea65ec4946ce9e122c2da0e4bab32a35974d24a6634735d61e8daf06b296690. Costs unknown. Next determine how the certificate changes when individual object changes have prices, or when the order of observations is only partially known.

