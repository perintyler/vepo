# Reuse the build identity wiring, leave the export case open

**Historical replay, Vepo, 15 Dec 2026 at 03:07:29 UTC.** An agent starting the build identity task on `04af19f6` could have started from **`b0807159`**. It is a direct child. Its four-file patch supplies the Git probe, CLI version wiring, shared `BuildInfo`, and formatter tests. Start review there, skip writing those pieces from scratch and make the next work item a regression case for an exported source tree. Do not implement the old installer from the first draft. Its scope had already been deferred.

**What would change the decision.** Take a source archive outside Git and provide a valid 40-character `VEPO_BUILD_SHA` plus `VEPO_BUILD_DIRTY=clean`. The active draft requires a short clean ID and full ID on request. The candidate reads neither input. With no Git, its build script selects `(unknown)` at lines 41–56. The shared type has a Boolean for dirtiness and stores a short SHA. The formatting test exercises a separate function. An agent can reuse the wiring but cannot treat this as a completed task. This is a static counterexample. To validate later in an authorized isolated environment, compile a Git-free source archive with those inputs, inspect both version outputs, then repeat with each override malformed independently. No candidate builds or tests were run.

## What was known

- At 01:58 UTC, an initial search for MCP opt-in behavior failed. Its pool included a dated draft of ADR 0001 at `3607cb37`. That draft supplied the prospective task list. See [original plan](PLAN.md), [initial decision](initial.md) and [second plan](installer-plan.md).
- Sample the earliest later appearance of one of three first-wave modules absent from first-parent main. That selected `crates/vepo-cli/build.rs`. The cutoff retained every maximal tip among 227 visible commits. [sample.json](sample.json) pins the baseline and seven tips. The tip count includes duplicate histories. Selection conditions on availability, so this says nothing about how often such help exists.
- The planning tip `98da83cf` already superseded the installer draft. Its `planning/adr-0001-dogfood-reliability/items/dog-01.md` lines 5–14 still demand the overrides and add a full ID. Its dog-03 line 13 needs build identity in event headers. These are draft requirements. No owner sign-off or live assignment is inferred.
- [LOCK.md](LOCK.md) and [ranked.json](ranked.json) record the pre-outcome decision, trees and blobs. The checksum manifest digest was sent to the parent before inspecting later content. Sampling used ref-reachable history, dates and paths. The audit reproduces first availability from the frozen prefix alone. Surviving history can omit deleted work or contain backdated rewrites. No claim of simultaneous availability, distinct authors, or actual time saved.

## Retrieval and outcomes

Literal search for either override in source changes returned zero. Counting overlap with the first draft's five paths found the donor and its copy with two hits each. The open/mount publication changes scored one for `main.rs`, and the remaining three tips scored zero. The updated draft gives the same winners with four hits. `9909113d` and `b0807159` have identical parent trees and identical result trees. Prefer the direct child. **Cheap path search won on simplicity.** A reviewer still has to check the contract. Removing both copies leaves no identity implementation. No candidate supplied the original installer.

The first mainline addition of the build script was PR #15, `cf0ae10e`. The proposed tree did **not** match. Only `crates/vepo-core/src/build.rs` matched as a whole blob. All **140 added lines** were attributed to the donor and matched byte content at their mapped line positions. The CLI build script gained 16 lines to watch source directories. The missing overrides stayed missing.

| Donor path | Added lines retained | Exact blob |
| --- | ---: | --- |
| crates/vepo-cli/build.rs | 65/65 | No |
| crates/vepo-cli/src/main.rs | 5/5 | No |
| crates/vepo-core/src/build.rs | 68/68 | Yes |
| crates/vepo-core/src/lib.rs | 2/2 | No |

The donor's direct child `2d6377d7` imports and calls `build_info()` for `EventBuild::current()` in `crates/vepo-core/src/events.rs` lines 1, 23–26 and 681. The use survived integration. This establishes a real consumer on the same line of development. It does not establish independent adoption or 140 lines of net savings.

**Strongest negative.** At `441bdc3f` the docs promised global MCP would leave uninitialized repositories alone. Both path overlap and changed-line search for `vepo_delta_create` selected `ec845a33` and its replica. The added call is a compose test. The setup registration, creation arm and writer helper stayed unchanged. PR #8 (`c130e1a4`) actually merged that hit while preserving implicit initialization. Counting any future merge as success would therefore mislabel this case.

## Replay

From inside a Vepo Git repository containing the pinned objects, set `D` to this directory. Python 3 and Git suffice. All commands inspect objects or records read-only.

```sh
python3 -B "$D/rank.py" | diff -u "$D/ranked.json" -
python3 -B "$D/audit.py" | diff -u "$D/audit.txt" -
git diff 04af19f b080715 -- crates/vepo-cli/build.rs crates/vepo-core/src/build.rs
```

For another task, pass an explicit base, tip list and requested paths to [find.py](find.py). It groups equal before/after trees and prefers a direct child within each group. It only examines the last single-parent patch per tip. Include earlier commits explicitly for longer branches. This reusable shortcut was written after outcomes and is separate from the locked ranking. [find.txt](find.txt) records this example.

```sh
python3 -B "$D/find.py" 04af19f 551b446 93043fe 95111d8 98da83c 9909113 b080715 f6026f7 \
  --path crates/vepo-cli/build.rs --path crates/vepo-cli/src/main.rs
```

[sample.py](sample.py) preserves the initial availability sampler against changing local refs. Use [audit.py](audit.py) for a fixed replay. The first stage verifies the lock and both rankings before opening pinned outcomes. [JOURNAL.md](JOURNAL.md) records selection, failed searches and caveats.
