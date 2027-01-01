# Price of a complete key for a shared decision

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Round 2 Computation 02a2fe72beb4f432550a2ae9d9cf0ec0c2c3bed49c84b962b3dd0b02a2cd93ee, Possibility 61178e220f228c799abec650b9448eebaca0ee7383213e8db50204841552e2ea. Round 3 Possibility d3048497eba2ff815377d533027efd21e480e2b998e4f890cd2bf31f33b17ff7, verified manifest 36735966b29d3b5867576d31bf6f77ac4232aea5caab6d1b1ba7e2c11ef8abd8.

## Machine checked

One family connects four questions. Round 2 Algebra supplies the observation on a hidden history, Foundations the complete continuation row, Round 3 Possibility the passing union under conjunctions, and Round 2 Computation the cache plan with external successful operands. Here a complete key can have just two possible values and still require arbitrarily many observations to construct.

The hidden history is baseline 0 or one of m private alternatives in QueryDAG. JointCost.contract instantiates Joint.Contract on the bounded unit histories. A private label i passes precisely when [0,twin,i] chooses sink i at score five. Substitution preserves this predicate by Joint.historyKey. On this family, JointCost.passes says this is exactly a≠i. Ready requests conjoin arbitrary private-coordinate sets. The externally supplied schedule tags every request as ready or refused with a diagnostic, independently of the history. Passing sets are highly restricted. Every private set passes on baseline, and changing index i invalidates exactly the ready requests containing i.

JointCost.classified identifies the exact key classes with equal columns of the ready request incidence relation. The key includes the schedule and the union of all passing ready requests. JointCost.complete identifies its equality with equality of the full tagged row at that policy. Key equality is always relative to the request contract. Two different failed diagnostics give unequal keys even when no history observation is required.

Let U be the union of all ready request sets. JointCost.keyPrice, keyAlone and rowPrice give the exact worst-case deterministic cost ceiling(|U|/2) for computing the semantic key or complete row. The oracle is the full Round 2 ordered observation under arbitrary legal separated extensions, with ID-only comparisons on both words. Target.optimum allows the common book and all optimum scores as free information, and keyAlone supplies the matching strategy without them. JointCost.anyDecoder shows that any representation admitting a fixed exact decoder incurs this lower bound on the baseline. Local computation may be classical and unbounded.

## Consequences

For one ready conjunction of the first k private labels with 1≤k≤m, twoCodes and onePrice give exactly two reachable keys at cost ceiling(k/2). For a single known refusal failedFree gives zero. The number of output classes alone cannot price the work. Compare [Hanneke and Yang on star sets](https://web.ics.purdue.edu/~hanneke/docs/2014/hanneke14a.pdf) and [Berger et al. on variable-size caching](https://www.cs.cmu.edu/~harchol/Papers/Sigmetrics18c.pdf). The contribution here is the precise graph query cost for a complete tagged key and its integration with the selected-hit semantics.

JointCost.reuse substitutes actual scan outputs in a cold-start cache trace. If neither capacity shrinks and no key costs more bytes than its source, every selected hit flag can be preserved after mapping successful states to these keys. Every separate acquisition error remains present. Decoding any fixed request yields the original trace including diagnostic refusals. JointCost.metered charges each successful acquisition even on selected hits. This counts constructing keys afresh, without claiming those calls themselves are saved. A stable identity permitting reuse before construction requires a separate hypothesis. The theorem does not infer a byte representation, forecast a failure or certify native replay.

## Checks

An independent Sol proposed the two-key separation and challenged unmodeled acquisition failures. Another Sol confirmed the assumptions on policies, exact decoding, and metering. Costs unknown. jointcost_control.py checked 3,069 two-request contracts on m=0 through 4, finding 18,725 unordered equal-key pairs within contracts. It compared direct pure-word predicates to the paired graph observations, tagged answer rows and columns. A single-slot trace checks successful repeats and an acquisition error. Disposable Vepo parent and rank data separately check a small chain. The graph oracle and error injection remain synthetic.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3320 from 818cb88fb500938e06abfbf0b8fdee2d1a4a38d6afe8501ad187ad3da94291d8 to 60a7d1ca41fc11d8a14ed9a786d2d9c42d01d9b3995e3cc7ab62ec2208b90f9d. Sync and all 614 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 515 modules, 2,566 theorems. Dependencies overlap, propext 2,427, Classical.choice 2,214, Quot.sound 2,307, 137 axiom-free. Jointcost and directsum share one revision and clean replay. Both controls used the same fresh temporary Lean objects via sum_control.run followed by jointcost_control.run with build=False. Separate commands below also allow independent replay. Verify the Round 3 manifest with python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 3 as well.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-jointcost/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/jointcost_control.py
    CHECK_CHANGED_FILES="$(vepo ls 60a7d1ca41fc11d8a14ed9a786d2d9c42d01d9b3995e3cc7ab62ec2208b90f9d research/lean)" vepo check

Next sum costs over successful identities.
