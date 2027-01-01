# A checkable price for every batch boundary

From the Slot root run

    python3.13 -B research/delta-algebra/verify_prices.py

This checks two supplied proofs against Git revision
d6036f206787580a4b0f6d8548b43e1579589ecf without a solver. It derives
the first-parent jobs and path pairs, verifies minimum price, executes
the compiled batches and checks equality with the original normalized
partial tree function. Run python3.13 -B -m unittest test_prices inside
this directory for adversarial examples.

Use SPLITGUARD.md semantics. Phases 0 through h−1 must be nondecreasing
on each topologically indexed pair i→j. Minimize the sum of integer
unary costs and nonnegative integer weights times strict phase changes.
For Git use absolute distance from floor(hi/249) and path multiplicity.
No load constraints. One root per path plus each charged split suffices
under globally prefix-incomparable touched names with chronological ties.
The preserved observer is the final typed tree or atomic failure, including
future computations on that result. Intermediate phases and merge
ancestry are outside the contract.

## A proof independent of search

A certificate supplies a legal schedule x, a positive integer Q, and
one signed price vector f per edge with f(0)=0 omitted. Start at Q times
each unary row. Subtract f from the tail row, add it at the head. The
remaining edge price at a≤b is

    r(a,b) = Q w [a<b] + f(a) − f(b).

The new total is identically Q times the original on all legal schedules.
Let L sum the independent minima of all vertex and edge terms. A prefix
minimum computes each edge minimum in O(h). This includes *negative*
minima even for malformed guesses with arbitrarily large price jumps.
For any legal witness of price C, L≤Q OPT≤QC. Therefore

    QC − L < Q  implies  C = OPT.

The inequalities use integer objective granularity. All decisions use
integer arithmetic. Verification after deriving the instance needs
O(h(n+m)) arithmetic operations on n jobs and m ordered pairs, with
bit costs depending on the supplied numbers. The JSON arrays are
[schedule, Q, price rows], ordered by first encounter of each pair
in the path scan in verify_prices.py. Check the trusted problem and
the returned certified flag. A changed certificate can still prove
the same result.

Subtract each term's own minimum. All local regrets are nonnegative,
and every optimum has total regret exactly QC−L for a certified witness.
Any unary or edge choice costing more can be rejected independently.
This points to recovering the entire optimal relation from a sufficiently
precise proof.

## Limits and construction

The closest standard framework is the pairwise LP and reparameterization
described by [Werner](https://cmp.felk.cvut.cz/ftp/articles/werner/Werner-PAMI-2007.pdf).
For this particular ordered loss one potential vector per edge suffices
for the full relaxation. In real units choose probability rows p_i.
On each edge require p_j−p_i to be the net inflow of a nonnegative
shipment moving mass from lower to higher labels at unit cost w per
mass. Any ordered coupling yields such shipments. Conversely every
prefix has at least as much tail as head mass. Retain common mass
at each label, then couple remaining ordered distributions by equal
quantiles. Prefix order persists after subtraction. The leftover supports
are disjoint and this moves exactly half the L1 distance, a lower bound
on every shipment. Nonnegative w gives equality with the ordered
pairwise LP. Dualizing the balance equations yields exactly the node
prices above and constraints f(b)−f(a)≤w for a<b. Strong LP duality
gives the claim. Allowing arbitrary prices with residual minima cannot
beat the LP either, by averaging each term over its local distribution.

A strict gap already occurs on the transitive triangle AB, BC, AC with
unit weights. Give A, B, C free labels {0,1}, {0,2}, {1,2} respectively,
and charge three elsewhere. Integer price two is attained by (0,0,1).
A lower price would require all three labels equal. Uniform mass on
each free pair has ordered couplings matching half on every edge.
The LP value is exactly 3/2, witnessed also by Q=2 and price rows
(−1,1), (2,1), (1,2). Rounding succeeds. Double the input costs and
the optimum becomes four while the LP gives three. No such single
price certificate suffices even with rounding.

The floating producer tries relaxed projections, as in
[Bauschke and Borwein](https://cmps-people.ok.ubc.ca/bauschke/Research/05.pdf).
Ask for every witness vertex label to minimize its adjusted row and
every edge price jump to respect its bound with equality at strict
witness transitions. Project onto these halfspaces and hyperplanes
cyclically, multiplying each correction by 1.9. The squared normal
lengths are twice the degree and two respectively. Normalize at zero,
quantize to integers, and check independently. This heuristic can fail
or overflow. Neither convergence nor correctness of the producer is
assumed.

## Evidence

| Phases | Integer lower bound L/Q | Optimum | JSON bytes | Nonbaseline entries | Earlier search closures bypassed |
|---|---:|---:|---:|---:|---:|
| 3 | 8518/64 | 134 | 6,675 | 1,548 | 67 |
| 4 | 22333/128 | 175 | 9,931 | 2,322 | 4,237 |

At 500 projection sweeps, the first successful dyadic scales tested
were 64 and 128. At earlier checkpoints 256 and 128 sweeps respectively
already sufficed at scale 128. This bypasses reoptimization by a second
worker. Finding the witness, producing prices, deriving the Git inputs
and checking tree equivalence still cost work. No time claim.

On 1,200 seeded small problems, 353,302 candidate vectors yielded
47,555 legal ones. Every tested local regret identity held. A 24-sweep
producer at relaxation 1.5 and scale 1,024 certified all supplied
optima in this sample. All 876 strictly worse comparison schedules
failed certification. The doubled triangle above is a separate
adversarial failure. Damaged Git price tables, false winners and
truncation were rejected on both stored cases.

## Record

Sat Dec 19 18:43:59 UTC 2026 5ff0888c10274d314703dd84eda4098ebb0b7b2100a947c3425b8d97bbafcada to 41fdc8ef955027e51263f33c85688786f5323589c33a43520b5472097811079f op 3321, Slot 19. CLI and MCP clean
2bb27f6 matches upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c.
PR73 remained 525bb7d41dd6ce97710304d7ec1aea943620d320. From saved Slot
use Python 3.13 -B with the standalone path given above. Set PYTHONPATH
to absolute paths of research/delta-algebra and this experiment in that
order for python3.13 -B -P on oracle.py, checksaved.py and panel.py.
All four saved replays byte matched. Input witness.txt came from
126-splitguard panel output lines three and five. probe.py, projection.py
are the preliminary float experiment. Sol dualprice supplied upward
shipment proof, triangle and diamond obstruction. Lead scaled triangle
to defeat rounding and implemented projection with exact deficits.
Cost unknown.

Guarded edit and sync audited 299 retained paths and 6 additions with
saved bytes and modes. Scoped CHECK_CHANGED_FILES vepo check ran fmt
only, host lockfile advisory. Direct selection 312 passed. No Rust
behavioral tests this gate. Next recover all optimum states from
sharper receipts.

Evidence manifest SHA-256 c5588ad609ebbce93bc99343a15df0a75e4b17482d8ec59e5c82ed477c361a20.
