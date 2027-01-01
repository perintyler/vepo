# What passed on the local preview

[Guide](README.md) · [Experiment](FINDINGS.md) · [Manifest](manifest.sha256) · [Pins](pins.json)

Use **field-preview** at `284e409240088ba4d9507400e86675457100202f96b6dcc5d1adb85165df047b`. The [24 changed files](manifest.sha256) were compared byte for byte with Vepo reads in the macOS build Slot and checked using SHA-256 on [Linux](evidence/verified-linux.log). The installed preview binary on this Mac has SHA-256 `ab86a99839bf26dc7ef1b2da2047d27a299d60bb0404ea5aafa71b120d5ad646`.

## Scope

| Check | Result |
|---|---|
| [macOS on Apple silicon](evidence/confirmed-mac.log) | 341 Rust tests passed, 2 ignored. Formatting and Clippy passed. |
| [Local Ubuntu ARM64 VM](evidence/confirmed-linux.log) | 363 Rust tests passed, 2 ignored. Clippy passed. Live btrfs snapshot coverage was enabled. |
| [vepo check field-preview](evidence/confirmed-vepo.log) | 22 focused tests passed, including restart, staged edits, advisory observations and interaction checks. |
| [TypeScript](evidence/confirmed-js.log) and [opt-in recording](evidence/confirmed-record.log) | Five tests passed in each run, including real compiler and sibling rename checks. |
| [Python routing](evidence/confirmed-python.log) | Three tests passed, covering UTF-8 byte offsets, CRLF, ambiguity, parent drift, real integration evidence, opt-in recording and invalid receipts. |
| [Live MCP](evidence/confirmed-mcp.log) and [CLI](evidence/confirmed-cli.log) | Two rounds per comparison, eight logs readable, status answered during execution. Combination failure detected, setup or teardown failures inconclusive, opt-in records readable and refs preserved. |
| [Queue rescue](evidence/confirmed-queue.log) | No proposal at budgets 5 or 17. At 18 additional attempts, proposed PCAB while the queue kept AB. A shadowed input ID was refused. |

The Rust scope was `vepo-cli`, `vepo-mcp` and `vepo-project`. Each run ignored one helper and a lazy Slot test requiring a filesystem extension or FUSE. The targeted check overlaps the suite. Default Docker blocked the namespaces used by existing tests. The authoritative Linux run used the existing local `vepo-bench` VM on btrfs and an explicit test directory. The VM was stopped after the run. No GCloud resources were started.

## Concurrency and recovery

The [six-stream replay](replay_streams.py) loaded real changes from the local agent Deltas, created six independent leases in a disposable clone of the source files and applied external Delta edits concurrently. Each lease synced twice and was checked against its expected files on disk and in the Delta. The six streams [recomposed to 23 files](evidence/confirmed-replay.log). The watcher and lock follow-ups brought the final preview to 24. The tracked checkout remained unchanged. This reproduces agent-authored edits under concurrent execution. Sustained use by independent agents remains to be measured.

- An inotify create or modify event could release a cookie barrier before the write closed. A delayed acknowledgment could make a later checkpoint miss a directory move. The new watcher waits for one close and forces scans while an earlier acknowledgment is outstanding. The directory-move test failed once in 100 attempts before the change and passed [200 consecutive attempts](evidence/watcher-final.log) afterward.
- Immediate recovery sometimes found the crashed lease still holding the Slot lock. It failed twice in 30 attempts. The preview waits up to 500 ms for that same exclusive lock. The crash-and-restart test then passed [100 consecutive attempts](evidence/resume-100.log). Separate end-to-end tests cover staged-only changes and post-crash user edits.
- An intermediate Mac build failed the existing concurrent-server record-count test once. The final build passed [ten targeted repetitions](evidence/serve.log). This does not rule out a timing issue in that separate path.

## Local replay

Run [verify_mcp.py](verify_mcp.py) with the preview executable path as the first argument using the pinned pytest environment. Run [replay_streams.py](replay_streams.py) from the Vepo repository with the same argument while the pinned local Deltas are present. Both scripts create disposable fixtures. The earlier [comparison](../2026-12-15-graph/verify_cli.py) and [queue](../2026-12-15-graph/verify_queue.py) scripts use the same executable argument. Full Rust logs are kept locally and may include local development paths.

