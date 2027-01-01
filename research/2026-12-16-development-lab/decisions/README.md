# Which staged changes still block Slot release?

**Revise one sentence in Vepo README.md line 29.** A suggested replacement follows.

> By default, staged changes in a native Slot block release unless every staged path matches the working tree and Vepo verifies its capture in the Delta. With `--no-capture`, staged changes still block release. Explicit `--discard-staged` can discard staged-only work. A locked or invalid index still blocks release.

Keep the surrounding warning that the Delta cannot store a separate staged version. No product files were edited.

## One decision replay

Vepo PR #52 changed the native Slot index check from unconditional refusal of staged changes to conditional release. The real edit is recorded in the commit and code. `decision.json` is my structured reconstruction of that decision, not an existing ADR. Compare [the source excerpts](sources.txt) at parent `f3ac4b8` and child `7aa37cf` with [the inferred preview](result.txt).

| Earlier assertion | Preview | Observed in the child |
|---|---|---|
| README.md:29, any staged change blocks release | Narrow the rule to retain the blocking cases | Unchanged, still stale at `6b09f9c` |
| slot_index.rs:161, refuse after a staged rename | Superseded for matching paths verified in the Delta | Changed to exercise `--no-capture` |
| slot_index.rs:105–106 and 148, refuse partial staging and index lock | Keep these checks | Both unchanged |
| INTERFACE_SPEC.md:685, refuse or quarantine loss of staged-only work | Keep for ordinary release. Ask whether explicit discard is an authorized exception | Requirement unchanged. New test at 334 allows explicit discard |

A maintainer should decide whether to qualify the requirement for explicit consent or restrict the flag. An implementation change alone cannot settle that obligation.

## Reproduce

Run the following from the Vepo Slot root with Python 3.9+ and the lab directory set as below. The first two commands also work offline anywhere with the supplied files. The last three read local Git objects.

```sh
D=/Users/tyler/repos/vepo/research/2026-12-16-development-lab/decisions
python3 -B "$D/preview.py"
python3 -B "$D/check.py"
python3 -B "$D/preview.py" --evidence
git grep -n -F 'repo.refused(&a, &[])' f3ac4b8 -- crates/vepo-cli/tests/slot_index.rs
git grep -n -F 'release stops' 6b09f9c -- README.md
```

[Search](search.txt) finds the stale wording and two identical refusal calls. Treating both calls as obsolete would flag the partial-stage test incorrectly. A reviewer can also read the surrounding setup manually. The preview makes that distinction repeatable across edits. Pass `--decision FILE` to replay another version of the rules.

## Boundaries

Eight constructed cases exercise five manually scoped assertions, all about blocking. A conflicting or missing outcome prompts review. A pass means only that the modeled index check permits release. There is no prose extraction, completeness guarantee or execution of Vepo. The historical comparison was retrospective.

**Counterexample.** Force-add an ignored `build/out.txt`. It matches disk but is absent from the Delta. A rule based only on disk equality predicts release. The source test at lines 363–368 requires refusal. The mutation in [check.py](check.py) demonstrates how a bad annotation can still produce a confident wrong answer.
