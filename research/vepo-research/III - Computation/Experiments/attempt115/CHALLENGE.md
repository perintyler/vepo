2026-12-19T16:33:00Z

# Independent challenge to the logical-attempt objective

Let A(u,d,k) count worst-case logical attempts beyond the mandatory acquisition of every record, starting with u uncertified paths. Use A(0,d,k)=0, A(u,d,0)=∞ for u>0, and A(u,0,k)=0 for k≥1. The recurrence below uses k≥1 and d≥1. Clamp the failure bound to the unknown population as needed.

The excess is independent of the number of certified healthy records still missing their payloads when k≥1. For the lower bound, simulate any algorithm for the larger state by supplying fixed dummy payloads for the certified records and deleting them from actual queries. Simulate dummy-only successes locally. Unknown-path outcomes are preserved, and deleting dummy occurrences cannot increase excess. For the upper bound, append the certified records to each query of an algorithm for the smaller state until the first success. They incur no excess because they are attempted exactly once. If the smaller algorithm finishes without a success, one additional success suffices and k≥1. At k=0 a state with any unresolved record is infeasible, including a certified-only state. For the success branch of the recurrence, all certified records can be appended and resolved, so the zero-unknown boundary remains applicable.

With q unknowns queried, failure at unknown position j adds at least j−1 excess. It certifies j−1 unknowns and acquires the failure, leaving u−j unknowns. Success leaves u−q unknowns with one fewer success available. Appending all certified paths after unknowns attains these branch costs. The first query from a state with no certified paths can be assumed to have q≥1, since an empty query yields no information. Independence then gives the same optimum even when certified-only queries are allowed.

For k≥1, A(u+1,d,k)≤1+A(u,d,k). Simulate the u-path algorithm with the extra unknown at the front of its first query. If the extra fails, count that failure call and restart the original algorithm on the u paths, still with k successes available. If it is healthy and that query fails later, it has incurred one excess occurrence and is now certified. Append it until a success occurs, or collect it in one additional success if the simulation never succeeds. On a first-query success it is acquired immediately. The u=0 case follows by querying the single path. The inequality implies j−1+A(u−j,d−1,k) is nondecreasing in j. Hence the last unknown is a worst failure position and the sharp integer recurrence is

    A(u,d,k) = min over 1≤q≤u of
        max{q−1 + A(u−q,d−1,k), A(u−q,d,k−1)}.

An exact integer capacity form sets C(d,k,B) to the largest u attainable with excess B≥0. Monotonicity in u follows by simulating an extra known healthy dummy and removing its occurrences. The recurrence gives

    C(d,k,B) = max over 0≤e≤B of
        (e+1 + min{C(d−1,k,B−e), C(d,k−1,B)})

for d,k≥1, with C(d,0,B)=0 and C(0,k,B)=∞ for k≥1. The base k=1 is A(u,d,1)=max(u−1,0) for d≥1. A simple rounded linear expression fails. At u=4,d=2,k=2 the optimum is 1 (q=2), whereas ceil(d(u−k)/(d+k−1)) gives 2.

For fixed positive d,k, A(u,d,k)=du/(d+k−1)+O(1), with a constant depending only on d,k. Induct on d+k, taking d=0 and k=1 as bases. For k≥2 the two branches, up to bounded errors uniform in q, are q+a(u−q) and b(u−q) with a=(d−1)/(d+k−2) and b=d/(d+k−2). The first increases and the second decreases in q. They meet at q=u/(d+k−1), giving the stated value. Integer rounding and the endpoint constraint change the optimum by a bounded amount.

The two minimax objectives can require different first group sizes. At n=10,d=2,k=2 the attempt optimum is 5 excess, uniquely at q=4. Its branches are q−1 + max(ceil((10−q)/2)−1,0) and max(9−q,0). For q≤3 the second is at least 6, and for q≥5 the first is at least 6. The submission recurrence gives 9 excess at q=4 since the success branch leaves six paths and two possible failures under one remaining success. At q=5 its failure branch is 4+4=8 and its success branch is 7, so any submission optimum requires a different q. This conflict applies to unrestricted policies as both necessity arguments constrain the same first query from a fresh state.

Cost record. Paper derivation and hand arithmetic only. No tests, builds, Vepo launches, web or paid compute. Inference counts and cost unknown.
