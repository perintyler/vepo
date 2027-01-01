# Revision-boundary retention can overestimate ordered profit by 2.5×

The half-profit conjecture fails. A trace with five revisions and ten requests has relaxed optimum **5** and ordered optimum **2**. Five revisions, ten requests, and five intervals in a relaxed witness are each minimal for a violation. Request counts include both endpoints of every retention interval and assume an initially empty cache.

## Counterexample

The cache holds at most 3 bytes and 2 entries. Every hit pays 1. Each identity occurs twice, so its only possible hit earns 1 by retaining it between those occurrences.

| Identity | Bytes | Retention endpoints by revision |
| --- | ---: | --- |
| a | 3 | 1 to 2 |
| b | 2 | 2 to 3 |
| c | 2 | 3 to 4 |
| d | 3 | 4 to 5 |
| e | 1 | 2 to 4 |

| Revision | Requests in order | Retained across the following boundary if all five hits are selected | Bytes |
| --- | --- | --- | ---: |
| 1 | a | a | 3 |
| 2 | b, e, a | b, e | 3 |
| 3 | c, b | c, e | 3 |
| 4 | d, c, e | d | 3 |
| 5 | d | empty | 0 |

The boundary loads fit both limits, so all five hits are feasible in the relaxation. In request order, the byte limit forbids pairs a–b and a–e after e in revision 2, b–c after c in revision 3, and c–d and d–e after d in revision 4. These pairs form the cycle a–b–c–d–e–a. Its largest independent set has size 2, so any ordered schedule earns at most 2. Retaining a and c earns both hits, establishing the ordered optimum.

## Minimality

Represent each selected hit by the interval from the cut immediately after the previous occurrence of that identity through the cut immediately before the hit. Consecutive occurrences of an identity lie in different revisions. For a boundary-feasible selection, put an edge between two intervals when one ends in the revision where the other starts and their lifetimes overlap at a cut inside that revision. Call this the contact graph. The potential contact graph uses the same endpoints and adds every same-revision end–start pair regardless of request order.

A bipartition of the contact graph gives two ordered-feasible selections. At an interior cut in a revision, the live intervals of one color can include intervals that pass through and either intervals starting there or intervals ending there. Simultaneous live intervals of both endpoint types would create a same-color edge. The live set of that color is therefore contained in the preceding or following boundary witness. Both limits hold for that subset. The two colors partition the original profit, so one earns at least half, including for nonuniform rewards.

- **Fewer than five selected intervals.** The potential contact graph is triangle-free. Adjacent intervals have distinct starting revisions. In a triangle, the earliest-starting interval would have to end at the starting revisions of both other intervals, which are distinct. With at most four vertices, a triangle-free graph is bipartite.
- **Fewer than five revisions.** With four revisions, the potential contacts on distinct endpoint types form the path `(2,4)–(1,2)–(2,3)–(3,4)–(1,3)` and the isolated type `(1,4)`. Repeated copies of a type can all receive its color. Fewer revisions give a subgraph of the same graph.
- **Fewer than ten requests.** With at most two distinct identities, each identity's intervals form an ordered-feasible selection because they occupy disjoint cuts and any selected interval fits at a boundary. With at least three identities and at most nine requests, at most six consecutive-occurrence intervals exist. A nonbipartite contact graph on six or fewer vertices would contain a five-cycle since it has no triangle. Every chord of a five-cycle creates a triangle, so the cycle also has no chord in the potential contact graph. Any two witness intervals sharing a request occurrence would meet end-to-start at that request, placing a potential edge between their vertices. Intervals sharing a request have disjoint lifetimes, so that edge cannot belong to the actual cycle. The five intervals on the cycle must therefore have ten distinct request occurrences.

## Exact finite checks

The run started at **2026-12-19 07:53:01 UTC**. Replay with Python 3.13.

```sh
python3.13 -B "$HOME/repos/vepo-research/III - Computation/Experiments/cuts2/independent.py"
```

One evaluator enumerates legal cache states after each request, accounting for hits, admission, evictions, and bypass. The other enumerates subsets of consecutive-occurrence intervals and tests their loads at the relevant cuts. They agreed on all **25,270** evaluations, counting one direct replay of the counterexample in addition to the two enumerated families.

| Family | Evaluations | Half-bound violations |
| --- | ---: | ---: |
| Direct replay | 1 | 1 |
| All traces of up to six requests and five nonempty revisions on three identities, with within-revision uniqueness, sizes `(1,2,3)`, rewards `(1,2,4)`, and limits of 3 bytes and 2 entries | 7,773 | 0 |
| All 72 within-revision orderings of the counterexample's revision sets and all 243 size assignments in `{1,2,3}⁵`, with unit rewards and limits of 3 bytes and 2 entries | 17,496 | 20 |

All 20 violations in the last family had ordered profit 2 and relaxed profit 5. The direct replay is one of those 20 cases. Real cache operation costs and resource costs are unknown. Profit and sizes here are specified synthetic inputs.
