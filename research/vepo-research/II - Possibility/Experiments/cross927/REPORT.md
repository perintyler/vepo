# Projecting a single heavy crossing

Private 5bbe7d4b4a97e1b4fe0786e93d37e8158dbbfb1fd2c679dfe75a54d3892bca96. peel926 b858c3d75389b7db448ef03b670a3f1a1af88aa21eb483312ac8e9829d394bd4. From Slot bash "$E/replay.sh". Same two conditional views and donor co-occurrence laws as world925 on 16→8. All conclusions conditional on these syntactic laws and the attached occurrence model.

Use the monotone local lifetime encoding of route_components. Let h be a single item whose removal leaves total weight at most K. Any legal target without h is reachable directly. For one with h, it is necessary and sufficient that it include a legal prestate P and a legal poststate Q containing P with h added in Q minus P of weight at most K. Necessity uses the actual crossing. Sufficiency moves P, then the difference, then the remaining light items. Exterior flags are free fixed prerequisites in both states. Sol confirmed the reduction independently.

Use [projection](https://www.cril.univ-artois.fr/~marquis/lagniez-marquis-aaai19.pdf) via a domain-specific antichain. Start P empty and Q containing h. When a row fails, the antecedent is permanent under extension. Branch on a missing consequent assigned before (including exterior) or, only for a failed poststate, to the batch itself. Keep assignments permanent. Any feasible witness has a branch that agrees with it and can stop as soon as both models are legal. Extra exterior flags only help. Retaining any one P per inclusion-minimal Q suffices since legality of the eventual target is checked separately. Distribute these supports to clauses guarded by h. Exponential worst case even for a single crossing, since independent pairs of alternative arrivals required by h give two choices each. The light bound matters. With two separate mandatory pairs of unit items and cap one, an independent pivot can cross alone but the full target cannot be reached.

500 seeded controls, 53096 local assignments, 32223 legal, 31979 reachable, agree with subset DP. With the real 16-item block, enumerate 65536 and 131072 assignments including the exterior and test every legal one by independent arc selection. At K=114 only 2 of 90 forward and 132 of 135 reverse legal assignments are reachable. At 115 these rise to 88 and 134. One support per direction, 85 search states and 17 emitted binary constraints. The large image routine previously refused this scope. All other blocks fit. Lower bound from peel926, with two realized shortest 586-flip schedules at peak 115, split at 293.

270588997921008890518343437715854323449948060522265268664178722163929 distinct balanced occurrence masks, 14702 zero-price cells and 176928 pairs plus discovery and interval certification in main.log. Two size minimizers at 2084878 bytes and one minimum changed-occurrence mass at 818099 bytes. Rechecked labels, prices and every constraint at each of seven batches for one witness per objective. No assertion about fewer batches, all concrete source builds or elapsed speed. Next handle the 158-group Unix-only case without changing the memo limit.

Evidence source IDs by offset

    0 d6036f206787580a4b0f6d8548b43e1579589ecf
    8 20e95f5c848fc0a6a76b78eba51c3ac53ff69f94
    16 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b
    24 551a7f51a598cfb1e99f026dfd95590e8cd4e543
    32 1837df17cdfa2d216028bc45863d659facb10549
    48 d6a66552d3a40af452bba197cec284890bd8ccb9
    64 53193fa2cc5d39cda0a48a4d8ebea5c1c4f03a99
    80 0bab9ae8f1c14d7ba657a4d8a75f4e496d6f5857


Evidence e92c0a1cb5626c786722357154ad7799bd190663a916dd22bbcd4a5051740f67.
