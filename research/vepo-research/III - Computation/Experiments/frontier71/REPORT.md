# Discover transcript regions without enumerating the count grid

Vepo reference be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. Same two-run domains, parser, aligned supports and restrictions as axes70. Application of [DART](https://www.cs.purdue.edu/homes/xyzhang/spring07/Papers/dart.pdf) branch inversion with a specialized integer elimination kernel related to [Pugh's Omega test](https://www.cs.umd.edu/~pugh/papers/omega.pdf). The output is a symbolic family of first-issue formulas and unresolved domains. Explicit reporting, acquisition and authentication are separate.

## Traversal

Start with the entire count box and anchor (0,0). In each pending prefix region parse the scheduled witness. A guard failure leaves the entire pending region unresolved. Never infer that every member would fail. For a successful replay require the normalized varying predicate prefix, including answers. Under the deterministic state correspondence of axes70, operations between varying comparisons need no choices. At every subsequent varying predicate schedule the opposite branch if feasible with its prior prefix. Continue conjoining the observed decisions. Save the full conjunction and the issue projection.

Every point in the entering region either agrees throughout or has a first differing varying comparison. The latter belongs to one scheduled sibling. Thus children and the returned cell partition their entering region. Distinct successful probes have different complete decision transcripts. One probe per realized transcript is optimal when each certificate must use one observed transcript and coverage is complete. Unresolved regions contribute no successful leaves and can hide additional feasible paths. This proof depends on the previous full-path guards. It would need revision after merging internal returns as in local67.

## Feasibility

After compression into eight directions substitute x = 2t + r for each parity. Every bound involving y divides by ±1 or ±2, so rounded y bounds are affine in integer t. Intersect the x interval with all lower-versus-upper comparisons. Each yields one interval or a constant condition. At most 49 pairs per parity. For any surviving integer t choose the maximum lower bound. This avoids integer gaps missed by real feasibility.

If the witness violates an exclusion at projected value b, split into ≤ b−1 and ≥ b+1. Sol's proof in CHALLENGE.md bounds this kernel work by 1 + 2 min(G,H+3P) calls for one feasibility problem, with G initial slab lattice points, H distinct excluded lines and P nonparallel pairs. Every split witness has a distinct sign pattern with a zero. At most H+2P open line segments or rays and P intersections supply those patterns, counting a line without crossings as one piece. This is a Lean candidate along with the parity elimination and prefix partition. Count arithmetic in words big enough for the fixed slopes, shifts and coordinates, and expected constant-time hole set queries. Immutable set copying on insertion can add linear work per hole. The Python driver also copies a prefix of length at most trace length per feasible sibling. Parser time, setup, refusals and output remain. Without holes there is constant feasibility work per new varying decision, independent of the number of grid points. There can still be as many transcripts as points.

## Checks

2500 randomized small conjunctions against brute force. Parallel holes excluding every sum below 512 on a 256 by 256 width box required 513 kernel calls, 25137 lower/upper pair tests. The real cases had no hole splits.

Replayed axes70's 2500 direct cases. All 2382 covered results agreed and every small count pair had exactly one certified or unresolved region. b4 had four refused prefixes covering 26 requests, b12 one covering 92. This costs 153 attempts instead of axes70's 150. Across small cases the solver made 3631 queries including immediate rejections and 7631 lower/upper pair checks. For complete cases alone the cached lexicographic grid strategy made 5977 scalar direction checks. This is not a uniform win.

On the separated width 420 and 460 example, 194081 possible count pairs led to 37 parses, 1167 sibling queries and 2403 pair checks. A lexicographic grid traversal with a list of previously learned cells took 6578984 membership attempts and 9311207 scalar projections. It gets the right cell for free on each miss, stops testing on any failed direction, and is a strategy comparison only. A scanline algorithm could also skip points. At widths 40 and 50 the separated family used 102 parses, showing fragmentation need not grow monotonically. Three wide families at each size received forty direct checks each. The frontier never needs the separate validation grid. Wide coverage away from direct samples rests on the conditional proof.

## Replay

Python 3.13.12, D from serial54 and S from axes70. Run python3.13 -B test.py "$D" "$S" with the frozen axes70 folder adjacent. Compare to first.txt. Two byte-identical passes each using 2860 direct calls, 1100901 log messages, 388 symbolic calls, 200036 generated steps and 248710 score operations, including refusals. No new compilation. Rows after the kernel checks give family, widths, samples, attempts, refusals, unresolved requests, solver calls, parity calls, pair comparisons and cached grid counts or None. Next quantify how much dependence remains when the observer sees only the diagnostic.
Evidence manifest SHA-256 459da031264f89fa39b934b882243d282d6c990352a05b7aebb5b01dd7548425.
