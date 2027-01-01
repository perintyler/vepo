# Independent paper challenge for guard99

UTC 2026-12-19T15:48:42Z. Inference cost unknown. Evidence limited to the guard99 plan and fault98 report under the research charter. The traces below are predictions for review.

The possible set must overapproximate the identity of every reusable view on the exact MCP connection that will handle the next request. A fresh exclusive connection can start with an empty set if it has no preloaded view. For an attempted A, any outcome leaving the server state uncertain must preserve the old set and add A. A successful native or fresh CLI fallback says nothing about the original connection's view. The identity must cover all paths within a view. Caching an A/path response is enough to taint A even if an intervening route serves a different A/path request.

## Adversarial trace

1. Read A/path on the exclusive MCP server and populate its file cache.
2. Withhold A/path's backing blob in the disposable fixture. Send exact B through the same server and force a failure before it can replace the A view. A client-visible failure whose position relative to view replacement is unknown must be handled the same way.
3. Serve C on a fresh CLI or native route without touching the original server. Request A/path again. The expected verdict is unavailable. An unguarded original server retaining A may return the original correct bytes. A client tracking only the last attempted or last served identity can mistakenly route A back to that server.
4. Restore A's blob and require success on the same pin. Withhold it again and require unavailable. This catches memoized availability verdicts and implementations that clear A after the first fallback failure or repair.

If the fixture can produce only a B failure after view replacement, record that distinction. An unguarded failure on the final A would then give no evidence that the client retained the previous possibility. Also challenge the reverse history on paper. If B takes over and fills its cache before the client discards its response, B must be considered possible even though the caller observed failure. A missing B blob on the next B read then makes the difference observable.

## Conditions on the remedies

A successful exact B response can collapse the possible set to B only if the original exclusive server has a single reusable view and B reliably installs or confirms it. The post-B observation in fault98 is consistent with this invariant. That observation alone leaves the invariant unproved across request paths and errors. Serialize the route decision, request and state update for that server. If a timeout can leave an operation outstanding, drain it or replace the connection before depending on a later response to establish the view state. A late operation must have no way to recreate A after the state has collapsed to B.

Fresh CLI acquisition should independently establish availability for the requested pin and path under the verified mode and setup digest. Its result must control that request's report, including the unavailable case when historical bytes still exist in cache. The dedicated syntax stream needs a fresh availability verdict before serving memoized syntax on every request. The fault98 repair trace permits parse reuse after availability is re-established. Compare complete reports on guarded and independently fresh routes, including status and recipe-dependent fields. For an altered recipe path, keep the pin fixed and give the old and new paths distinguishable outcomes so a replay of the prior report is detectable.

These remedies can establish retrievability at the independent acquisition point. A storage change after that point falls outside the witness. Count fresh acquisitions even on failures and restorations. In the singleton-rename control, compare the retained work savings with the independent route under the same successful workload, so a policy that falls back for every request cannot claim a client-level gain solely from a lower parse count.
