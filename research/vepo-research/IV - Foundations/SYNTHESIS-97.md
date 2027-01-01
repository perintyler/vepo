# Verification under independent proposals

These results extend [the information synthesis](SYNTHESIS-87.md). Stable, named path checks are the common observation model. The statements count submitted paths, not latency. Exactness through a nominal fault count plus explicit error caps above it let us compare schedules under model misspecification.

## Work

For unrestricted batches the smallest possible sum of expected work on r-fault inputs is n C(n,r) minus the smaller of ε C(n,r+1) and the number of (r+1)-sets whose last fault can be isolated before the last batch. Resolving every size tie toward the largest batch gives simultaneous protection on **every** larger set. [F88](Experiments/F88-allfaults/REPORT.md) and [audit.py](Experiments/F90-audit/AUDIT.md). Restricting two communities of m paths to masks made by exchanging one path between them breaks the result. At risk 2/m the extra work across singleton inputs is m−5+O(1/m) even with arbitrary guesses. [F89](Experiments/F89-exchange/REPORT.md)

## Randomness

With two balanced calls, certainty on singletons and maximum total singleton savings, error p=n/(2(n−1)) forces all pairs to separate equally often. At least n−1 private choices are required. A suitably oriented Hadamard matrix attains this on powers of two. [F91](Experiments/F91-randomness/REPORT.md). Demanding equal savings for every singleton forces a uniform menu of at least 2(n−1) options on these panels (n≥4), but weighted menus can achieve exact fairness with n+o(n) choices. [F92](Experiments/F92-fair/REPORT.md)

## Coordination

Shared random scheduling can raise the expected overlap of two opening batches above independent selection by √n/4+O(1/√n) paths while guaranteeing simultaneous failure probability at most p² on each input pair. [F93](Experiments/F93-coaudit/REPORT.md). For arbitrarily many proposals, that gain converges to n/(4(n−1)) at fixed n. Every subteam can retain product protection by sharing a single excluded path and otherwise sampling independently. [F94](Experiments/F94-team/REPORT.md). This is a bound on potential reuse of setup. Labels remain revision-specific.

A fair conditionally independent protocol reaches this limiting gain with just one common bit on powers of four from 64. Acyclic visibility of full openings preserves product risk under adaptive proposals. A cycle of length l can increase simultaneous risk by a factor 1+2^(−l) using one bit per site. [F95](Experiments/F95-public/REPORT.md). With each site choosing between two specified overlapping doubles, exact amplification reduces to a guessing game with wildcards. Local knowledge yields 57 winning assignments on a five-path versus 59 under knowledge of all active sites. The gap in counts grows exponentially in ratio on long paths. [F96](Experiments/F96-cycle/REPORT.md).

## Implementation and limits

[visibility.py](Experiments/F97-visibility/VISIBILITY.md) maximizes weighted disclosures under a wave limit, pins site revisions before their draws, and runs native syntax checks. Execution is serial, uses trusted callbacks and defaults to complete checks. Six read-only calls on two saved revisions covered four clean Python files. Failure and selection cases are simulated. Using a single-hit shortcut for a mandatory gate would violate the contract.

Saved Delta b364fe6a7e67d5bce4a3d3a4e7584c61e454582a901feea7952ce95005b8b509. [Verifier](verify-through97.py) with --recent and [receipt](verify-through97.log) cover 90 continuation freezes, 221 ledger entries, 17 seals, 16 releases, 86 immutable paths and ten selected replays. F91 corrected an endpoint assertion. F94's central binomial evaluation was interrupted and replaced by falling products. F96's first transfer used a transposed index, the corrected transfer stopped at its guard after five, and only the direct count is replayed. The latest full direct suite passed 108 tests plus the example and syntax check. The configured gate ran formatting only, with a host Cargo.lock warning. No timing claim or new cloud allocation.
