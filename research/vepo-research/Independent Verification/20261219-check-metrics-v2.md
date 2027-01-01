# Independent check-metrics v2 replay

Exact check script revision `6d0fb33175480056c054ff8127a03e80fc442e97ccba5899aa8b425a7b372cde`, Vepo content digest `8bb88a9b70f8a1fc8e34fd8377db351945f4727bc5a452b177f3586dc88ee635`. The fixture used the upstream crate selector at `2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c` and a mock Cargo with one workspace crate. A mock cleanup command always exited 24. It ran in private temporary storage and made no Slot or installed-tool changes.

| Case | Observed script result |
|---|---|
| Cargo test exit 0 and cleanup exit 24 | Exit 0, cleanup diagnostic on stderr and successful check summary |
| Cargo test exit 23 and cleanup exit 24 | Exit 23, cleanup diagnostic on stderr and failed check summary |
| Dry run | Exit 0, metadata only, no private metrics directory |

The mock recorded the role directory for metadata, formatting and Clippy. Only the test invocation received the private metrics directory. Test writes stayed out of the role directory even when cleanup failed. This corroborates preservation of both successful and failing test statuses with ordinary shell exit. It covers subprocess environment routing and reporting on macOS. Usability separately owns the real Rust test and configured check evidence. Abrupt kills and test descendants that outlive Cargo can leave temporary evidence.
