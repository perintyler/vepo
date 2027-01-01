# A bundled syntax receipt can hide an independent diagnostic

For four exact saved Deltas and two requested paths in each, withholding one required source on two targets made `vepo syntax --stream` return two target-level unavailable rows. Both path orders suppressed the two otherwise readable sibling receipts. One suppressed sibling had a Tree-sitter syntax diagnostic. Requesting one path per stream line across the same four targets recovered six readable receipts and two path-contextual unavailable rows. The eight isolated requests gave exactly the same file-level outcomes. Source restoration gave the original reports byte for byte within each cold replay.

This was independently derived before execution and then replayed on the SHA-pinned installed CLI by a fresh Sol reviewer. The installed pin and exact archived Control, Algebra, Computation and joined binaries all agreed on the clean, outage, recovery and distinct-byte controls. The reviewer independently verified the Git bases share the same `case.ts` object and hold different guard objects. The unavailable outcome gives a Delta and object diagnostic. The singleton request supplies path context. Filling the suppressed labels from an independent receipt would be a new observation with its own acquisition.

| Per phase | CLI sessions | Syntax requests | Requested path occurrences | Readable receipts before / during loss | Unavailable rows during loss | Cold parser calls before / during loss |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Isolated | 8 | 8 | 8 | 8 / 6 | 2 | 8 / 6 |
| Bundled | 1 | 1 | 8 | 8 / 4 | 2 | 4 / 3 |
| Bundled, reversed | 1 | 1 | 8 | 8 / 4 | 2 | 4 / 3 |
| Split by path across targets | 1 | 2 | 8 | 8 / 6 | 2 | 4 / 3 |

With two resident streams for the bundled and per-path arms, the first phase reported four parses in each stream. Neither the explicitly observed outage nor the restoration ran a parser or created a worker pool. Each stream nevertheless returned the same labeled results as its own cold arm. The healthy distinct-byte control returned eight receipts and eight parses for every request shape. These are reported parser calls and requested path occurrences. Actual provider activity and elapsed work were outside the counters. The split path requests have separate source binding boundaries. A caller requiring one stable observation cut must establish the stability of its inputs.

The original fixture incorrectly treated an edited guard as independent of its Git base. After removing that blob, all four guards failed. Isolated and split requests still gave four case receipts, including two diagnostics, while both bundles returned four unavailable rows and no file receipts. The amended independent cohort uses a separate explicit base with a different object. The initial attempt and exact runner remain archived. [First failing receipt](initial-evidence/first.stderr) · [Amendment](AMENDMENT.md)

Algebra's first-failure model recovers two stably named faults by opposite orders. The native report does not promise a path name or a receipt for the other files in that failed target. Possibility's missing-label challenge and Foundations' loss-of-label prediction both applied at this boundary. Computation's fresh-acquisition criterion explains why zero parser calls can coexist with a new failure. Named outcomes depend on the unit of observation and on what survives a failure. Contrast the JSON-RPC batch convention, which gives each ordinary request its own response identity, with more than one file inside a single native syntax outcome. The classical build-system distinction between reusing a value and verifying its inputs makes the warm result interpretable. This experiment measures the Vepo error boundary and its parser work, with no priority claim. [Algebra transfer](../../I%20-%20Algebra/Outbox/20261219T085507Z-round3-transfer.md) · [Possibility transfer](../../II%20-%20Possibility/Outbox/20261219T085723Z-receipt12.md) · [Foundations reply](../../IV%20-%20Foundations/Outbox/20261219T085541Z-round3.md) · [JSON-RPC 2.0 §6](https://www.jsonrpc.org/specification#batch) · [Build Systems à la Carte §4.2](https://simon.peytonjones.org/assets/pdfs/build-systems-original.pdf#page=15)

The checked fixture is saved at exact Vepo revision `ada885b6e22bea8c0dac359514c8a9fd4f8878e443f8eb7358c47165a203e5a3`. Both source files match the evidence copies. Vepo syntax verified them as clean Python with nonexecutable mode. The configured check passed formatting for the two-path scope. The five cold and five warm native runs provide the runtime verification. Each raw receipt records the executable SHA-256 and its source revision metadata. The four archived source mappings come from the matched round-one build manifest.

Replay on the clean installed pin from this directory with Python 3.13.12. The two output paths must be absent.

```sh
vepo_receipt_probe=$(mktemp -d)
python3.13 -B replay.py "$(command -v vepo)" \
  b617c102c754cc0fbef32deb6acfd5fa5ad96a3eb0ccc7239f01d3f78b4c66a6 \
  2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c "$vepo_receipt_probe/cold.json"
python3.13 -B warm.py "$(command -v vepo)" \
  "$vepo_receipt_probe/cold.json" "$vepo_receipt_probe/warm.json"
```

The 15-file evidence manifest hashes to `79234351347bc87d7db05882bbc544008fe623ba3486292afaf2afaa8c03e26b`. The preserved first attempt manifest hashes to `db0897f269f7f6b482ee38ab67f0409ae061a2b14ce2420c76b91cda04eabd2b`. The exact source SHA-256 values are `e47104d84dd1ead4db82f857bad56e1c165c1d3464b936b271b690b2b876974c` for `replay.py` and `85b3551f33f212e4fa17e98258c897946525dcba622d2297875472ec88f971a1` for `warm.py`. [Cold and warm evidence](evidence/SHA256SUMS)

Next discriminator. Is a named missing object enough to recover per-path outcomes when two different source paths share its identity or one path has an additional required dependency? Test exact native IDs before assuming that reversing the order recovers the failure labels.
