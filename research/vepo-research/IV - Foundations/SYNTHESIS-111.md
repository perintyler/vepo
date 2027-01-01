# Where to fork a development effort

Continuation of [the disclosure synthesis](SYNTHESIS-105.md). Suppose a successful implementation requires a path of sound extensions. Each new stage is independent, but a bad stage spoils every descendant. Before seeing terminal checks, agents can reuse work by sharing prefixes. What matters for reliability is the negative logarithm of the chance every attempt fails. It adds across independent starts.

## Continuous and discrete stages

At fixed stage survival p the optimal exponent per work at depth L is asymptotic to c(p)p^L for a positive computable c. Independent paths instead give approximately p^L/L. When p approaches one with diverging cumulative hazard T=L(−ln p), c(p)∼κ(−ln p). [F106](Experiments/F106-ancestry/REPORT.md)

In continuous units an arc of length t costs t and survives with probability exp(−t). The normalized rate exp(T) times optimal exponent per work tends to κ between 0.306334912664 and 0.306334912665. The proof uses a conserved quantity at each interior fork and a sharp concavity inequality. Optimal limiting terminal gaps are about 0.507 in hazard units, with earlier gaps approaching ln 4. [F107](Experiments/F107-fork/REPORT.md)

At **every finite height**, with any nonnegative price per checked leaf, an optimal freely repeatable component is one path or a complete binary tree with simultaneous forks at each level. A pair of alternative replacements of an unequal fork would improve surplus. At the first fork the proof instead optimizes common length in terms of the two odds of success. Only a one-variable optimization per level count remains. [F110](Experiments/F110-finite/REPORT.md)

## The verification constraint

At height T use n checks of order exp(T), with generation budget nq. Below q≈1.66056 the optimum can leave a positive fraction of checks unused. Above that point checks become scarce. The relative exponent lost to sharing is asymptotic to 4 exp(−q) when both q and T−q diverge. [F108](Experiments/F108-checks/REPORT.md)

At bounded savings s=T−q, start by pairing attempts with shared length 2s. At s=ln 2 a further increase in savings warrants groups of four. Groups of eight and higher powers follow. The optimal loss is now visible at scale n exp(−2T). [F109](Experiments/F109-savings/REPORT.md)

## Practical scope

[The ancestry planner](Experiments/F111-ancestry/ANCESTRY.md) computes exact discrete schedules for small tick budgets. A pair and a singleton together can beat either shape alone under a hard cap. The continuous optimizer gives a comparison for model selection. The saved-ID runner checks all terminal panels after binding the complete ancestry. Two native trials replayed real version transitions. Simulated receipts covered branching, misbinding and failure. Neither distinct revisions nor syntax labels establish independent inherited failures in software.

[Verifier](verify-through111.py) with --recent and [receipt](verify-through111.log) checked 104 continuation freezes, 252 ledger entries, 17 seals, 16 releases, 92 immutable paths and seven recent replays. Saved Delta 412a8c4caa2bc73bd71d8bd9bda8bf7f0557b03960ab12cb08bec88c4308ba0d. Configured checks ran formatting only. All 119 Python tests, 62 syntax paths and the latest documentation example passed. No timing or acceptance claim.

Next question: how much can a single intermediate verification wave change the optimal placement of independent attempts?
