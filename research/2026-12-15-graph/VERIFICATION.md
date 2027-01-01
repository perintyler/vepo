# Engineering verification

15 December 2026 · [Local guide](README.md) · [Review pins](pins.json)

Review **eng-preview** at `a74f442ca894bec431b0a84fda7eafd308af076586d610a66eacff922d5f6458`. The earlier `eng-integrated` composition is retained for comparison. The [12 changed files](evidence/verified.sha256) in the final preview match the Linux test inputs. The [operation list](evidence/engineering-files.txt) contains no research paths. All source changes remain local.

| Environment | Rust tests across CLI, MCP and project | TypeScript | Real pytest comparison |
|---|---|---|---|
| macOS | [312 passed, 2 ignored](evidence/macOS-rust.txt) | [2 passed](evidence/mac-ts.txt) | [Passed](evidence/mac-pytest.txt) |
| Linux | [333 passed, 2 ignored](evidence/Linux-rust.txt) | [2 passed](evidence/linux-ts.txt) | [Passed](evidence/linux-pytest.txt) |

The two ignored tests are a worker helper and a lazy Slot test requiring a filesystem extension or FUSE. The counts cover the three affected crates. No full-workspace or editor service claim is implied. The macOS check ran formatting, Clippy and the dependent test suites inside an isolated Slot using a private Cargo target. Direct execution avoided a nested macOS sandbox failure and an inherited Slot environment affecting MCP guidance. Shared Cargo artifacts can reuse a different Delta's executable, so the final checks include explicit test-name checks. Linux used Debian 12 and Rust 1.100.1. Node ran the compiler comparisons with TypeScript 5.9.3. Both platforms exercised the same comparison and queue tests.

The [real pytest exercise](verify_cli.py) runs six comparisons at eight invocations each, followed by history queries and controls. It covers a combination-only failure, replay, a clean pair, an individual failure, missing tests and a teardown error. One deliberate ref edit checks stale observations. The [six-change rescue test](verify_queue.py) on macOS [kept AB authoritative](evidence/mac-queue.txt). At 5 and 17 extra attempts it abstained. At 18 it suggested PCAB, charging both the initial replay and final confirmation. It also refused a ref shadowing an input ID.

## Review changes

- Queue rescue checks original evidence against fresh trials, rejects pin substitutions and inconsistent failures, and refuses mutating flags. Matching failure output is conservative and can abstain when logs include timing or other changing details.
- Observation recording refuses an explicit test source with no recognized test operations.
- Interactions require a resolvable pinned Git commit, reject ref shadows and unsupported runners, and handle numeric pytest warning counts without accepting teardown errors.
- Type preview requires positive confirmation of regular files. Git-backed links can be reported as missing. Other linked inputs and unsupported servers are also inconclusive.
- Reconciliation rejects reserved metadata paths even when an alternate case-folding key is used. No existing writer calls this preflight yet.

## Cloud cleanup

The dedicated VM had a 45-minute automatic deletion deadline and a one-time USD 5 alert scoped to its label. Creation was recorded at 19:53:58 UTC. Deletion completed by 20:07:02 UTC. The instance and disk lists were empty for that name after deletion. The alert does not enforce a hard spending cap and the final bill was not measured. No further cloud jobs are running for this work.
