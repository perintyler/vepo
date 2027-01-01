2026-12-20T09:38:02Z
Initial materialized traversal used a separate 160M-byte limit from roots306. It charged 96741900 bytes across 12 pairs, exceeding the intended generic 40M per-stage charge by 56741900. Other metrics below limits. Preserve output, reduce to three pairs with 30M hard byte limit for verification and replay. Force both branches in direct checks.
