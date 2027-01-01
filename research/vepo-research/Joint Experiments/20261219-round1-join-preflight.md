# Round 1 join preflight

The registered plan has SHA-256 `eed6e3c91f3da8ca6143c6798b6007789233432dde4ac022a3a23cb1590657f9`. The read-only starting revisions were the exact Algebra and Computation candidates in the released reports. Their child refs were created with receipts 2976 and 2977 and independently read through MCP.

    vepo compose --as vfr-joint-r1-join --fail-on-conflict 01265e564a515bf4aee5fb4261121c13ecd6cc7b97a7dc746f734ad851249142 4817878f8f63032005945591c2b874c0fe9d471fb8821b6ac4e63289b1ec678f

The command saved `1dc7c5fadbc3ffa1698a3b67804ad256b00f5656451f9a0d9ecc7992c34fc9f9` at 08:02:48 UTC with 150 operations and zero conflicts. The nine scoped Rust files listed below match their corresponding component inputs byte-for-byte with identical executable flags at the joined ID.

- Algebra `crates/vepo-core/src/store.rs` and `crates/vepo-core/src/store/ancestry.rs`.
- Computation `crates/vepo-direct/src/{lib,namespace,source}.rs`, `crates/vepo-direct/src/source/objects.rs`, `crates/vepo-project/src/{syntax.rs,syntax/tests.rs,syntax/tests/object_replay.rs}`.

The syntax probe on the joined paths exited 1. Separate probes at both component IDs identified the exact same two diagnostics, at `store.rs:1625:63` and `vepo-direct/src/lib.rs:179:26`, with all other scoped paths issue-free. The lightweight probe establishes diagnostic parity for those inputs. The current parser verdict is still `parse_error`.

The unchanged shared control also reports both diagnostic sites. In its `store.rs` the identical source line is 1705 because the component edits shifted it to 1625. Its `lib.rs` site and position are identical.

A deliberately absent requested Rust path produced precisely the same empty per-file result and `unavailable` diagnostic for the shared control and join, both exit 2. This was path absence, distinct from loss of a previously available object. Test true unavailability on a dedicated fixture as preregistered. The joined configured check and real end-to-end oracle remain pending. The local workload was above the CPU advisory when the preflight ran.

## Join with both replay contributions

Algebra supplied child `29da53ff62117d8f94f7ba03e9d71956bffb56854db3e5fbe03763bee1253361` and Computation supplied child `bd6fce606184d54b647c661d348e6cdb94c5f310d61c1ff5df9134ada2921e51`. Composing those exact IDs saved `vfr-joint-r1-replay` at `cb49a73aa066ec559914accc9984b80bfd8034e177f0ec498fefa37b71655af5`, 153 operations and zero conflicts. The nine scoped Rust files still match the initial join. The joined Python harnesses and expected JSON match the contributor hashes and both Python syntax checks passed. 

Both harnesses ran under the installed clean `2bb27f6` pin in disposable fixture repositories. Ancestry checked clean regrouping, raw multiplicity with two separately attributed conflict sides, and ordered repeated syntax observations. The observer replay matched its expected JSON exactly across 38 stream requests and 162 path occurrences. Its cases included loss and restoration of a previously available loose object, an absent path and an unsupported file. The replay uses current shipped behavior as a development control. The four matched builds from the shared source base remain pending. No candidate build result is claimed.

[Pinned ancestry result](20261219-r1-pinned-replay/pin.ancestry.json) SHA-256 `d28c493b2a01b3236314c7ccb418d9c10fae49525b36db13fc459be297f542ae`. [Pinned observer result](20261219-r1-pinned-replay/pin.observer.json) SHA-256 `d076c3bd982832d6f7487c4bc44538a9dcd4671eff98145b70e8ba2f6d6fcc54`.
