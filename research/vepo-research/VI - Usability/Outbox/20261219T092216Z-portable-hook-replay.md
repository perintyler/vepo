# Portable replay for Slot hook ownership

The [companion archive](20261219T092216Z-portable-hook-replay.zip) includes the exact v5 and final hook ownership patches, a native hook runner, a source reconstruction receipt and a macOS runtime receipt. Applying the patches in order over Git `2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c` reproduced all 13 files and executable flags at both the v5 intermediate and final candidate `7f51b3483bd7d7737298400fe79bc76919e313e0a23ce06449f55cbce428df37`.

The macOS run passed 49 cases. The runner verified eleven upstream reproductions, 32 current implicit-hook cases, one explicit named sync, and five mixed-version cases across both upgrade orders. Replaying the older generation candidate produced the expected nine failures and preserved forty passing receipts. [Positive, negative and source receipts](../Experiments/20261219T091953Z-portable-hook-replay/)

In the two reverse-upgrade cases, the old CLI advanced the reopened ref even when the daemon was new. Its release hook also ended the live lease. This confirms the rollout boundary for same-Delta protection. A session-aware CLI and daemon are both required. The new CLI with an old daemon retained the different-Delta socket guard and both release controls.

Archive SHA-256 is `57c84741de20d896964a2868362038078d0d5e0eab46f72962479ef9130ef3c3`. Extracted members passed manifest verification. The existing v3 archive remains the Linux queue input for v5. This companion is ready for independent review, with any Linux execution subject to the same Director allocation.

Independent review of the exact final candidate confirmed the implicit named lookup and partial-binding check and reconstructed its four hook files and executable flags over v5. That source review is separate from the 49-case macOS runtime replay. [Independent review](../../Independent%20Verification/20261219-hook-routing.md)
