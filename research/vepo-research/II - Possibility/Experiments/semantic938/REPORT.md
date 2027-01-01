# Global progress equivalence by counterexample refinement

Private 5bbe7d4b4a97e1b4fe0786e93d37e8158dbbfb1fd2c679dfe75a54d3892bca96. tight937 34781844c4a0d0d88af40e6c646cda468d0620b1f0b542d0253455b04b08a266. From Slot bash "$E/replay.sh". Adapt [SAT sweeping](https://people.eecs.berkeley.edu/~alanmi/publications/2008/iwls08_seq.pdf#page=2) to the forced changing part of a transition between observations. The initial groups are proved signed-equivalent by closure. Compare progress relative to the first endpoint. Group all representatives into one potential equivalence bucket.

Take two representatives in a bucket. A model of the hard formula with opposite progress splits every bucket according to its values. If neither orientation is satisfiable, merge them. Store separating models as bitsets. Potential equals representatives minus nonempty buckets, drops by at least one per pair, so from m initial groups at most m−1 pair queries, each up to two possibly exponential model searches. No merge on unknown. By induction separation is permanent and merges preserve signed equivalence. On termination this is the exact partition of the opposed coordinates. Sol independently derives the potential. It cannot certify routing by itself.

All 1792 three-bit endpoint cases agree with exhaustive truth tables. Donor-only 80,8,16 use 149,235,428 pair queries on 163,265,483 initial groups and leave the groups unchanged. A largest tied block fails to have a gate at 80 as expected. Joint sixteen uses 421 pairs on 473 groups, versus 111628 pairs for an uncached all-pairs scheme. 546 orientation calls, 420 separating models, 7490474 model test literal charges including the gate attempt. One merge 156 with 68. Largest class now 43, followed by 31 and 22. The requisite isolated gate for the 43 class has no model, hence the true peak is at least 44. Next compute the least extra members needed for that crossing and assess global attainability.

Evidence source IDs by offset

    0 d6036f206787580a4b0f6d8548b43e1579589ecf
    8 20e95f5c848fc0a6a76b78eba51c3ac53ff69f94
    16 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b
    24 551a7f51a598cfb1e99f026dfd95590e8cd4e543
    32 1837df17cdfa2d216028bc45863d659facb10549
    48 d6a66552d3a40af452bba197cec284890bd8ccb9
    64 53193fa2cc5d39cda0a48a4d8ebea5c1c4f03a99
    80 0bab9ae8f1c14d7ba657a4d8a75f4e496d6f5857


Evidence 081e6f8b220bd4ed3778158ccc887de071602228c90be6e7d04c5b5bc10ae349.
