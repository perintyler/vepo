# Delayed hooks after warm Slot reuse

The pinned CLI and integration v5 both checkpointed a replacement Delta when a delayed SessionEnd hook arrived with the retired owner's Slot environment. A normal release and warm reuse put two sequential Deltas at the same checkout path with different lease sockets. The replay checked the replacement ref from the operation log before any named reads and confirmed the exact bytes whenever the ref moved. Autosave was disabled.

| Hook context in the private fixture | Pin and v5 | Candidate |
| --- | --- | --- |
| Retired lease, same checkout path | Replacement ref advanced | Ref unchanged, no output |
| Retired lease, symlink to that checkout | Replacement ref advanced | Ref unchanged, no output |
| Current lease | Saved the intended bytes | Saved the intended bytes |
| Current lease through a socket symlink | Saved the intended bytes | Saved the intended bytes |
| Path-only hook | Saved the intended bytes | Saved the intended bytes |

The candidate skips an implicit sync hook if its inherited Slot path resolves to the same checkout and its inherited socket differs from the current socket. It resolves aliases of both paths. Explicit sync and path-only hook routing retain their existing behavior. Path-only notifications and a same-Delta reopen at the same deterministic socket carry no previous-lease generation. This replay uses native hook commands and synthetic payloads.

Candidate Delta `vfr-usability-hook-slot-owner` at `3f34102df5482fbe9ab63339bdc22d5175ea852ea17a78f79fc5be6a55600063` is based on integrated v5 `2c56af6a153bd32933a8c4bfef3c7542bed54a618df86b1987339b2b7ddc454e` and Git `2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c`. The incremental patch SHA-256 is `c1f4be2b0085d711d03ea3800c3c4c3ce304e272efd8293dff9b7c0694d2f8b0`. Applying it over exact v5 recreated all three saved files and preserved Git executable flags. The macOS candidate binary SHA-256 is `9909cc654797980825606bdd4db272168f200929985662cf8709b56a2a1250f8`.

The first experimental lease stopped before its disk checkpoint. The old checkout was copied to private scratch after confirming the ref had not advanced. A full-ID-guarded edit saved the three intended paths. The replacement Slot subsequently synced with zero lifted operations and matched the saved revision byte for byte.

Replay from this directory with Python 3.13, Git and already-built CLI executables.

    python3.13 -B replay-socket-alias.py /path/to/pinned-vepo 0 1
    python3.13 -B replay-socket-alias.py /path/to/candidate-vepo 1 1

The first flag is whether the retired hook should be ignored. The second is whether the current socket alias should save. The fixtures use their own temporary repository and two sequential private leases. They do not modify the installed hook configuration.

## Verification

The exact final Delta passed `vepo check` with formatting, all-target Clippy for all seven workspace crates and exactly one filtered regression. The direct CLI lifecycle suite passed 36 tests with zero failed and zero ignored. A compatibility smoke run using the previous portable replay scripts and the new candidate passed all ten macOS arms. The independent socket-alias replay compared the pin, the previous v5 build and the new candidate against the same assertions.
