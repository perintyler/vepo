# What an execution history would cost

An execution can point to several pinned input Deltas, a command, an environment and an outcome. Multiple attempts can cite the same inputs. Keep those relationships in a separate table. Running an unchanged version should leave its source identity untouched.

## What is already recorded

- [Run events](https://github.com/perintyler/vepo/blob/68aa3e7/crates/vepo-core/src/events.rs#L488) have operation IDs, parents, timing and exit class. [The writer](https://github.com/perintyler/vepo/blob/68aa3e7/crates/vepo-core/src/events.rs#L640) appends JSONL on the calling thread, can be disabled, and tolerates dropped events. Such records are useful for analysis but cannot establish crash recovery.
- [Vepo verification](https://github.com/perintyler/vepo/blob/68aa3e7/crates/vepo-cli/src/verify_engine.rs#L802) already captures pinned candidate and input identifiers, dependency and environment fingerprints, policy, outcome, duration and a log reference. [The verdict table](https://github.com/perintyler/vepo/blob/68aa3e7/crates/vepo-core/src/store.rs#L357) already indexes candidate IDs. Reuse that evidence. The field named `pinned_tree_oid` here is derived from a Delta ID prefix, so it cannot establish that different histories materialized identical trees.
- [The verifier’s log writer](https://github.com/perintyler/vepo/blob/68aa3e7/crates/vepo-cli/src/verify_engine.rs#L20) writes stdout, stderr and a combined copy. The size limit controls the inline preview. Point to an existing log, expire large output independently, and avoid retaining every source version merely because an execution mentioned it.

## Scale and uncertainty

In a local `vepo stats --since 24h --json` sample, the cold and warm run counters were 85 and 857, respectively, with zero leased and unknown runs. These 942 samples span local Vepo activity, including experiments. They are not a production traffic estimate. At one additional KiB per run, the raw cost would be 0.92 MiB per day or about 83 MiB in 90 days at the same volume, before indexes and storage overhead. At one MiB of retained output per run, a single copy would add 942 MiB per day. These are sizing examples, not measured row sizes.

[The existing Linux sequence benchmark](https://github.com/perintyler/vepo/blob/1c3e48b/docs/benchmarks/2026-12-15-sequence/results.md) measured a research build at `7a63a7d` on btrfs. Live worker switch medians were 6–7 ms on the kernel and 8 ms on ripgrep. Median time to passing output was 50 ms and 824 ms respectively. An extra 1 ms on every transition would cost 12.5–16.7% of switch time, 2% of that kernel workflow, and 0.12% of that ripgrep workflow. This is a sensitivity calculation. The benchmark did not include the proposed execution history.

## What to measure first

Run matched sequences with existing recording, then add only references to existing evidence, then enable durable transition intent and recovery data separately. Compare one Slot and concurrent Slots on native macOS and Linux. Include no-op syncs, one-file edits, retargets with local work, and commands with large output. Track median and p95 switch time and time to passing output, bytes read and written, database wait time, peak memory, retained disk after cleanup, and recovery time.

Keep analytics indexing outside the switch path. For recovery, persist enough intent and source data to reconstruct a transition before touching managed files. Never let background work that can be dropped serve as the only recovery record. Keep automatic check reuse disabled until shadow execution can demonstrate reliable results on representative projects.
