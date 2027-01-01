# Exact repair price with adaptable center

Saved d361a88c04521d12594009694683aefa0fb05cfe1ccb5e5d0cb96d651a6436d3, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence a3ddc1e7b16499e9b6d7ce2607e30d17f31d6f43a3dc458f71e1ff25e98525d9. F442 model, m≥2. Given all F439 outputs, keep their coloring and allow the F441 path to choose its central lane. The exact minimum expected additional binary partner-pool probes is

    3p−r+s,   N=(3m)!/(6^m m!),   p=3^m/binom(3m,m),   r=(m!)²/N,
    s=2((m−1)(m−2))³((m−3)!)²/N for m≥3, else zero.

All probes can be asked together after coloring. Conditional optima below are means over uniform input partitions in each response class. Exactness is required on all inputs.

## Certificates

A displaced site and a differently preferring displaced site cannot be partners. A displaced site also cannot be grouped with a later winner of its own preference. These two tests suffice to achieve the optimum. Count displacements per preference, equivalently arrivals of displaced sites at each lane.

If all three counts are positive with at least one above one, the F442 circulation proof gives a pair of exclusions with different center endpoints. If exactly one count is zero, its lane is exchangeable over the other pairs so some question is required. Displacements between the two remaining lanes supply one exclusion. One probe on another center endpoint suffices for the other edge.

When all counts are one the three transfers form a directed cycle. If any displaced site precedes a winner of its preference, take that winner's lane as center. Use the exclusion between these sites and the center's displaced member with the remaining lane's displaced member. Otherwise the displaced sites are the last of their preferences. No monochromatic triple can occur. There are three two-against-one triples and m−3 rainbow triples. Winners of each preference can be permuted arbitrarily without changing the reports. Each displaced site meets winners of both other lanes, and each pair of winner lanes occurs in one of the three two-against-one triples. Thus the only certifiable exclusions across lanes join displaced sites. The unique displaced member of any center lane cannot serve both addresses. Exactly one question is needed. The event has probability s since each of the two directed cycles fixes the losers, two distinct winners per preference fill its double and singleton roles, and the remaining winners admit ((m−3)!)² matchings.

## All winners

This event has probability r. With no displacements the conditional input is uniform over rainbow partitions. F441's mean lower bound two persists with a free center. For m=2 any output still identifies the entire partition. For m≥3 the only point to extend in that [decision-tree](https://homepages.cwi.nl/~rdewolf/publ/qc/dectree.pdf) argument is two prospective layouts with different centers after removing an early terminal cell. By F441 the removed cell forces a pair e and excludes at least one third site. If both proposed layouts require e absent, put e with a forbidden third site. If neither uses e, one uses another pair of its type since their centers differ. Combine that pair and one of different type from the other layout. If exactly one uses e, take its other pair, which uses a different site of its center color, together with a pair of a different type from the other layout. In both latter cases the two prescribed positive pairs can be completed avoiding e. Indeed two different types impose one position each in two independent bijections indexed by their common color, and at m≥3 only an explicitly prescribed pair or the two ends of a forced common triple are unavoidable. This gives common failure outside the removed cell, as independently shown by Sol exact443. The rest of F441 applies unchanged.

Exactly one zero count has probability 3p−3r. Adding s and twice r proves the result. No assumption that a later layout can alter lane assignments.

## Evidence

Python3.13.12 -B corrected.py reproduces second.txt. All classes through m=4 checked using the union of possible partner edges. At m=4 the 15400 inputs split into 8560 needing no probe, 6264 needing one, and 576 in the two-probe class. All pairs of different-center layouts checked at m=3 against the possible early-cell shapes. The first draft missed an import, preserved with the pre-run pruning bound correction. 413694 charged units including replay plus at most 1000 for that attempt. Inference unknown. Next implement a linear-time placement using these certificates.
