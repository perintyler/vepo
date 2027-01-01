# What was verified for this revision?

This document records the release verification evidence for a specific `vepo` revision, separating what actually executed and passed from checks that were skipped or unavailable on a given runner/backend.

> **Status (note added 2026-12-31).** Everything below describes revision `468287f` (2026-12-11), the day before `v0.1.0`. It has not been repeated for a later revision and says nothing about current `main`. Since then:
>
> - The last CI run on `main` recorded in this historical note was at `6b09f9c` on 2026-12-16 ([run 49685228198](https://github.com/perintyler/vepo/actions/runs/49685228198)). For subsequent builds see [main CI](https://github.com/perintyler/vepo/actions/workflows/ci.yml?query=branch%3Amain).
> - `vepo queue --land` is unavailable (exits 6, `VERIFIED_LAND_UNAVAILABLE`). `scripts/perf_gate.py`, `scripts/agent_workload_bench.py` and the other harnesses that used it now check with `vepo queue` and land the accepted Deltas with `vepo compose` and `vepo land` ([`scripts/queue_land.py`](../scripts/queue_land.py)). The rows below were measured with `queue --land` and have not been re-measured: the gate's queue rows now time three commands, so new values are not comparable with them, and nothing attests that the landed tree is the one the queue checked (`publication_verified` is false). The [current workload benchmark](BENCHMARKS.md#measuring-parallel-candidates) uses settings.json for independent key edits and checks the complete committed fixture. It separates attempted work from verified integrations. Its timings and storage estimates are incompatible with the historical row below.
> - Merge replay on the 186-file corpus was later measured at 158 exact, not 155 ([BENCHMARKS.md](BENCHMARKS.md#merge-quality)). Current benchmark verdicts are in [BENCHMARKS.md](BENCHMARKS.md#current-verdicts).
> - The backend is named `mac-fskit` (`vepo run --backend mac-fskit`).

## Revision Metadata

- **Full SHA:** `468287f0fba8a834f12acd4694d28f4728dd5ea4`
- **Date:** `2026-12-11`
- **CI Workflow:** [`ci.yml`](https://github.com/perintyler/vepo/actions/workflows/ci.yml) ([Run #48931569324](https://github.com/perintyler/vepo/actions/runs/48931569324))

## CI Job Links

| Job | Platform / Runner | Link / Run URL | Status |
|---|---|---|---|
| Workspace unit & integration tests (Linux) | `ubuntu-latest` | [Run #48931569324](https://github.com/perintyler/vepo/actions/runs/48931569324) | `PASS` |
| Workspace unit & integration tests (macOS) | `macos-latest` (APFS) | [Run #48931569324](https://github.com/perintyler/vepo/actions/runs/48931569324) | `PASS` |
| Sequential Postgres template separation and Compose name output | `ubuntu-latest` (Linux service job) | [Run #48931569324](https://github.com/perintyler/vepo/actions/runs/48931569324) | `PASS` |
| Performance gate (`scripts/perf_gate.py`) | Local Apple M4, macOS 15.8.3 (`monorepo-real` + standard) | Local release binary `468287f` (`78.5 ms` dirty cold slot, `16.2 MB` 4x APFS delta, `99.3 ms` 2 MiB `pnpm-lock.yaml` compose) | `PASS` |
| Real OSS workflow QA (`scripts/oss_workflow_qa.py`) | Local Apple M4 (`ripgrep`, `zod`, `fastapi`, `vuejs/core`) | Local release binary `4139555` (`4/4` repos, `28/28` steps) | `PASS` |
| Merge quality & historical replay (`scripts/merge_replay_bench.py`) | Local Apple M4 (16-case controlled + 186-file 5-language OSS corpus: `psf/requests`, `mermaid`, `serde`, `cobra`, `express`) | `14/14` controlled (`2/2` conflicts), `155/186` 5-lang OSS (`154/186` Git; `55/55` Python, `24/31` Rust, `16/16` Go, `100%` A+B/B+A symmetry) | `PASS` |
| Multi-agent workload benchmark (`scripts/agent_workload_bench.py`) | Local Apple M4 (16 candidates across 4 warm slots vs pooled `git worktree`, final-tree verified) | Vepo `1.03 s` (`14/14` verified on disk, `0` conflicts, `1.1 MB` incl. warm cache) vs Pooled Git `2.74 s` (`10/14` verified, `4` conflicts, `8.3 MB`) | `PASS` |
| High-concurrency soak test (`lifecycle_chaos::soak_high_concurrency_*`) | 24 concurrent deltas across 8 workers + mid-flight `vepo gc` + 24-way compose + `vepo doctor --json` | `0` lock errors, `0` lost writes, `0` leaked slots, `0` host mutations | `PASS` |

## Runner & Backend

| Runner | OS / Filesystem | Default `vepo run --backend auto` | Slot Projector |
|---|---|---|---|
| Linux CI (`ubuntu-latest`) | Linux / ext4 or overlayfs | Linux OverlayFS (when mount namespace available; otherwise skeleton) | Warm skeleton projector |
| macOS CI (`macos-15`) | macOS / APFS | Warm skeleton projector (`clonefile(2)`) | Warm skeleton projector (`clonefile(2)`) |
| macOS FSKit (explicit) | macOS 15.4+ / APFS | Explicit `--backend mac-fskit` only (not auto-selected) | Signed FSKit extension required |
| Linux FUSE | Linux | Target architecture only (not default; see [docs/VFS_ARCHITECTURE.md](VFS_ARCHITECTURE.md)) | N/A |

## Pass / Skip / Unavailable Matrix

The signed FSKit results below describe the tested release. Current bidirectional editor mounts require native conditional replacement and a recoverable directory. Use [`vepo mount` with its default backend](INTERFACE_SPEC.md) for that workflow.

| Verification Area | Scope / Exact Claim | Linux (`ubuntu-latest`) | macOS (`macos-15`) | Notes |
|---|---|---|---|---|
| Core workspace suite (`cargo test --workspace`) | Delta DAG, 3-tier lifter, composition, queue, slot lifecycle, `agent_contract`, `lifecycle_chaos` (incl. 24-delta soak + symlink reuse) | `PASS` | `PASS` | Run `#48931569324`: 168/168 passed, 0 clippy warnings |
| Linux service job: **Sequential Postgres template separation and Compose name output** | Sequential Postgres template DB separation & Docker Compose project-name output (not full multi-service parallel stack isolation) | `PASS` | `UNAVAILABLE` | Explicitly scoped to sequential Postgres template separation and Compose name output |
| **AP-01** OS read-only enforcement (`--readonly`) | Linux requires a working mount namespace; macOS skeleton uses Seatbelt when enabled (nested Seatbelt may warn and continue without inner policy) | `PASS` | `PASS` | Exercised on both `ubuntu-latest` (with `apparmor_restrict_unprivileged_userns=0`) and `macos-latest` |
| **AP-06** `rg` parity execution | `vepo grep` vs `rg` parity tests (`vepo setup rg` / parity harness; hard-fails on missing `rg` under `CI=true`) | `PASS` | `PASS` | `ripgrep` provisioned on both `ubuntu-latest` and `macos-latest` |
| Native FSKit signed-extension compatibility | Explicit `--backend mac-fskit` mount/unmount and read/write verification with signed macOS 15.4+ FSKit extension | `UNAVAILABLE` | `PASS` *(local signed macOS 15.8.3 host)* / `UNAVAILABLE` *(hosted CI)* | Hosted CI runners lack signed FSKit system-extension approval; verified locally on macOS 15.8.3 with `VepoFS.app` |
| Performance gate (`scripts/perf_gate.py`) | P0–P3 budgets against release binary (`standard` + `monorepo-real`) | `UNAVAILABLE` | `PASS` *(local Apple M4)* | `33/33` standard targets hit + `monorepo-real` passed (`90.7 ms` dirty cold slot, `16.2 MB` 4x APFS delta, `97.1 ms` 2 MiB `pnpm-lock.yaml` compose) |

## How to Update for a Release

1. Update **Full SHA** and **Date** to the tagged commit.
2. Paste direct CI job URLs into **CI Job Links**.
3. Replace every `PENDING` cell with `PASS`, `FAIL`, `SKIP`, or `UNAVAILABLE` and note any runner-specific limitations (such as missing mount namespaces, nested Seatbelt fallback, absent `rg`, or unsigned FSKit hosts).
