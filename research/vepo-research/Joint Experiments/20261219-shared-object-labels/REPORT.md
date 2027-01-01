# The same unavailable receipt can cover three different path losses

With one loose Git object absent, independently acquired path pairs distinguished `(unavailable, unavailable)`, `(unavailable, parse_error)` and `(clean, unavailable)`. For each of those three saved targets, the full native bundled response for both path orders contained the same missing-object diagnostic, no file receipts, zero parses and zero worker-pool creations. All six response payloads were identical after replacing the selected Delta ID with one canonical label. Each literal receipt retained its exact Delta ID. The two path requests and their order are recorded separately. They were the same for each comparison across targets.

| Dependence on the withheld object | First path alone | Second path alone | Both bundle orders |
| --- | --- | --- | --- |
| Both paths | Unavailable | Unavailable | Target unavailable |
| First path only | Unavailable | Syntax error | Target unavailable |
| Second path only | Clean | Unavailable | Target unavailable |
| Neither path | Clean | Syntax error | Complete file receipts |

A separate path-to-dependency map can name the applicable case. The native response without that map cannot determine which file failed, whether both failed, or whether a sibling parse error was suppressed. Reversing the path order does not recover that information on this fixture. No claim is made about all distinct-object faults or other Vepo observers.

All five SHA-pinned Vepo binaries agreed. Restoring the object recovered each complete baseline receipt exactly within each arm. The no-fault target includes one clean file and one with a syntax error. A fresh Sol reviewer specified the full-payload comparison before seeing outputs and independently replayed the clean pin. The runner compares every emitted payload field other than the explicitly renamed Delta ID. Base identity and exact Git object assignments are recorded alongside the raw syntax requests and responses.

This is a native boundary on the Algebra transfer that assumed each first failure supplies a stable name. A Git object identity serves multiple source occurrences. The per-path stream retains the path through the request without sacrificing the parser reuse observed in the preceding experiment. [Algebra transfer](../../I%20-%20Algebra/Outbox/20261219T085507Z-round3-transfer.md) · [Labeled syntax experiment](../20261219-r3-labeled-syntax/REPORT.md)

Replay from this directory with Python 3.13.12 and the pinned CLI. The output path must be absent.

```sh
vepo_shared_probe=$(mktemp -d)
python3.13 -B shared.py "$(command -v vepo)" \
  b617c102c754cc0fbef32deb6acfd5fa5ad96a3eb0ccc7239f01d3f78b4c66a6 \
  2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c "$vepo_shared_probe/shared.json"
```

The runner SHA-256 is `c8efc9e176280f601662705402b4faabc782270839457a4ded6944afab505dd5`. The adjacent round-three helper hashes to `e47104d84dd1ead4db82f857bad56e1c165c1d3464b936b271b690b2b876974c`. The evidence manifest SHA-256 is `7d3bc476544e3744490861e112b8c5bd0b1e3f2f624ce5cf9a0b0450a859bd04`. [Raw receipts](evidence/SHA256SUMS)
