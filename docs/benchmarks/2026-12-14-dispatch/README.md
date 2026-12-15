# Warm dispatch with a large lockfile

Run `python3 scripts/run_overhead.py /path/to/before /path/to/after --count 120`
with release binaries. Each version gets its own temporary repo and Slot.
The script alternates order, discards three warm-ups per version and mode,
and times a captured `/bin/true` including CLI startup. It checks lease routing.
The synthetic Yarn lockfile is about 1 MiB. There is no package install.

On a shared Linux ARM64 OrbStack VM, comparing the previous lease implementation
with reuse of a successful dependency check for an unchanged Delta ID, we recorded
these milliseconds ([raw samples](samples.json)).

| Mode | Median before | Median after | p95 before | p95 after |
| --- | ---: | ---: | ---: | ---: |
| Lease | 6.00 | 3.13 | 28.01 | 18.29 |
| Directory | 9.88 | 9.56 | 51.27 | 32.33 |

Only the lease path changed. Host load varied significantly, as the directory
control illustrates. Treat tail latencies as noisy. This measures repeated
unchanged dispatch and cannot predict the cost of a real edit or a cold Slot.
