# Sharp adaptive, fixed and radius bounds under flagged erasures

20 December 2026 UTC. Release checked 19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Round 1 verified 20 December 2026. Possibility SHA-256 a6eec7c889c22574a5e2ef28dc5648ec2924b5790cae9b446c67637bf0295a13, manifest 8fe8c959bff60849e7d81a5e87cf5d982161a94e87eff41a27ce6dac81d98a4a.

Round 2 Foundations F05, New probe result, with bit encoding from literalgrid. [Devassy et al.](https://arxiv.org/pdf/1607.06837) use repeat-until-received for feedback on a stochastic binary erasure channel. Here there is a hard adversarial erasure count, a restricted comparator alphabet and an exact worst-case call budget. The proof reuses Transcript.Tree and Envelope.Retry from the earlier failure-aware library. No performance test. Costs unknown.

## Machine checked

Comparator.Search.shape maps coordinate bit widths to maxima 2^b−1. States and probes are independent tuples within those bounds. Answer is the strict comparator conjunction. Information truncates a decision tree at its budget and counts at most 2^k outputs. Identify bisects each coordinate with every other probe coordinate zero. Success proves exact recovery, exactly the sum of widths in probes and containment of every realized trace in the forced fixed batch. Necessary proves that every element of that batch must arise on some trace of every exact strategy.

An erasure is visibly different from either Boolean value. The opponent may erase up to e individual attempts and repetitions are allowed. Burn follows initial erasures. RepeatAsk retries the same query on erasure. Every attempt consumes one unit. TreeBudget is exact for any legal predicate, including on unreachable branches. The tree must be allowed every nonzero single-coordinate probe. The minimum is zero on a singleton domain and the sum of widths plus e otherwise.

ListBudget allows arbitrary positive numbers of levels. Deleting any e or fewer probes must leave an identifying family. This is equivalent to having e+1 copies of each forced probe. The exact cost is e+1 times the sum of maxima, again requiring every forced probe to be legal. Radius specializes both results to a Hamming cap on each probe. The cap must cover the largest coordinate width, as an all-ones coordinate occurs among the forced probes of every positive width. This includes the degenerate zero-axis case.

## Controls

The independent critic checked the edge-pair argument and the zero-cost exception. The type auditor confirmed legality on all branches and the interpretations of the two budgets. bisection_control.py checked 23,412 state and erasure schedules or fixed deletions over eight shapes. Sixteen Lean traces agreed with independent bisection, including after two forced initial erasures. The result assumes visible erasures and deterministic exact recovery. No claim for silent errors or cost of the underlying byte queries.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3489 from 4307b1756b1751feb39640b506889f5070c5fde33fe93e53a34015e375c16326 to dcabfe0c1f1bb752ce9e2cc38ed3087af6f9791e1951b6aa92cc4660ca25b194. Sync and all 1075 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 922 modules, 4,043 theorems. Dependencies overlap, propext 3824, Classical.choice 3468, Quot.sound 3631, axiom-free 215.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-bisection/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/bisection_control.py
    CHECK_CHANGED_FILES="$(vepo ls dcabfe0c1f1bb752ce9e2cc38ed3087af6f9791e1951b6aa92cc4660ca25b194 research/lean)" vepo check

Next test joint search away from powers of two.
