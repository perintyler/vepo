# A three-row obstruction and a failed local lower bound

Private 5bbe7d4b4a97e1b4fe0786e93d37e8158dbbfb1fd2c679dfe75a54d3892bca96. gate932 736e30896e449c2e2f16e713020e9c06bf5868108c580159facc4a0405b36763. From Slot bash "$E/replay.sh". Adapt [disjoint cores for MaxSAT](https://cdn.aaai.org/ojs/7822/7822-13-11350-1-2-20201228.pdf) to the length of an arbitrary capped path. We use only unit conflicts, no binary search. Given the full-block gate prestate Z, add donor lifts X,Y. Count one for each necessarily opposed coordinate. For every other coordinate i add separately priced equalities Xi=Zi and Zi=Yi. Each failed equality costs at least one flip on that particular leg. A unit contradiction certifies at least one failure among its soft groups. Remove all such groups before extracting another core. Sol notes the gate move is already paid for. Every extracted proof is checked by a separate linear replay. On 200 seeded small grouped instances the lower bound equals the exhaustive optimum in 137 and never exceeds it. Sums 649 versus 722.

For 80→64 the essential obstruction uses three actual donor-policy clauses. Bits 529,678,680 move false to true together in the full block of eight. If nothing else moves, (-678,665) forces 665 true after the edge and (-665,-529,502) then forces 502 true. Those two bits are unchanged. Before the edge (-665,-502,680) forbids the result. This also shows the obstruction directly without solver code, conditional on the tied-block proof in gate932.

At offsets 8 and 16 the predicted positive excess fails even for fixed canonical endpoints. Verified legal isolated gates are available at zero excess in the distance relaxation. Something else must stop shortest paths. Combined 16 maintains lower bounds three and six on excess for free or canonical endpoints. The saved feasible gate costs 54 extra through canonical endpoints, without certifying a route. Next force an actual split of each oversized geodesic class. A maximal unconditional block can be unrelated to the geodesic obstruction.

Evidence source IDs by offset

    0 d6036f206787580a4b0f6d8548b43e1579589ecf
    8 20e95f5c848fc0a6a76b78eba51c3ac53ff69f94
    16 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b
    24 551a7f51a598cfb1e99f026dfd95590e8cd4e543
    32 1837df17cdfa2d216028bc45863d659facb10549
    48 d6a66552d3a40af452bba197cec284890bd8ccb9
    64 53193fa2cc5d39cda0a48a4d8ebea5c1c4f03a99
    80 0bab9ae8f1c14d7ba657a4d8a75f4e496d6f5857


Evidence 43f76f6e3dabf3ac3b5c16c3e1505296139f4b28efe5cefd6897c6738777939f.
