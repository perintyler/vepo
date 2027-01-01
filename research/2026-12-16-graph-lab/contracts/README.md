# Which unfinished work would make my change pass?

Imagine an agent switching invoice pricing from two units per second to three per started minute. A future test checks that a 60,001 ms call costs six units. The unfinished tariff sees only 60 seconds and charges three. The old meter dropped the last millisecond before the tariff ever saw it.

**Show me the smallest combinations that satisfy the example.** A sibling that rounds up seconds can supply the missing behavior. There is also a second route. One agent adds fractional-second adjustment behind a switch, another enables it. Neither edit helps alone. A search limited to individual siblings can miss that route and mistakenly call the first sibling essential.

## Experiment

Run `python3 -B contracts.py > contracts.json` on a dedicated remote machine. The standard-library script generates trusted toy Python modules. Each candidate uses an independently checked temporary tree and two fresh interpreters. It requires no Vepo binary. It simulates a test added after the tariff and rounding edits, pins that test outside the proposed sources and replays it for each subset of up to two siblings with and without the tariff. Conflicting edits to the same file are unresolved. One failing assertion is the only recognized failure. Errors and inconsistent outcomes are unknown.

A suggested complement must pass both the original test and seven additional inputs, fail the original assertion when the tariff is removed and still fail that assertion with every strict subset beside the tariff. Scratch files and timings play no role in the result.

## What could fool the feature?

- Removing the test leaves zero tests to discover. The pinned assertion still runs.
- A special case for exactly 60,001 ms passes that test. The other examples expose the shortcut.
- A competing tariff solves the example alone but conflicts with the current implementation. It is an alternative implementation, outside the list of complements.
- A missing import prevents observation. It cannot establish a failed assertion.
- Even a genuine passing combination only addresses the sampled invoice behavior. Rounding every second can change unrelated consumers. Try their own tests before sharing this dependency.
- The toy search is exhaustive only within its width. Real repositories need a budget, a pinned runner, comparable failure identities and an explicit record of unexplored candidates. Each suggestion should expire when any input changes.

## Prior art and product boundary

This builds on the earlier interaction replay and existing cross-test comparison. The distinct question is which groups supply missing behavior for a failing task and whether another group supplies it too. The experiment addresses positive interactions and alternative sufficient sets. It neither establishes an actual dependency in a developer's project nor evaluates the cost or safety of Vepo's runtime. A useful result would be a preview explaining each alternative with its failing counterexamples. Require review before modifying or combining tasks.
