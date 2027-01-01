# Minimum legal crossing of the joint block costs 46

Private 5bbe7d4b4a97e1b4fe0786e93d37e8158dbbfb1fd2c679dfe75a54d3892bca96. semantic938 6ab57087d679a327d7d86161663500ec5b0756abc5b2928c52695d149fc19cb5. From Slot bash "$E/replay.sh". Two hard copies pinned oppositely on the tied block. One soft equality per remaining physical coordinate. Apply [core reasoning](https://cdn.aaai.org/ojs/7822/7822-13-11350-1-2-20201228.pdf) in a bounded iterative deepening search. A core forces a failure. Branch on which equality is allowed to fail. At a node needing additional disjoint core payments beyond remaining capacity, prune. This is complete by following actual failed equalities, never dropping any others on that branch. Sol notes propagation alone cannot certify a positive answer. Use full bounded model search if propagation is silent, falling back to all retained equalities as a core after exact refutation. Abort on unknown. A feasible isolated crossing can still be off any path from the actual donor.

369 exhaustive controls with 82 requiring extra changes. At 80 the necessary eight-change block can cross with additional bit 665, agreeing with cores933. At 16 joint, disjoint conflicts on (801,887), (61,137), (1246,1297) require three extra physical changes. An edge moving 801,61,1246 with the 43-block is legal. 16 propagation rounds, 119716 scan charges and 64 final model nodes. Hence every path has peak at least 46. Next try to extend the edge to both observations and minimize conditional length.

Evidence source IDs by offset

    0 d6036f206787580a4b0f6d8548b43e1579589ecf
    8 20e95f5c848fc0a6a76b78eba51c3ac53ff69f94
    16 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b
    24 551a7f51a598cfb1e99f026dfd95590e8cd4e543
    32 1837df17cdfa2d216028bc45863d659facb10549
    48 d6a66552d3a40af452bba197cec284890bd8ccb9
    64 53193fa2cc5d39cda0a48a4d8ebea5c1c4f03a99
    80 0bab9ae8f1c14d7ba657a4d8a75f4e496d6f5857


Evidence 5c1723e4277fc67970616e3a93fb30f1ac0573f8f7d4a6b6087bcb170e872fdd.
