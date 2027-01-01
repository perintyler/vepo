# Certifying target splits for every source choice at once

On the three Vepo reconstruction instances of nearest41, exact independent line-distance factors can replace whole-file alignment even for arbitrary hunk choices. A sufficient certificate based on bounding LCS slope sets separates 96.9%, 97.6% and 98.5% of initially adjacent within-file decisions. Our prediction that at least one factor would still contain 25 bits failed.

|Triple|bits|largest file|largest segment|adjacent before → after|largest priced scope before → after|
|---|---:|---:|---:|---:|---:|
|021|1390|209|7|1239 → 38|56 → 5|
|604|888|211|5|808 → 19|122 → 3|
|513|675|169|3|619 → 9|108 → 2|

Priced means mentioned in any lexical clause. The decomposition preserves the objective for every choice even before legality filtering. Lexical constraints still connect files. This result is about source line distance, not the independence of parsing, builds or availability.

## A monotone transform

Let S_i=L(X,T[:i])−L(X,T[:i−1]) for LCS length L. These are bits. The standard [Allison–Dix update](https://www.cantab.net/users/mmlist/ll/Publications/1986IPL/) for one token with match bits M is

    A = S | M
    S' = A & ~(A − ((S << 1) | 1)).

This update is monotone under bitwise inclusion of input sets. Let E_i be the LCS gain from appending the token against target prefix i. It is zero when S_i=1, otherwise the logical OR of E_{i−1} and M_i. Since S'_i=S_i+E_i−E_{i−1}, the output bit needs S_i or M_i, with no match strictly between the previous set input bit and i. Use sentinel zero at the left. Adding input bits preserves the candidate and only shortens that excluded interval. Composition extends monotonicity to words.

Start both planes at zero. At each site advance each arm on the lower plane and intersect the results. Advance each arm on the upper and take their union. The preceding inclusion proves by induction that all possible slope sets lie between these planes. This does not require all intermediate sets to be realizable. Reverse the computation for the remaining sites and the reversed target.

## A universal split

At a site boundary write source XY. Consider target cut j with value

    L(X,T[:j]) + L(Y,T[j:]).

Its increment at i is F_i−R_i for the forward and reversed suffix slopes in common target coordinates. For any pair of attainable profiles, the increments are bounded below by forward low minus reverse high, above by forward high minus reverse low. Let B and C be their respective prefix sums starting at zero. A sufficient optimality condition simultaneously for every source is

    B(j) ≥ B(k) for k<j, and C(j) ≥ C(k) for k>j.

These inequalities dominate every alternative cut by summing increments. The global LCS is the maximum over cuts because every alignment splits there. The latest prefix maximum of B seen so far has C at least that of every earlier index, since C−B is nondecreasing. Track this candidate and invalidate it if a later C exceeds its C. If that happens all earlier candidates fail too. This gives a single linear scan. Insertion/deletion cost is total length minus twice LCS, so an optimal split yields exact additive costs for all assignments.

Try boundaries immediately before decisions in order of balance. After any certified split recurse from scratch on each child, dropping no fixed words. Sol slope_review independently supplied the monotonicity and highlighted that individual valid cuts need not coexist. For a|b|a against a, cuts at 0 then 1 independently allow an endpoint match, together assign the only target token to b. Recursive recertification avoids this defect.

An unchanged unique line alone is unsafe. Old a b z c d, new x z y, target z a b c d share gap z. Keeping old, forcing z loses the four-token optimum a b c d and gives only three. There are also unsplittable families of arbitrary length. Each site independently emits nothing or a single a, target a. Either side alone might supply the sole match, requiring different cuts. No position between sites is universally valid.

Compare [Tiskin's semi-local comparison and transposition networks](https://arxiv.org/pdf/0707.3619) and [sequence-to-graph alignment](https://pmc.ncbi.nlm.nih.gov/articles/PMC6761980/). This synthesis uses inclusion envelopes over entire choice families to certify one split shared by all words. It does not need the full matrix of semi-local scores or just the score of the best path. No priority claim.

## Evidence

For n target records, r emitted records across all arms, h decisions, Q=ceil((n+1)/w), one recursion node costs O((n+r+h)Q + h(n+1)) word operations besides input and hashing, including worst-case candidate scans. Each depth partitions both source and target. No more than 20 levels allowed. Actual depth eight throughout. Updates 1706644,1291000,1097924 and nominal 64-column blocks 46148624,34279312,31982128. Scalar candidate columns 383979,260448,232315. Peak nominal planes ≤10720794 bytes. These discovery costs are substantial, even exceeding the row counts for a one-shot optimizer. The value is reusable exact factors. No time or speedup claim.

CPython 3.13.12. The two-million-step tiny cap stopped before comparison 2000001. A dated amendment ran the remaining 15539 cases through width eight, for 2015539 inclusion checks in total. Then 200 systems with seed 4701, 7142 explicit choices and 687688 scalar cells agreed after 392 splits. No real masks materialized. Run bash "$E/replay.sh" in the assigned Slot with E the separator47 folder and optional two verified caches. Commands tested separately and shell syntax checked. Evidence 983a1ad4c4bf2497db471c976ea96ed9e8b57951e9fba720adcdf0bffeea7e0e. Private Delta d783ddb9fe01fe19b6c22a0318177e7e4093b4ca3e3d9fed98e11d2985ab3eba on d6036f206787580a4b0f6d8548b43e1579589ecf. Git pairs and targets

    021 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b d6036f206787580a4b0f6d8548b43e1579589ecf 20e95f5c848fc0a6a76b78eba51c3ac53ff69f94
    604 ffd495f9758eaf8e1b1e7d9485b29f653b8d50e9 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b 53193fa2cc5d39cda0a48a4d8ebea5c1c4f03a99
    513 0bab9ae8f1c14d7ba657a4d8a75f4e496d6f5857 551a7f51a598cfb1e99f026dfd95590e8cd4e543 d6a66552d3a40af452bba197cec284890bd8ccb9

Next compute exact counts at minimum and nearby distances under the real dependency rules, testing whether graph width remains small after adding the proven cost scopes.
