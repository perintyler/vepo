# The second residue always costs five extra reads

Saved c8fb2c268c39350d68144470902b1b88f8ea9a3c5cee12e3185429b841573520, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 4060b495431d97233cb3cc83428c99caeeb5a6f7e8526fcbfbcefcd13decca92. Under F467 let n=3k+2≥5. Take the sum of conditional worst-case two-batch reads after counts. As there, omit the isolated final correction, adding four to include it. On a fixed disjoint pair layout with distinct concurrent write records the optimum is

    L₀+5,    L₀=(10n²+21n−37)/3.

The relaxed optimum allowing the menu to vary by window is L₀ when evaluated by the F463 information bound. We prove a stronger support classification for n≥8. Every layout with L=Σceil(5m/3)≤L₀+4 consists of aligned blocks of three events, each giving three copies of its own event triple, plus a single exceptional block. The possibilities are the five-event block of F467 or its reflection, with L=L₀, and the eight-event block of F469 with L=L₀+2.

## Circular cuts and the finite bases

Place two empty events after the n real events on a circle of N=n+2 positions. Unordered pairs of cuts give the ordinary windows and duplicate suffixes, with the all-empty distinction contributing zero. Complementing an interval preserves its mixed-group set. Let D be the total group cost in mixed occurrences above n(2n+1), and R=Σ(m mod 3). Then

    3L=5n(2n+1)+5D+R,      5D+R≤16n−25

for a contender. The contribution of a triple with cyclic gaps x,y,z to D is xy+yz+zx−(2n+1). The program enumerates the support multisets for 8,11,...,29, discarding partial assignments only by this nonnegative additive lower bound. Select the earliest event still needing a group, choose each row in nondecreasing excess and lexical order within its start, and check residual demands. Two bit masks maintain per-window residues. The complete lists agree with the three patterns above at every base size. Thus inserts of aligned regular blocks in these patterns are the only base contenders. All counts and comparisons are integral.

## Excluding long arcs

For n≥32 let d be the length of a shortest arc containing a group, the sum of the two smaller gaps. A group of length two is ordinary, meaning a consecutive triple. The two empty positions preclude wrapping for lengths two or three. At least two groups are exceptional because the three residue classes of real events have total demands n+1,n+1,n−2. Each ordinary triple contributes one to the last demand.

Length three costs n−2 extra. Length four costs 2n−6 or 2n−5. For 5≤d≤2N/3, the gap score is at least d−1+d(N−d). Concavity and the endpoint values give excess at least 3n−12. Comparing with the displayed budget leaves only two or three length-three groups, or one length-three and one length-four group. The latter may wrap.

## Two short deviations

When both exceptional groups have length three, both omit class two. One is (i,i+1,i+3) with i divisible by three, the other (j,j+2,j+3) with j congruent to one. Consecutive multiplicities x_a are determined by x_a=3−d_a−x_(a−1)−x_(a−2) for exceptional incidence counts d_a. The second group cannot come first since x_j would be negative. The same holds at j=i+1. Thus q=j−i−1 is 3,6,...,n−5.

Let h_c be the number of short arcs crossing cut c, before position c. Substituting in the recurrence gives h_c mod 3 equal to two on cuts i+3 through j+1, and zero elsewhere. Indeed the x sequence before i repeats 3,0,0. From i it starts 2,0,1 then ones until j. From j the entries are 0,2,0 followed by repetitions of 0,3,0, truncated when the last starting position is reached. The q=3 case gives exactly F469's block.

For q≥6 count only pairs of cuts at circular distance at least three. No short arc can cross both. Hence m equals the sum of the two cut counts. Among pairs across this q-cut interval at most six have distance one or two. Inside the interval at least (q−3)(q−2)/2 pairs have distance at least three. Consequently

    R ≥ 2q(N−q)−12+(q−3)(q−2)/2 > 6n−5.

The strict inequality follows at 6 and n−5 and hence throughout by concavity. This contradicts the available remainder budget.

## The other two families

Here 3n−8≤D≤3n−6 and R≤n+15. The sum of arc lengths is 2n+3, so Σh_c≡1 mod 3, as independently noted by Sol compression470. If no ordinary triple appears three times then at least (n−3)/2 distinct cuts are starts of ordinary triples. Except at the at most three exceptional starts or at most three skipped positions inside exceptional arcs, each such cut has h_c=3−x_c in {1,2}. Thus at least w≥(n−3)/2−6 cuts have nonzero residue, where w counts all such cuts.

For pairs of cuts at circular distance at least four the mixed count is again the sum of the two crossing counts. A nonzero cut paired with a zero, or two cuts of equal nonzero residue, contribute at least one to R. Splitting the w cuts between residues one and two gives at least w(w−2)/4 pairs of the second kind. Discard at most 6w nearby pairs to obtain

    R ≥ w(N−w)+w(w−2)/4−6w.

For 8≤w≤N this concave quadratic exceeds n+15 at both ends for n≥32. Hence three copies of an ordinary triple must occur.

Remove those three events and groups. No other arc can cross the removed block, since to span three empty internal positions and include three outside members requires length at least five. All other short lengths persist. Inserting the block back splits its insertion cut into four cuts with identical behavior on outside groups. For old pairs the residue contribution is unchanged since the inserted block contributes zero or three mixed groups. The three additional copies of the cut each contribute Σ(h_c mod 3) over reduced cuts, since no outside short arc crosses the insertion cut. Therefore R increases by at least three, while D increases by nine. The budget 16n−25 rises by 48, so the shorter instance is also a contender.

Induction applies. An insertion cut cannot lie inside any of the classified blocks, since each internal cut has a crossing group. Thus only the stated aligned positions occur. Conversely an ordinary insertion into the five-event pattern increases the remainder by three and into the eight-event pattern by eighteen, using the cut residues in F467 and the two-short case above. This preserves their respective gaps to L₀.

## Attainability and incompatibility

In a five-event pattern ABC, ABD, ABE and CDE name the three-group sets of F467. CDE occurs at least five times using windows within the block. The first three sets combined occur at least five times, counting the duplicated suffix corresponding to a split after the first local event, or its reflection. Each set in the first class meets CDE in just one vertex. A triangle on CDE forbids all three others in a subcubic graph. If CDE is absent it loses five times itself. By F459 at least five extra reads are necessary.

For the eight-event block F469 forces at least three extra reads from its two overlapping pairs of required triangles and the four-group middle window. The relevant windows inside that block exist unchanged at every aligned location. Its two K4 menus attain this excess as shown there. Together with F467 for n=5 this gives the formula.

Python3.13.12 -B offline.py reproduces first.txt. 270906 charged units including replay. Inference unknown. The result concerns sums of conditional worst cases, without event knowledge at decode time, under the stated two-batch and concurrency restrictions. Next implement a growing layout with bounded recourse across residues.
