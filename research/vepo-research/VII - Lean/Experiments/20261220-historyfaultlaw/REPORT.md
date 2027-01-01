# Sharp thresholds and savings

FaultPlan and FaultLaw. A true oracle bit on a printed comparison means the corresponding singleton requirement follows. Require all retained bits. Use the queue strategy for adaptive verification and thresholded blocks for fixed schedules. For any minimal size p the exact costs are zero when p=0 and otherwise p(f+1)+f+e and p(2f+e+1). The difference is (p−1)(f+e) with natural subtraction. Visited 2222 legal paths through the actual Lean trees over p=0 to 3, all truth vectors and f,e=0 or 1. Simulated bits only.

20 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Round 2 Computation 02a2fe72beb4f432550a2ae9d9cf0ec0c2c3bed49c84b962b3dd0b02a2cd93ee and Possibility 61178e220f228c799abec650b9448eebaca0ee7383213e8db50204841552e2ea.

## Correspondence and limits

Round 2 Algebra opening definition maps ID order to Nat, exposures to rows, extensions to Legal and Separate, ordered reduction and both ID observations to Same. HistoryShape.Named fixes the equality pattern, Seen quantifies over its injective namings and Key compares old optima after arbitrary relabeling. HistoryCover.Agree combines the permitted patterns. Dominates tests implication on every bounded pair with a common interface. Foundations supplies the question family perspective, Possibility the criterion for an adequate observational partition and Computation the distinction between sample replay and universal validity. See HISTORYCOVER.md and HISTORYSHAPE.md. [Linear scalarization](https://roijers.info/pub/slides_faim.pdf) motivates comparison at normalized weights. The [median profile definition](https://repub.eur.nl/pub/25628/EI2011-25.pdf#page=4) permits repeated input sites. No priority or native realization claim.

## Interface

See HISTORYBASIS.md for the plan and its limits. [Angluin](https://homepages.math.uic.edu/~lreyzin/papers/angluin88.pdf#page=5) motivates explicit query interfaces. [Dorfman](https://jhanley.biostat.mcgill.ca/bios601/Likelihood/Dorfman1943PooledTests.pdf#page=2) illustrates pooling. The negation of a reply here is an OR over failing members. Cost counts answers, ignoring all computation of agreement. This is a model question for Round 2. No claim that Vepo itself answers these queries.

## Fault model

See HISTORYFAULT.md. [Dagan, Filmus, Kane and Moran](https://www.cs.toronto.edu/~yuvalf/Lies.pdf#page=1) study comparison identification with lies. Here the task is implication to a finite target, the oracle is per-pattern universal agreement with the bit inverted and flagged erasures have a separate allowance. No probability model. f flips and e erasures are upper bounds shared over the run. ReplyCost.safe charges each attempt, including an erasure. Fixed requires the same complete query list under every response sequence. No early stopping in this class. A fixed tree can still choose its output from the replies.

Two fresh Sol reviews at M483, costs unknown. Independent challenge obtained the same formulas using a truthful prefix until one alternative remains and proposed a local threshold strategy. The checked adaptive strategy uses a global negative threshold. Separate type review confirmed all-policy correctness for one fixed tree, a basis chosen before all budgets, the cost convention and the lower bounds for arbitrary universal predicate tests. Native contextual agreement remains a separate obligation.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3716 from 7606ff7833b11a11cab84c79ddea3dbeecb97774c0a5118b22f041bfe0ba100c to 2d6d209c9386302524b22bc7a640f18bb9322ac2ee0636b161da83ad2c99d483. Sync and all 2546 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. The historyfault_controls.py fresh snapshot rebuilt the FaultLaw closure, 630 modules and 2709 named theorems under warnings as errors. Axiom counts overlap, with propext 2569, Classical.choice 2372, Quot.sound 2471 and 140 axiom free. All five controls passed on this isolated build. clean.log is the audit portion of controls.log. The library command is an alternative replay. Evidence identifies the saved private inventory, with verification limited to the named closure. Python 3.13, deterministic enumerations, disposable IDs vary.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-historyfaultlaw/EVIDENCE.sha256"
    python3.13 -B research/lean/library.py check Envelope.HistoryFault.law
    python3.13 -B research/lean/historyfault_controls.py historyfault_law_control
    CHECK_CHANGED_FILES="$(vepo ls 2d6d209c9386302524b22bc7a640f18bb9322ac2ee0636b161da83ad2c99d483 research/lean)" vepo check

    python3.13 -B research/lean/historyfault_controls.py

Next challenge the formulas on acquired ranks.
