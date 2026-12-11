# What was verified for this revision?

This document records the release verification evidence for a specific `vepo` revision, separating what actually executed and passed from checks that were skipped or unavailable on a given runner/backend.

## Revision Metadata

- **Full SHA:** `626be683fc5993d1eeb6b566347c50e0a7b99927`
- **Date:** `2026-12-11`
- **CI Workflow:** [`ci.yml`](https://github.com/perintyler/vepo/actions/workflows/ci.yml)

## CI Job Links

| Job | Platform / Runner | Link / Run URL | Status |
|---|---|---|---|
| Workspace unit & integration tests (Linux) | `ubuntu-latest` | *(populate from release CI run)* | `PENDING` |
| Workspace unit & integration tests (macOS) | `macos-15` (APFS) | *(populate from release CI run)* | `PENDING` |
| Sequential Postgres template separation and Compose name output | `ubuntu-latest` (Linux service job) | *(populate from release CI run)* | `PENDING` |
| Performance gate (`scripts/perf_gate.py`) | Local Apple M4 / CI runner | *(populate from release run or artifact)* | `PENDING` |

## Runner & Backend

| Runner | OS / Filesystem | Default `vepo run --backend auto` | Slot Projector |
|---|---|---|---|
| Linux CI (`ubuntu-latest`) | Linux / ext4 or overlayfs | Linux OverlayFS (when mount namespace available; otherwise skeleton) | Warm skeleton projector |
| macOS CI (`macos-15`) | macOS / APFS | Warm skeleton projector (`clonefile(2)`) | Warm skeleton projector (`clonefile(2)`) |
| macOS FSKit (explicit) | macOS 15.4+ / APFS | Explicit `--backend fskit` only (not auto-selected) | Signed FSKit extension required |
| Linux FUSE | Linux | Target architecture only (not default; see [docs/VFS_ARCHITECTURE.md](VFS_ARCHITECTURE.md)) | N/A |

## Pass / Skip / Unavailable Matrix

| Verification Area | Scope / Exact Claim | Linux (`ubuntu-latest`) | macOS (`macos-15`) | Notes |
|---|---|---|---|---|
| Core workspace suite (`cargo test --workspace`) | Delta DAG, 3-tier lifter, composition, queue, slot lifecycle | `PENDING` | `PENDING` | Record exact pass/skip counts from CI |
| Linux service job: **Sequential Postgres template separation and Compose name output** | Sequential Postgres template DB separation & Docker Compose project-name output (not full multi-service parallel stack isolation) | `PENDING` | `UNAVAILABLE` | Explicitly scoped to sequential Postgres template separation and Compose name output |
| **AP-01** OS read-only enforcement (`--readonly`) | Linux requires a working mount namespace; macOS skeleton uses Seatbelt when enabled (nested Seatbelt may warn and continue without inner policy) | `PENDING` | `PENDING` | Record whether kernel enforcement was active or skipped due to restricted runner namespace / nested Seatbelt |
| **AP-06** `rg` parity execution | `vepo grep` vs `rg` parity tests (`vepo setup rg` / parity harness) | `PENDING` | `PENDING` | Record `rg` version installed on runner; mark `SKIP` if `rg` binary was absent |
| Native FSKit signed-extension compatibility | Explicit `--backend fskit` mount/unmount and read/write verification with signed macOS 15.4+ FSKit extension | `UNAVAILABLE` | `UNAVAILABLE` *(unless run on signed macOS 15.4+ host)* | Hosted CI runners lack signed FSKit system-extension approval; record local signed-host verification here |
| Performance gate (`scripts/perf_gate.py`) | P0–P3 budgets against release binary with recorded fixture count, cache state, and binary SHA-256 | `PENDING` | `PENDING` | Attach `.notes/perf/latest.json` summary |

## How to Update for a Release

1. Update **Full SHA** and **Date** to the tagged commit.
2. Paste direct CI job URLs into **CI Job Links**.
3. Replace every `PENDING` cell with `PASS`, `FAIL`, `SKIP`, or `UNAVAILABLE` and note any runner-specific limitations (such as missing mount namespaces, nested Seatbelt fallback, absent `rg`, or unsigned FSKit hosts).
