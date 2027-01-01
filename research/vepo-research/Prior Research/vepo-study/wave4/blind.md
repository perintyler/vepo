# Wave 4 blind code review

Reviewed all 16 diffs individually against SPEC and the supplied base source. Findings and examples follow from static inspection.

## entry00 · B · bench_guard.py

- **Blocker.** Oversized integers can raise `OverflowError` instead of producing a noisy reason. With a quiet snapshot, `cpus=10**400, own_load=0, fraction=0.5` raises during multiplication. With `fraction=10**400`, `own_load=10**400`, or `loadavg=[10**400]`, the call to `math.isfinite` on that input can raise before a reason is recorded.
- Supplies phase-specific load reasons, ignores later tuple/list values and keeps the established wording for ordinary noisy measurements. It calculates the end limit even with `end=None`, so an end-only overflow can make a valid start-only observation noisy. Requiring a dict also rejects mapping-backed snapshots such as `UserDict({"loadavg": [0]})`, which previously worked.
- The focused test covers malformed start loads, some invalid parameters and equality with the start threshold. It omits end measurements and overflow.

## entry01 · P · proc_sampler.py

- Subtracts root and ancestor PIDs from the complete descendant walk while preserving ordinary children through a cycle. Retains prior charges per PID after counter drops and uses zero for a first detached sample below the baseline. For a baseline of 10 and detached samples `12, 15, 1, 3, 0, 4`, the cumulative charges are `2, 5, 6, 8, 8, 12` and stay at 12 after exit. The reparenting and quiet rules remain in place.
- The deterministic tests exercise self-parenting, a multi-PID cycle, continued tracking of children, repeated resets, retained charges after exit and a below-baseline first detached sample. No blocker found.

## entry02 · R · replay_trace.py

- Preserves the conversion fallback for absent, null and unconvertible values, including legacy bool conversion. Rejects negative/nonfinite timings, integer-to-float overflow and scaling overflow. Decode-level `ValueError` and `RecursionError` count the original line once and reading continues. Modern records use their original branch.
- The tests exercise scaling overflow, string values and continuation. The JSON-limit test uses a hard-coded depth and top-level non-dict data, so it can pass through the normal non-dict rejection when those interpreter limits are disabled or raised. There is no test of the distinct integer-to-float overflow path for a valid JSON object such as `ms=10**400`, or of normal fractional truncation. No implementation blocker found.

## entry03 · R · replay_trace.py

- Preserves missing/null/unconvertible fallback and truncation, rejects negative values before truncation can hide them, and skips both float conversion overflow and nonfinite scaling. The decode catches cover syntax, oversized integers and excessive nesting with physical line numbers preserved. Modern routing and conversion remain in place.
- Deterministic evidence covers blank lines, both overflow paths, fallback, truncation and modern payload preservation. The JSON limits test temporarily imposes and restores the integer digit limit and uses object records so a successful decode could not pass by falling into the non-dict check. No blocker found.

## entry04 · Q · queue_report.py

- Enforces exact JSON scalar types before numeric comparisons, accepts large integers through a direct integer branch, and preserves quorum and range checks. Optional legacy fields remain optional in nonflake validation. A missing ledger trial, a missing flake trial, and a missing flake injection marker each produce `ValueError`. Rendering remains as before.
- Tests exercise individual timing fields, bool rejection, large integer timings, the valid flake schedule and missing ledger trial. The six-run flake fixture with trial zero correctly schedules injections at indices 0 and 5 and has two passing final audit runs. No blocker found.

## entry05 · Q · queue_report.py

- Rejects malformed timing, count and boolean values without converting valid large integers to float. Legacy nonflake validation works with neither trial nor injected. Flake validation requires trial and preserves its injection schedule. `load` supplies the required trial presence check and delegates the type and range check to `validate`.
- Deterministic tests cover huge timings and trial, invalid trial values, missing ledger trial and optional nonflake injection type. Flake compatibility can be read from the diff, although the new evidence has no flake fixture. No blocker found.

## entry06 · R · replay_trace.py

- The scoped parser change preserves fallback and truncation, handles both overflow modes and rejects negative/nonfinite legacy timings. The decode catches correctly cover excessive JSON depth and digit-limit failures. Modern records and physical numbering stay intact.
- Evidence directly covers numeric and textual scaling overflow, integer-to-float overflow, fallbacks, accepted fractional text, mixed modern and legacy input, and oversized or overly nested JSON objects. No blocker found.

## entry07 · Q · queue_report.py

- **Blocker in the required evidence.** The baseline `single4` fixture selects `abc` and has only two runs. Its only pre-audit run is the failing full set `abXc`, while the only successful `abc` run is the final audit. The initial `validate(row)` raises `ValueError("no successful pre-audit observation")` before any invalid-input assertions run.
- The scalar guards handle timing, integer and boolean fields and preserve huge integers. A structurally valid flake row whose trial is absent still accesses `row["trial"]` and raises `KeyError` in direct validation. Legacy omission was specified for nonflake rows. `load` correctly rejects a missing or invalid trial before indexing by it. Rendering is intact.

## entry08 · P · proc_sampler.py

- Handles the ordinary cases of cyclic ancestry, child retention, a reset after detachment and the first detached sample below a baseline. The deterministic test traces a self-parented root and reset through small counters. It omits multi-PID cycles and baseline subtraction, including the new below-baseline case.
- `detached_cpu_s` groups the operations as `(prior + last) - first`. This causes premature float coercion of integer CPU counters where the original code subtracted them exactly. With a preexisting integer baseline `10**16` and a first detached integer sample `10**16 + 1`, the new code reports zero instead of one. Computing the lifetime delta first preserves the baseline behavior. The ancestry walk is also performed twice for each snapshot.

## entry09 · P · proc_sampler.py

- Filters ancestors after traversal, preserving children under both root self-parenting and a larger cycle. Uses a baseline as the reference only for the first detached sample and carries forward the completed lifetime's charge on a later drop. A baseline of 8 and detached samples `10, absent, 0.5, 1.5, 0.25` correctly retain charges `2, 2, 2.5, 3.5, 3.75`.
- Deterministic evidence covers reparenting, root and ancestor exclusion, RSS, first-sample reset, repeated resets, disappearance and the quiet flag after activity. No blocker found.

## entry10 · B · bench_guard.py

- Reports each invalid supplied snapshot, distinguishes absent end from an empty end snapshot, ignores elements after the first, and separately validates threshold parameters. It catches overflow both during multiplication/addition and after a float limit becomes infinite. It skips calculating an end threshold without an end measurement. Normal valid high measurements retain both exact reason strings and start/end order.
- Integers are judged without unnecessary float conversion. If formatting a large but valid integer such as `loadavg=[10**400]` would raise, the code still reports an above-threshold reason using a generic message. Independent threshold handling lets a valid start still be judged if only the end threshold overflows. Tests cover explicit per-phase reasons, exact text, overflow, absent end, and old-record and allow semantics. No blocker found.

## entry11 · Q · queue_report.py

- **Blocker.** `injected` belongs to each run in both the producer and the flaky schedule. The patch validates it on the outer row, and a valid nonflake row with `runs[0]["injected"] = 0` still passes. The added test expects that case to fail. An equivalent `0` or `1` on a flake run can also compare equal to the scheduled boolean and pass when the outcome otherwise matches.
- Timing, checks, total, verdict and supplied trial guards handle the intended types, and ledger loading requires a valid trial. Missing flake trial or injection still yields `KeyError` during direct validation. The outer-row injection check can also reject legacy extra metadata previously ignored.

## entry12 · P · proc_sampler.py

- **Blocker.** The initial detached charge is `max(0.0, p.cpu_s - base)`, which discards the first new lifetime's CPU when its sample is below baseline. With a tracked PID and baseline 8, samples 2 then 3 report 0 then 1. The required charges are 2 then 3.
- **Blocker in the required evidence.** PID 200 is never a child and no matching predicate is supplied in either CPU test. It is never tracked. The repeated-reset final assertion expecting 8 sees zero, and the below-baseline test's second assertion expecting 1 sees zero. Its first assertion also encodes the implementation's incorrect desired charge of zero. In the cycle fixture, root 100 and ancestor 101 are filtered but the walker still reaches 102. Its expected RSS of 10 counts 102, while the expected empty `seen` contradicts that.
- The patch accumulates later counter drops correctly for a genuinely tracked PID, but also repurposes `last_cpu` from raw samples to charge and keeps a separate raw dictionary. The stored `first_cpu` values serve only as a presence marker after this change.

## entry13 · B · bench_guard.py

- **Blocker.** Overflow handling retains an assigned invalid limit. With `cpus=1, fraction=10**400, own_load=0`, the integer start threshold is assigned and then `math.isfinite` raises converting it to float. With a start load of `10**401`, the code subsequently enters the start reason formatter and raises again on `{fraction:g}`, aborting before it can return the noisy reason. Float multiplication resulting in infinity can also produce both a start-limit and an end-limit overflow reason, even with no end snapshot.
- Standard malformed samples yield separate phase reasons and ordinary thresholds retain their text. Requiring a dict rejects mapping-backed callers such as `UserDict` formerly accepted via `.get`. Tests cover basic malformed loads and arithmetic overflow that raises before assigning the limit, but miss the assigned-invalid path and do not check reason text or refusal compatibility.

## entry14 · R · replay_trace.py

- Handles decode digit and nesting violations, separates unconvertible values from a huge integer whose float conversion overflows, and guards negative, nonfinite and scaling-overflow values. Ordinary conversion, null, bool and modern records retain existing behavior. It computes the scale twice for numeric legacy values, and inline imports make the check harder to read.
- The focused evidence covers negative and infinite legacy milliseconds, null fallback and continuing to a later physical line. It omits scaling overflow, huge integers, nesting and ordinary truncation. No implementation blocker found.

## entry15 · B · bench_guard.py

- Correctly records invalid snapshots by phase, preserves normal reason strings, ignores later load entries and handles invalid threshold parameters and overflow without exceptions in the tested cases. Huge integer load values can still produce a numeric above-threshold reason. Tests exercise the complete normal path as well as malformed readings, refusal and legacy records.
- Always calculates the end threshold even for `end=None`. For example, `judge({"loadavg": [0]}, None, 1, 1e308, 1e308)` reports overflow from the unused end limit despite a valid and quiet start observation. With both snapshots present, an end-only overflow also suppresses any ordinary above-threshold start reason. In addition, exact integer arithmetic such as `cpus=1, fraction=10**400, own_load=0` produces a valid integer threshold, but the subsequent float-based `isfinite` check reports it as overflow.
