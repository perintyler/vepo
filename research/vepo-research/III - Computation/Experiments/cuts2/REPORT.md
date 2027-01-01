# How much reuse can revision boundaries certify?

2026-12-19T07:58:03Z

This is a mathematical companion to Vepo revision 4817878f8f63032005945591c2b874c0fe9d471fb8821b6ac4e63289b1ec678f on base d6036f206787580a4b0f6d8548b43e1579589ecf. The code and exact inputs for this cycle are the Python files alongside this report. No changes to the Vepo tree in this cycle. The evidence.sha manifest has SHA-256
b79ac7810bc657554136240d458b1438ea1f5e2908e9829cc2d8903bfee11b75

**Finding.** A reuse estimate based on capacity between revisions can promise five avoided calculations where even a clairvoyant schedule achieves only two. No smaller example in revisions, requests or selected intervals breaks a half guarantee under the assumptions below. In contrast, when each identity's lifetime has no holes, the half guarantee holds and is sharp. We give a quarter guarantee for arbitrary gaps. Whether two fifths is universal remains open here.

## Model and prior work

Start cold. Every request independently acquires its input. Only successful inputs enter this model, with identity including all dependencies of a deterministic calculation. Each hit avoids that calculation and earns a fixed nonnegative reward. Witnesses have fixed byte sizes, consume one entry, and can be bypassed or evicted. There is no prefetch, fractional witness, or external reconstructible copy. The current operand is outside resident capacity. Each revision requests an identity at most once. Splitting a row at repeats gives a different partition with the same ordered optimum. A repeated Git object inside one target makes such a split necessary to apply these bounds. All planning results are offline. They say nothing about discovering future identities for free.

The consecutive-request interval formulation is established in [Berger, Beckmann and Harchol-Balter, §3](https://www.cs.cmu.edu/~harchol/Papers/Sigmetrics18c.pdf). Retaining a witness is a path packing problem with entries and payload as two resources. The random orientation argument uses the standard [directed cut bound](https://people.maths.ox.ac.uk/scott/Papers/acyclic.pdf). Our synthesis studies exactly what is lost by checking only between versions and how to certify a particular schedule. No general novelty claim.

## Bounds

A hit buys an interval starting just after the previous access to the same identity and ending immediately before the current one. It occupies those cuts because a dropped witness cannot be recreated between accesses. Conversely a feasible set of intervals is implemented by releasing expiring copies at each access and retaining precisely the selected outgoing witnesses. This correspondence preserves all acquisition order. Let O be the ordered optimum and B the same integral optimization with capacity checked only between revisions. Every selected interval crosses at least one such boundary. Hence O ≤ B.

When appearances are contiguous, each interval crosses exactly one boundary. B is the sum of independent two-resource knapsacks on consecutive intersections. Take the richer parity of boundary solutions. Chosen adjacent pairs of revisions do not share a revision, so within each pair every live subset fits. Thus B/2 ≤ O. Rows [a], [b,a], [b] at capacity one witness equality. For identical sets in any per-row order, retain a fixed optimal knapsack throughout and attain B. A restoration [a], [b], [a] shows why consecutive intersections alone lose even the upper bound with gaps.

In the general case orient each revision independently as a source or a destination. From an optimal boundary plan retain only intervals from a source to a destination. Inside a source all live retained intervals also cross its outgoing boundary. Inside a destination all cross its incoming boundary. Both capacities hold. Each interval survives with probability one quarter. Hence B/4 ≤ O. Conditional expectation derandomizes by fixing each orientation to the better conditional total. This rounding alone needs only incident-edge updates after finding B. The experiment enumerates orientations for tiny instances. One may instead choose a split point per revision, closing intervals through the point and opening them from that point onward. At a shared endpoint release before admitting. All interior loads are still contained in one boundary. For equal-size objects, capacity reduces to K entries. Within a revision the union of the two boundaries has at most 2K intervals. Greedily color actual intervals in start order with 2K colors, freeing expired colors first. Some K colors obtain at least B/2. For K zero both profits vanish.

## Independent refutation

A fresh Sol challenger supplied the following example before the lead solver was written. With byte cap 3, entry cap 2, unit rewards, sizes a,b,c,d,e = 3,2,2,3,1, request [a], [b,e,a], [c,b], [d,c,e], [d]. All five possible hits fit between rows. Internally the capacity forbids a with b or e, b with c, and d with c or e. This five-cycle allows at most two. Holding a then c achieves two. The lead separately reproduced the first suggested sizes 7,6,6,7,4 with caps 10 and 3.

For minimality connect an interval ending in a revision to each interval starting there and simultaneously live within that revision. Either side of a bipartition is feasible since at any internal cut all its live intervals belong to one adjacent boundary. Even allowing unordered end-start contacts, triangles are impossible. The earliest start would have to end at both of two distinct starting revisions. Four or fewer intervals therefore suffice for a bipartition. With four revisions the possible contact types form the path 24–12–23–34–13 and isolated 14, preserving bipartiteness under duplication. With at most nine requests and at least three identities there are at most six intervals, so an odd cycle would have length five. A shared request between two cycle intervals would give a potential edge, never a simultaneous contact. It would be a chord, contradicting triangle-freeness. Ten distinct endpoint requests are needed. With at most two identities partition by identity instead. The full independent derivation is in INDEPENDENT.md.

## Certificate and finite evidence

Solve the relaxed integral problem. Replay the residence plan. If it overloads any event cut, add every violated constraint and resolve. A violation removes the current plan, and no legitimate ordered schedule is lost. Each unsuccessful iteration adds at least one previously unchecked interior cut, so the procedure terminates in at most their number plus one solves. A feasible relaxed optimum is a matching upper and lower certificate. Subset search is exponential and serves as a small exact test.

Lead enumeration covered all 16⁴ ordered four-row traces on three identities, including empty rows, with each of two profiles. Every answer matched a distinct dynamic program enumerating legal cache states after each request. The first DP incorrectly cleared one bit at a time. The five-cycle caught that defect, preserved in first.py and first.log. The corrected submask generator passed explicit subset checks. Full replay matched the saved results twice.

| Sizes, rewards, entries, bytes | Profiles checked | B strictly high | Sum B | Sum O | First fit | FIFO | Subset visits incl refinement | DP transitions with shared prefixes |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 111,111,1,1 | 65,536 | 3,264 | 167,343 | 164,079 | 132,165 | 60,075 | 5,481,277 | 217,194 |
| 123,142,2,3 | 65,536 | 9,278 | 611,163 | 599,148 | 486,530 | 244,870 | 5,532,269 | 324,166 |

Both profiles needed at most two rounds of added constraints. Profit totals use each profile's own units. The split heuristic on one relaxed optimum still missed O on 5,466 and 32,865 traces. The independent checker agreed across 25,270 comparisons of two evaluators. Among 17,496 order and size variants of the five-cycle, 20 broke the half bound. Separately, 625 changed response tapes, with missing, denied, alternate tool, or edited bytes, matched a direct ordered symbolic evaluator using an exact-input guard on a fixed schedule. This checks fallback, not a performance promise after divergence. No Rust tests, full checks or timings are counted as mathematical evidence here.

## Replay and next test

In this experiment directory use Python 3.13.12 with no random seeds.

    shasum -a 256 -c evidence.sha
    python3.13 -B cuts.py
    python3.13 -B independent.py
    python3.13 -B effects.py

The independent checker emits UTC. The lead output records work beyond the selected columns above. Real verification often requires already keeping source snapshots live. That violates the no-external-copy premise. The next test asks whether those same snapshots can witness validation with no additional retained file payload.
