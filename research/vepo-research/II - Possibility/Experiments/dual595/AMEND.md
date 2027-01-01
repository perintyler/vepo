2026-12-20 13:42:32 UTC
Unified OR diagram hit the node guard. Instead optimize by choosing one prime clause per predicate, deleting all its non-singletons. Record propagation by subset containment, split and branch on unfulfilled clauses. Keep the same bounds. Test against brute force. Forecast fewer than 100 deletions for payments.
