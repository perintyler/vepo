# How much regret buys a shorter sequence of native vector calls?

Vepo reference be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. Same single-path vector model as vectors120, n untested revisions sharing exactly one class on each of p paths. Unknown independent gates and independently unknown class payloads, one stable snapshot. Must learn all singleton outcomes. With a active revisions the minimum evidence has n+p−min(a,p) positions if a>0, and n otherwise. Minimize deterministic worst-case excess over this certificate within p+k calls.

## A capacity recursion

A productive call learns a new class using only first appearances of rows. Any other learned class costs at least one repeated row. With f productive calls so far and a active rows seen, let

    y = p−g−f,   x = g−(a−f),

for allowed excess g. Let k denote remaining calls minus still missing classes and s indicate whether any row is known active. While y>0, x<0 is fatal because min(a,p)−f>g and further first appearances cannot undo a lost saving. A completion on which no further row is active suffices to witness the violation. When y≤0 the savings requirement has been met.

For y≥1, k,x≥0 define capacities C(y,k,x,s).

* At k=0 a previously active state has capacity x. If no active row has been seen, capacity is x+1 for y≥2 and infinite for y=1.
* At y=1, k≥1 capacity is infinite.
* Otherwise take the maximum over 1≤q≤x+1 of

      q + min(C(y,k−1,x,s), C(y−1,k,x+1−q,true)).

The exact initial criterion for g<p is n≤C(p−g,k,g,false).

**Construction.** Before stopping, always choose an unlearned class and test q fresh rows alone, truncating at the remaining size. An empty yield spends one spare call. With r>0 new active rows the call earns one saving, y falls by one and x becomes x+1−r. The worst branch among those is r=q by monotonicity. At y=1 with a spare, test every remaining row together on one missing path. A positive reply meets the saving requirement, otherwise use the spare and finish with a known witness if needed. With no spare and no active row, test all remaining rows together, possibly obtaining one saving. With no spare and an active witness, attach the remaining ≤x fresh rows to a required witness call. Complete every other missing class on an active witness. The construction has an outstanding path whenever this attachment is needed, since no mixed calls were used earlier and y>0.

**Necessity.** To lower-bound the calls of any policy, count only productive calls as savings. The upper-bound capacities relax the problem by ignoring whether enough unlearned paths remain after mixed calls. When k=0 and an active row is known, every remaining call must guarantee a new class even if all untested gates fail. The adversary can declare every mixed batch fully active without granting free savings, forcing n_remaining≤x. Without a known active row the first query must include all remaining rows by the sole-active-row argument. For k≥1 an unbacked batch on a new path admits both all-dead and all-active completions. In the recursive case y≥2, q>x+1 would immediately violate the tolerance on all-active. Each branch yields exactly the capacity restriction above.

Mixed calls cannot enlarge this bound. A query with a known active witness may acquire a new class but earns no saving. Make all q tested fresh rows active, reducing x by q while leaving y unchanged and not increasing k. Capacity increases by at least one per extra unit of x whenever finite. Induct on y+k using q+1 in the recurrence at x+1, which leaves its second child unchanged and relaxes its first. Capacity is also nondecreasing in k by induction or by allowing an unused spare. Thus mixed actions cannot break the bound. A fresh batch on an already learned path also earns no saving, spends one spare, and has a known active predecessor. Superfluous repeated submissions can be removed. These arguments can be formalized by induction on calls remaining. Sol's independent full state game confirms the importance of allowing a final mixed probe.

## Consequences

At g=0,p≥2 the initial capacity is k+1. Every early all-dead batch must be a singleton to avoid two active rows competing for one saving. The last sole active row still needs p calls. At g=p−1 one all-row first call suffices with no spare and the remaining classes can be obtained by singleton witnesses. More sharply, at g=p−2 the initial capacity is (k+1)(p−1) by the y=2 recursion. This is an exact tradeoff for buying the first unit of improvement over worst-case p−1 when n≥p.

Python 3.13.12. Run python3.13 -B test.py. Two identical completed passes. Compared capacity with a separate full minimax enumerating all fresh batch sizes, mixed witness calls, already learned paths and intermediate active counts, n=1 through 11, p=1 through 8, k=0 through 5. 1173643 game transitions per run. First draft missed the unlimited y=1 boundary with no prior active and no spare. Its failed test and amendment are retained. No native work. The recursion closely resembles the inverse attempt115 recurrence, but their zero-spare boundaries differ. Next examine scaling and the relationship of the games.
Evidence manifest SHA-256 8cdeaf24b6994c82ed678277a763cb8d5c3fbd4c09b402e1c0576d51159adf65.
