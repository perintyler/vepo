2026-12-19T16:09:26Z
# Independent paper challenge

Under the repair103 contract, the linear-operation prediction holds in the dictionary model. At fixed capacity three, the zero-excess guarantee can require arbitrarily many future identities, even when every request succeeds.

## Raw suffix reserves and the next route

Write q for the cut before request q, and r_c(q) for the reverse clipped reserve of color c. The terminal reserve is zero. Stepping backward applies +1 on c and −1 on any other request, clipping to [0,K].

Let P(U,z) be the optimal c charge on U with z initially eligible readers. For 0≤z<K, there exists a prefix V of the suffix at q with P(V,z)>P(V,z+1) exactly when z<r_c(q). To prove this, couple the two scalar slack walks. On a first c they both decrement when z≥1. At z=0 the lower walk charges and the slack levels coalesce. On another color they increment together when z<K−1, and coalesce otherwise. Induction from the empty suffix gives precisely the reverse clipped recurrence.

On a current x, bypass exactly when all slots hold x. Otherwise route to a different color or an empty slot. For each c≠x, the optimal c walk would gain one eligibility unit if any slot held c. Omitting that gain could increase the cost on some remaining prefix exactly when m_c+r_c(q+1)>K, where m_c is the pre-route occupancy of c. Evict that color if there is one, and otherwise use any eligible slot. Distinct reverse reserves sum to at most K by reverse induction: on a step affecting one of the pair positively, the other either decreases or is already zero. On all other steps neither increases. Since occupancies also sum to at most K, at most one color can require eviction. A forced color has positive occupancy.

The resulting first action is compatible with a plan optimal for all raw prefixes. For x it induces the greedy first slack transition, and for each other color it either induces that transition or leaves all remaining-prefix charges unchanged by the marginal argument. Apply colors100 from the hypothetical successful state to obtain a simultaneous continuation optimal through every prefix. After a failure, update occupancy with the actual empty reset if assigned. The same rule still chooses a first action compatible with a fresh greedy plan. The prefix invariant in repair103 therefore applies without materializing those plans.

## Linear bookkeeping

For next occurrence t≥q of color c, keep k_c=r_c(t)−t. Then r_c(q)=max(0,q+k_c). Store the occurrence keys in one reverse pass, with a dictionary for the next key of each color. A color with no remaining occurrence needs no key. At its occurrence t, a color's key drops by at least one when a later occurrence exists. Indeed, its new key is at most K−t−1, and its old key is min(K−t,max(−t,new key+1)+1). The old key is therefore at least the new key plus one.

For each color with a key, maintain m_c+k_c in integer buckets spanning [−n,2K], with doubly linked entries. Advance the current request's key before routing. The only possible occupancy increase is a unit for that same color, so scores are nonincreasing across requests. During a request the increase can be staged after the key drop while retaining the previous maximum as an upper bound for the scan at the next request. A monotone scan of this range takes O(n+K) total bucket visits. At cut q+1, a score over K−q−1 gives a violation exactly when m_c+r_c(q+1)>K. Even including x, at most one coordinate can violate that inequality. Thus a maximum score suffices, and a maximum belonging to x calls for no forced eviction. Adding and removing readers uses resident lists per color and a list of occupied color classes, including the empty class when present. These give constant operations to choose an arbitrary eligible reader and to update counts on assignment or reset. The total is O(n+K) operations and storage with expected constant-time dictionary access.

## Lookahead lower bound

Take K=3 with one A resident and two B residents. Compare the all-healthy words C(AB)^L AAA and C(AB)^L BB for any L≥1. Both admit a zero-bypass schedule by the colors100 interval criterion. Every subinterval has excess at most three for each color. Prefixes including the initial bonus also have excess at most three: the A prefix excess is at most two, the B prefix excess at most one, and C occurs once.

The first C must be assigned. In the first word, if that assignment leaves A resident, the remaining prefix (AB)^L AAA has A excess three and only two A-eligible readers at its start. Serving that prefix with no A bypass is impossible. The second word analogously forces eviction of B because (AB)^L BB has B excess two while retaining both initial B residents leaves just one eligible reader. These incompatible first actions share the next 2L identities after C. The bound is on unannotated identity lookahead; it places no lower bound on storage with preprocessing or on an oracle supplying suffix summaries.

Paper analysis only. No tests, builds, or remote compute. Model inference cost unknown.
