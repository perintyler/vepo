# Five engineering workstreams and three investigations

15 December 2026 · Local engineering preview · Git base `b30caf2737834f6efd52e7756b7cbec2abbbade1`

This folder is ignored by the primary checkout's existing Git rules. It contains [the original research packet](archive/README.md), the [production roadmap](archive/ROADMAP.md), [architecture notes](archive/ARCHITECTURE.md), the latest [study](FINDINGS.md), and local verification material. The experiments here are independent of the implementation Deltas. None of the commands below are available from the base release alone.

Start with [the verified integration](VERIFICATION.md) at `eng-preview` and [the research findings](FINDINGS.md). The earlier `eng-integrated` pin predates the last review fixes. Run `python3 -B audit.py` to verify the saved study ledgers without any cloud access.

## Try the engineering preview

Use the binary built from the integrated Delta. The examples assume named Deltas in a project you trust, an independent Python test Delta named `regression`, and a test command that can run in the project's Vepo environment. Test commands execute project code.

```sh
vepo interactions provider consumer --test-from regression --record --json -- \
  python3 -m pytest -p no:cacheprovider -v tests/test_api.py::test_api
vepo observations --json --limit 10
vepo compare provider consumer --record --json -- python3 -m pytest -q
vepo queue provider consumer other --strict --rescue --max-checks 5 --json -- python3 -m pytest -q
```

**Interaction testing** uses the same independent test on the base, A, B and the unnamed composition. It runs two rounds for eight executions. A confirmed interaction needs three passing versions and an assertion failure only on the composition in both rounds. Each implementation must leave tests unchanged. The first adapter supports a single verbose pytest case. Check the JSON outcome, reason, test identity, replay arguments and logs. An inconclusive report can exit successfully. Repeating a test twice cannot eliminate flakiness. The runner must provide trustworthy output. Avoid private arguments, which can appear in replay output and existing logs.

**Observation history** is opt-in. `--record` saves local comparison matrices to `.vepo/observations/`. The integrated interaction command saves one observation per round. Filter by an exact, full Delta ID with `vepo observations --delta ID --json`. Ref names that moved or disappeared are marked. The records include input IDs, a command digest, platform, build revision, elapsed time, log IDs and results. The store does not capture every environmental input or pin logs or source objects against cleanup. Queries inspect local records and have no retention policy yet. No checks are skipped and no stored result authorizes a landing.

**Type preview** uses a separate Node tool. Read `tools/type-preview/README.md` in the integrated view for its closed TypeScript 5.9.3 project profile and installation steps. Use `node tools/type-preview/preview.cjs provider consumer tsconfig.preview.json` from the Vepo repository with the tool available. It supports an explicit list of files, strict CommonJS and direct relative imports. It reports clean, interaction or unknown. A clean result covers only the declared profile. There is no editor service.

**Queue rescue** preserves the ordinary decision and its exit status. Inspect the separate rescue field even on an ordinary queue failure. The limit covers the full replay, attempted subsets including conflicts, and a fresh confirmation of a larger passing set. Default 5, range 3–64. The earliest search candidates omit one change in input order. A suggestion can require dropping a previously accepted change. Inspect the exact pins and verify again before any use. Commands with variable failure output can yield inconclusive results. Automatic rebase, landing, deletion and lockfile regeneration are incompatible with rescue.

**Slot reconciliation** is a pure preflight in `crates/vepo-project/src/reconcile.rs`. It compares previous, desired and observed disk entries with separate path ownership and Git index information. Tests include fresh materialization and interrupted transitions. Existing sync and write paths remain unchanged. Integration still needs trustworthy observations, revalidation, durable recovery, platform name handling and a real filesystem comparison against the existing behavior.

## Scope of this milestone

All five streams are isolated local Deltas. The composition includes a small bridge between interactions and observation history, with a regression test for stale input refs. Use [the exact pins](pins.json) for review. No research PR, landing, automated recovery or speculative checking was enabled.

The next useful product test is an opt-in trial with independent contributors and a real concurrent API change. Track every attempted comparison, unsupported project, confirmed defect and false alarm. Measure the cost of keeping evidence and the human value of a reproducible failure separately.

