# Generators of the Boolean cube as live request schedules

Vepo reference be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. In the private first-failure model of tries137, each row may appear at most r+k times where r of its p paths fail, 1≤k≤p. A request covers any chosen rows on one ordered path list. Within each row a failure returns only the first missing diagnostic, while a success reveals all requested records. Payloads independently required. Take n≥2^p to study saturation. This is a worst-case regime, not a forecast of practical concurrency.

## The cost of extra successful appearances

Use a snapshot containing every possible healthy subset H among its rows. For each row, all r unavailable paths require their own failure appearances, leaving at most k successes. The unordered sets of paths from successful calls on that row must union to H. Thus the C calls give a k-base of the Boolean cube even if the scheduler could know every outcome in advance. In particular C≥p from singletons and

    2^p ≤ Σ_{i=0}^k binom(C,i) ≤ (eC/k)^k.

The second inequality follows by weighting the binomial expansion at k/C. Conversely partition p=qk+r₀ into k balanced blocks. Process each independently, starting with all rows and the full block. Delete a failed path only on its own row and regroup by equal remaining set. A block of size b requires at most 2^b−1 requests, one for each nonempty subset, since all rows at a given depth are processed together. No advance knowledge. Thus the worst optimum lies between (k/e)2^(p/k) and (k+r₀)2^q−k. Linear scaling of k is necessary and sufficient for O(p) calls at saturation. Constant k still requires exponentially many calls.

The mechanism is a direct application of [Frein, Lévêque and Sebő's bounded union problem](https://pagesperso.g-scop.grenoble-inp.fr/~seboa/sebo_files/papers/combprobcomp08diversity.pdf). Their Theorem 1.1 gives the balanced count in its stated small parameter range (in particular p≤3k). See [Ellis and Sudakov, p. 2320](https://people.math.ethz.ch/~sudakovb/disjoint-unions.pdf) for the distinction and the arbitrary-union version in that range. If overlapping successful payload acquisitions are disallowed, H must be generated disjointly. Their disjoint generator theorem then gives exactness for sufficiently large p when k=2 and sufficiently large multiples of fixed k for k≥3. We do not transfer that stronger result to unrestricted overlap.

## Separating a dictionary from an online algorithm

Sol provided a six-path example. Permit all singletons, all pairs except 12 and 45, and triples 123,456,134,146 only. All 64 healthy sets can be partitioned into at most two permitted sets. On an entirely healthy row the first query must use 123 or 456 because these give the unique two-set full cover. After a successful 123, the compatible set 12345 still needs 45 and no permitted subset of it can supply both. After 456 the set 12456 still needs 12 with the same problem. Failures cannot return the absent payloads. Thus even a disjoint generating family need not support online scheduling. This does not separate optimal family cardinalities.

## Charging repeated submissions

For one row in a b-block with f losses the schedule submits (f+1)b−f(f+1)/2 cells, including an empty last term if all fail. Across one copy of the cube the exact mean is b(3b+5)/8 by binomial moments. This can be quadratic despite the near-optimal number of calls. At p=10 on 1024 rows, k=1,2,5,10 took 1023,62,15,10 calls and 44800,25600,14080,10240 positions. All runs required the same 5120 unavailable payloads. At k=10 no repeated positions remain. Python 3.13.12. Run nice -n 15 python3.13 -B test.py. Exhausted all blocks and successful budgets through p=11, 355362 row appearances, plus the complete dictionary counterexample. These are abstract counts. Next investigate the expected submitted cost under independent losses without requiring a small dictionary, then ask which tradeoffs real Vepo can realize.
Evidence manifest SHA-256 6974b0b0f2e745bc0ba379b574dc9e4be17eca03ff93e2323689dc0a430e57e2.
