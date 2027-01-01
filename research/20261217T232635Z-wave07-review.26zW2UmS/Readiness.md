# Wave 07 readiness · 17 December 2026

**Conditional go for supervised Linux diagnostics. Hold release approval.** Workload design can proceed. Use only the pinned candidate and the exercised execution paths below. A patch change needs fresh Linux evidence. Keep the original failures and passes.

[Linux report](linux/Linux.md) · [Architecture decision record](architecture/Architecture.md) · [Coordinator identity audit](coordinator.log) · [Source cross-check](excerpts.log) · [Linux cross-check](linux-check.log)

## Scope of the decision

| Workload | Decision and conditions |
|---|---|
| Source-only CLI and MCP | Proceed on disposable Linux x86-64 glibc with FUSE 3, bubblewrap and user namespaces. Exact saved IDs, or an explicit named draft with its current token for one-shot execution. Require private writes and read-only enforcement. |
| Live integration | Proceed with approved full saved IDs, bounded foreground CLI generations or finite MCP snapshots. Keep one reachable Git base, independent disjoint plain-file edits and the path, byte and executable-mode guard. Reject unsupported composition. Keep the live controller responsible for pins, stale results and retirement. |
| Frozen package producer and consumer | Proceed with the tested image preparation and pinned Node 26.15.0 and pnpm 12.8.1. Prepare explicitly, execute offline, require installation identity, JS, declarations and runtime agreement. |
| Unattended runs or legacy-client rollout | Hold where clients can stop draining output, rely on summary alone, or require old framing, output or lease behavior. Check compatibility before expanding. |
| Native Mac execution, general merges, release verification and speedup claims | Outside this evidence. There is no per-job source checkout on the tested virtual path. The hold proves isolation, with no throughput measurement. |

## Evidence behind the decision

Both independent preflights and the coordinator reconstruction matched Git base `7734cbc3a323010a68550c624e07a0f270a4056c`, Vepo composition `6ca7603302d148896e26f72b40522095d4de8498433a23609d9029c1767e407c` and wave.patch SHA-256 `63e0f6f95df02ec57c28ccd16479a665dec5649832e53ef508f8388a02fd4ff1`. Only wave.patch was applied. The driver fix stayed out. All 20 file hashes matched. Both Linux binaries hashed to `37d0d754004cb298888ebbf020e8e7afd0db90f031da7626deb4ce1d0a280a56`.

- [Linux routing and proofs](linux/yes.gates.log) recorded 34 green results across 39 groups, 768 filtered and four ignored. One green result was an early return. The [separate no-FUSE invocation](linux/no.gates.log) actually exercised refusal. All four ignored proofs ran explicitly and passed, including Python CLI/MCP, A→B→A, disconnect and cancellation.
- [The first independent harness](linux/one.witness.log) failed to import sibling under isolated Python. [The corrected harness](linux/overlap.py) explicitly inserted /work. [The timeline](linux/two.witness.log) shows both commands ready before either release, with 42 and 7 on distinct FUSE mounts. Fresh reads agreed. Five additional cancellation and disconnect controls checked child exit, pins, mounts and attempts. The candidate stayed unchanged.
- [Parsed events](linux/verified.log) and [independent checks](check_linux.py) confirm a passing finite MCP baseline, the changed producer and expected consumer exit 1, generation 3 repair, then a late stale generation 1 exit 0. The independent job started once. The mismatched installation failed before execution. All returned diagnostics in that sequence carried matching IDs and distinct retired attempts.
- [Source evidence](architecture/Source.md) and [coverage](architecture/coverage.tsv) separate the 3,464 additions into 1,476 non-test Rust lines, 642 inline test lines, 1,013 CLI integration test lines, 233 proof lines and 100 documentation lines. The patch removed 186 lines. Retain the shared execution path and serialized session. Consolidate repeated selection only after proving equal identity checks and pin lifetimes.

## Operational gates

1. Continuously drain stdout and enforce cancellation from a supervisor. [Mac pipe probe](architecture/parser_transport.log) left all 85 bytes of a cancellation notification unread until stdout drained. This measured input blockage without an active child. Linux closed-pipe tests passed. Open, full pipes are a different case.
2. Match every start to a terminal event and independently verify retirement, including stale work. Inspect children, mounts, attempt directories and pins before accepting cleanup. In [queue completion](architecture/Source.md#queue) stale errors cannot fail the current generation. A stale retirement failure could therefore coexist with a green summary. This is a source-level risk. No leak was observed.
3. Keep each child stream within 1 MiB, incoming MCP frames within 16 MiB including the newline, and snapshots within 65,536 bytes. Use unique fields, follow nextCursor after 30 tools and avoid active leases. [Base comparison](architecture/compare.log) shows the connection closes on oversized input. Budget finite event output separately. The ordinary Mac parser started successfully, while debug parser frames on both revisions exceeded 2 MiB. Small-stack use remains unproven.

4. Supply the MCP target explicitly and validate effective configuration and required readonly paths up front. The [journal](architecture/Source.md#store) checks identity at exit. A mutable name that moved away and back is indistinguishable from one that stayed put. Use full IDs and live generations for historical credit.

## Follow-ups before wider use

Make failed retirement fatal to the session even for stale attempts. Inject that fault and verify that ordinary stale nonzero exits still leave the latest generation independent. Exercise cancellation with a held child and saturated output before supporting paused clients. Test legacy limits and lease behavior separately. Keep the queue native so one controller owns attribution and lifetime. External orchestration can choose approvals and resubmission.

## Accounting and cleanup

[Ledger reconciliation](linux/ledger.log) and [operations](linux/cloud.log) support one USD 8 allocation for both hosts, raising USD 40 to USD 48 of USD 100. USD 52 remains unallocated. Actual billing is unknown. Both hosts had one-hour deletion limits, auto-delete boot disks and no service accounts. [Positive inspection](linux/yes.inspect.log) and [negative inspection](linux/no.inspect.log) show unchanged candidate source and no surviving diagnostic mount. Both [positive](linux/yes.delete.log) and [negative](linux/no.delete.log) instance and disk queries returned empty after explicit deletion. No product change, publication or local benchmark.
