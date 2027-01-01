# What survived the experiment-history study?

**Read the [original findings](README.md), [evidence register](evidence.md), [experiment design](design.md) and [method](methods.md).** These describe a particular stack through unit 08. They predate the later ownership and publication changes.

The ignored Slot directory disappeared on reuse. Its old Delta reference no longer resolved. During the December 16 archive audit, we recovered 22 text artifacts from the study's own document-writing operations and captured results. This includes the [pre-study plan](baseline.md), [second round](followup.md), the four reports above, 11 research scripts and five observations or summaries. Local report copies annotate missing links. The [recovered source text](original-text/) retains original filenames, historical links and original command descriptions. The saved byte lengths matched the historical listings. No complete original checksum list survived. The preserved retry output passed its embedded checksum. No prior commands were re-executed during recovery.

## Independently recoverable

- The study reported 3,116 archived test observations. [Rebuild](rebuild.py) rereads the preserved Track A logs, checks each of 44 inputs against its recorded SHA-256, then verifies [the reconstructed CSV](archive-rebuilt.csv). The row count and 369,206-byte file length match the historical record. The original CSV digest is unavailable. Run `python3 -B rebuild.py` here for a read-only check.
- [Summary of historical queries](original-text/results.txt), [source digests](original-text/trees.txt), [retry trace](original-text/retry.txt), [external controls](original-text/external.txt) and [cleanup](original-text/cleanup.txt) survived as captured output. The [later architecture archive](../track-a/research/2026-12-15-architecture-review/README.md) retains the source stages used to build the old archive. It includes newer plan revisions, so is not identical to the former zip.
- The original study reported 144 additional correctness cases. It attributed a preserved-time leak to the projector and found conflicting labels in 13 of 56 executable and probe groups. Adding directory policy separated those outcomes, with only one attempt per resulting group. Git reconstructed the changes and a simple reader matched the 20 queried fields.

## Missing evidence

The raw out/ and next/ directories, their environments, active.csv, original archive.zip, interactive compare.html and its checksum manifest were unavailable. The summary and retry trace do not independently verify every case. Keep the 144 cases separate from the reconstructed 3,116 archival rows. The archived scripts are historical materials. Their original shell instructions assume a disposable rental layout and unavailable inputs. No new run can restore the exact past attempts.
