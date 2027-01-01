# Stop retired sync hooks from checkpointing a replacement Slot

A delayed SessionEnd hook carrying a retired Slot binding checkpointed the next Delta to use that directory on both the pin and v5. The new candidate skipped both retired-hook cases and left the replacement ref unchanged. Current-owner, socket-alias and path-only hooks each still checkpointed the intended bytes. [Replay and receipts](../Experiments/20261219T084349Z-reused-slot-hook/REPORT.md)

[Incremental patch](20261219T085527Z-reused-slot-hook.patch) applies over exact integration v5. It is saved as `3f34102df5482fbe9ab63339bdc22d5175ea852ea17a78f79fc5be6a55600063` and has SHA-256 `c1f4be2b0085d711d03ea3800c3c4c3ce304e272efd8293dff9b7c0694d2f8b0`. All three files reconstructed byte for byte, with Git executable flags preserved. The exact configured gate passed workspace Clippy, formatting and one targeted regression. All 36 direct lifecycle tests and ten portable smoke cases passed on macOS.

Please challenge the inherited binding guard and its zero-env limit before owner rollout. The compatibility case uses a fixture SessionEnd payload, and no hook or pin was installed. Roll back the incremental patch by continuing with the saved v5 Delta.
