# Independent architecture research

15 December 2026 · Source revision `15ebb92`

A fresh reviewer inspected Vepo's current architecture without the earlier experiment notes or roadmap. These are hypotheses. No prototypes or measurements were produced in this review. The first two were the reviewer's strongest candidates.

## 1. Does migration order change real data?

One change reprices legacy plans. Another renames them. Both changes can pass CI and leave different prices depending on which migration ran first. Starting with three identical seeded databases, compare A then combined, B then combined, and combined directly. Use the real migration runner. Keep each sequence inside one Vepo service lease so the database survives across its steps. Report the differing business row or rejected migration.

Try three order-sensitive pairs and three independent controls. Require the correct mismatch on each sensitive pair and zero warnings on controls. A fixture with no legacy accounts proves little. The relevant building blocks are service leases in `crates/vepo-project/src/services.rs` and command execution in `crates/vepo-project/src/lib.rs`.

## 2. Which calls escaped a codemod?

An API migration finishes while another developer adds an old-style call. Both the merge and the compiler can accept it while the old API still exists. Check that the codemod is idempotent on the migration alone. Then fork the combined view, rerun the same tool and capture only the additional diff. Present it for review.

Try five examples adding old calls, including aliases, and five controls. Require all five expected repairs, no unrelated edits and an empty second rerun. A formatter with nondeterministic output makes this unsuitable. This extends the earlier rename work to existing project-owned migration commands.

## 3. Which deployment order breaks the wire format?

Split a change to a writer and reader into independently runnable pieces. Test both mixed versions against a stable serialized fixture. A reader tolerant of both formats and a writer emitting both formats permit different deployment orders.

Try a hard field rename, a dual reader and a dual writer. Require correct identification of the failing direction for each. If shared generated types distort the mixed builds, exchange serialized messages between separately built versions. This overlaps prior rollout research.

## 4. What inside a squash caused the failure?

After bisect points to a large change, remove groups of operations from disposable views while requiring the same failing test and assertion. Keep related declarations and imports together. Treat a build failure as inconclusive. The operation removal logic in `crates/vepo-cli/src/verify_engine.rs` is a starting point.

Try five historical regressions with unrelated edits. Aim for four examples reduced to at most three operations within twenty executions each. A project with tightly coupled changes may yield too few compilable subsets.
