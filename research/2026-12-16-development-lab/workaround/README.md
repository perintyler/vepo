# Can I remove the retry workaround?

**Replace unconditional requeue during the upgrade.** Keep the atomic write.
On a retry for an existing order, add its job only if no pending or completed
job exists. This needs retained completion history. If that history is gone,
reconcile legacy orders against a durable delivery record before deciding.

This constructed SQLite example takes its question from an [archived retry
concern](../../2026-12-16-workflow-problems/README.md). It says nothing about
that application's actual implementation. Run from this directory with
`python3 trial.py` and compare with [evidence.txt](evidence.txt). No dependencies.

One order must yield exactly one job, counting delivered and pending jobs.
Every request eventually returns success in every column. For an interrupted
request the caller retries once with the same ID. The workaround always queues
again when the order exists. An independent fix wraps both inserts in a transaction.

| Interruption | Neither | Requeue only | Atomic only | Both | Atomic + guarded repair |
|---|---:|---:|---:|---:|---:|
| None | 1 | 1 | 1 | 1 | 1 |
| Between inserts | 0 | 1 | 1 | 1 | 1 |
| Lost reply after commit | 1 | 2 | 1 | 2 | 1 |
| Between inserts on legacy version, then upgrade | 0 | 1 | 0 | 1 | 1 |
| Lost reply, job completed before retry | 1 | 2 | 1 | 2 | 1 |
| Same, completed row deleted | 1 | 2 | 1 | 2 | 2 |

**What changes the decision?** Rerunning only the original failure on a
fresh database supports deleting the workaround. Moving the upgrade between
attempts reverses that verdict. The transaction cannot roll back an order
already committed by old code. Conversely, keeping the workaround duplicates
a job when only the reply went missing.

**Counterexample.** The upgrade and deleted-row cases both present exactly
one order and an empty jobs table to the retry. One requires inserting a job,
the other requires skipping it. No rule using just these two tables can cover
both. The guarded repair works in this serial model while completed rows
survive. Concurrent writers, external delivery and repeated faults are untested.
