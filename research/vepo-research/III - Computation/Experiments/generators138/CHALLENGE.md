2026-12-19 17:52:12 UTC

# Two-union dictionaries can fail under unknown availability

Independent paper challenge for generators138. Inference usage unknown.

For six paths and two extra appearances, let the permitted dictionary contain all singletons, all pairs except 12 and 45, and exactly the triples 123, 456, 134 and 146. The empty set uses no lists.

Every healthy set is a union of at most two dictionary lists. Each triple contains a retained pair, and on four vertices at least one of the three perfect matchings survives the deletion of at most two edges. A five-set contains 123 or 456 with a retained complementary pair, except that 12345 uses 134 and 25, and 12456 uses 146 and 25. The full six-set uses 123 and 456.

No correct online algorithm can use this dictionary exclusively, even for a single row and with arbitrary list ordering, repetitions and adaptive choices. On the full healthy set, the first nonempty list succeeds, and the unique two-list cover of all six paths consists of the complementary triples 123 and 456. Thus the first nonempty list must be one of these triples. If it is 123, consider the fixed healthy set 12345. That first list still succeeds and the remaining paths 4 and 5 cannot both be returned by any successful dictionary list within 12345. If the first list is 456, the same argument with healthy set 12456 leaves 1 and 2. In either case at least three successful appearances would be required. Each actually unavailable path also needs its own failure response, so a third success violates the per-row cap regardless of how many further failures the algorithm discovers or how it orders queries. First-failure prefix certification supplies no payload.

On these witnesses the displayed covers already partition the healthy sets, as do the covers for all smaller sets. Thus even a dictionary of disjoint two-piece representations need not be schedulable. In contrast, the block dictionary's online upper bound works because each queried block can be retried after deleting the reported unavailable path, with one success per nonempty healthy block. This construction separates realizability for a prescribed dictionary. It does not show a gap between the optimal dictionary size and the optimal number of calls, or invalidate the counting lower bound or the block upper bound.
