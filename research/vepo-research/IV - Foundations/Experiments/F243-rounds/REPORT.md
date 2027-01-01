# Two rounds buy linear work. A third can remove a constant overhead.

Use F242 ordered lists on independent copies, exactly z zeros among n positions, fixed z and n growing. Each round all lists are chosen before observing any answer from that round. Each list is inspected through its first zero or exhaustion. Work W counts positions inspected, including repeat inspections across lists. No cancellation within a batch, no setup cost. Optimize deterministic worst case with at most r copies in total. The [cascaded testing model](https://arxiv.org/pdf/2405.17917) motivates these questions. F242 establishes the exact-cardinality reduction and the single-batch bounds used here.

## Threshold for bounded copies

In B rounds the minimum is z for z≤2B and Θ_z(log log n) otherwise. The exact upper bound peels two ends of the remaining interval in parallel by opposite orders, using a single forward scan for the last odd zero. The inspected portions of each interval are disjoint so total work is at most n. F242 gives the z lower bound even sequentially, and the one-round logarithmic-in-log upper bound for fixed z.

For the other lower bound maintain a candidate set and the number of zeros still free to place inside it. The rest is fixed. In each of t lists in a batch discard known nonzeros, truncate before any known zero, and complete to a full order on the candidate set. A full-order first hit determines the original outcome even if it lies beyond truncation. Use monotone extraction repeatedly to keep a subset of size at least N^(1/2^t) from N candidates on which all orders run forward or backward relative to one base order. Fix the two endpoints as zeros, discard all outside the subset as nonzeros and keep the interior free. All outcomes are fixed. With fewer than (log₂ log₂ n)/2 total copies, each round retains at least n^(1/2^r)−2B candidates by the end (taking a fractional power reduces a nonnegative additive loss up to an integer allowance). This tends to infinity. At z>2B there are distinct completions. The argument permits adaptive choice of later batches.

## Work theorem for two rounds

For fixed z≥5, r≥C_z log log n for a sufficiently large constant and log r=o(log n), set h=min(log log n, log n/log r). Then

    min W = n + Θ_z((n/r) h).

The subpolynomial restriction ensures h tends to infinity. No polynomial-budget extension is claimed. At r of order log log n a positive fraction beyond n is compulsory. At the same order of copies a third round permits n+o(n).

For the upper bound split into floor(r/2) nearly equal blocks and scan each once in parallel. The uninspected U is contained in at most z suffixes and has size O_z(n/r). The number of zeros remaining is known. Give the second round the F242 design on U with the remaining budget (or opposite scans for two, one scan for one). One may pad to an upper bound on |U| with known nonzeros. This costs O_z((n/r) h). With three rounds at r of order log log n, use a first screening with Θ_z(log log n) blocks then apply the linear two-round upper bound on the residual, padding to O_z(n/log log n). Total is at most n+O_z(n/log log n) with sufficiently many copies in the constant. Even with unrestricted rounds at least n−1 inspections are necessary in worst case by answering z−1 zeros then nonzeros on distinct queried positions until only one position remains.

## Why two rounds pay extra

The central step is a dichotomy for the **first batch**, evaluated also on hypothetical inputs of just two zeros. For all sufficiently large n, either some genuine z-set costs at least (1+c_z)n first-round inspections, or some pair of zeros leaves at least c_z n/r distinct positions untouched, for a fixed c_z>0. This concerns r≥1 and n/r tending to infinity.

Proof by contradiction along a sequence with worst first-round cost ≤n+o(n) and every pair leaving o(n/r) untouched. Total first-round list length L is O_z(n), by averaging over uniform z-sets as in F242. Assume lists omit internal repeats, which never help. A uniform pair leaves o(n) positions untouched. We first show its **expected** inspection cost is at most n+o(n), despite the pair having the wrong cardinality.

Fix ε>0. All but εn items have degree at most K=O_z(1/ε) by the length bound. Declare lists of length ≥δn long for δ=ε/K. There are at most M=O_z(1/δ) such lists. Classify low-degree items by absence or position interval of width at most εn/max(1,M) in every long list (round down to an integer). There are finitely many classes independent of n. Except on fraction ε+o(1) of pairs, the first member of a random ordered pair belongs to such a class of size at least z. Add z−2 more distinct members of that class avoiding both originals. Every long list loses at most one interval width, and short lists lose at most (z−2)Kδn in total. Thus the pair's cost exceeds the extended input's cost by at most O_z(εn). Exceptional pairs cost ≤L. Sending ε to zero proves the assertion.

So the expected number of repeated inspections beyond first visits on a random pair is o(n). It follows that all but o(n) positions x have both probability of being missed and probability of being inspected more than once tending uniformly to zero (use a vanishing threshold larger than the square root of the mean error). For each list containing x form the set A_i consisting of all positions except those strictly before x in that list. The visit to x happens exactly when both zeros are in A_i. For any fixed degree bound K₀, at a typical such x with degree ≤K₀ the sets A_i have pairwise intersections of size o(n), since two zeros in an intersection cause a repeat. Writing a_i=|A_i|/n gives

    sum a_i ≤ 1+o(1),    sum a_i² ≥ 1−o(1).

The first inequality follows from inclusion and exclusion with bounded degree, the second from covering almost every pair. Thus one a_i is 1−o(1) and every other one is o(1). Each extra occurrence must lie among the last o(n) slots of a list of length at least n/2. There are only O_z(1) such lists. Choose K₀ large enough that at least three quarters of all positions have degree ≤K₀. At least half of all positions therefore have degree exactly one for large n. Some list contains at least n/(2r) of these unique positions. Put the two zeros at the earliest two of them. All later unique positions there are untouched, a contradiction. This proves the dichotomy.

Take the second case and let u be the number untouched. Round one has already spent at least n−u. Place the remaining z−2≥3 zeros arbitrarily among those u positions, holding the pair fixed. All round-one results persist. In round two delete known positions and truncate before a fixed zero. This can only reduce inspections and preserves all useful outcomes. F242 forces Ω_z(u h) inspections on a completion, since u≥c_z n/r=n^(1−o(1)). Subtracting u is negligible. The first case already gives the necessary lower bound since h=O(r). Sol leading243 independently derived the second-round cost for three remaining zeros at logarithmic-in-log budgets and isolated the need to force this residual. The pair extension above addresses that obstacle.

## Reproduction and scope

Python 3.13 -B rounds.py checked 487581 families or transcripts. On six positions and normalized triples of distinct full orders, the minimum maximum untouched count over blocker pairs was one, and the minimum maximum pair cost was eight. These small values illustrate the lemma without proving an asymptotic constant. The two-round examples use separate suffix plans with all bit preferences needed to put each actual member first (the code uses one mask per member). On n=24, z=5, five blocks used at most 13 lists and 37 visits. Two blocks used at most 24 lists and 198 visits. Opposite-end peeling met z copies and at most n visits in all tested cases. Inference unknown. Saved 156cbb1736610cbad3306e7380734bf4d351713043ea17774c166f245c7555d0, base d6036f206787580a4b0f6d8548b43e1579589ecf unchanged. EVIDENCE.sha256 digest 6600373073a278372c6485540921272be6d297b13cce6090717d17faf14f95a3.

These results concern abstract copies and inspection counts. Realizing the protocol in F241 would require reproducing an unknown hidden state across copies. Next implement a verifier that separates exact-cardinality recovery, prior misspecification, and disagreement about the response model.

