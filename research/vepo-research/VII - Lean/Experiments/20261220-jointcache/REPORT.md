# A history ticket for cache replay and inference

20 December 2026 UTC. Round 16 Foundations SHA-256 552c1b2a0b794b2d839af7e0ce43fc42b2931e5555c1b725e524a4a128f5ffe1, verified manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02.

Foundations ends with the cost of estimating D_(b+1)−D_b, where D_b is expected distinct output count in b independent uniform draws of balanced history positions with replacement. Compare [Mossel and Ohannessian, Definition 5 and Lemma 8](https://arxiv.org/pdf/1503.03613#page=5) on coupling distributions for relative estimation of random missing mass. The present target is deterministic expected missing mass at a specified horizon. The estimator can see exact multiplicities and occurrence identities. We use the released report's common transcript idea. No general priority or implementation claim. Costs unknown.

Compare [Asadi Kangarshahi and Guillén i Fàbregas (2023), Minimum probability of error of list M-ary hypothesis testing, §3](https://doi.org/10.1093/imaiai/iaad001) for average error when a response can select several hypotheses. Here the guarantee must hold on every candidate and the prior is not fixed. Acceptance is determined by the output. A list of hypotheses that accept an output need not range over all subsets.

Compare [Blackwell, Comparison of Experiments (1951), §4, Theorem 3](https://digicoll.lib.berkeley.edu/record/112749/files/math_s2_article-08.pdf#page=3) on preserving risks by reduction to normalized likelihoods. For common multiplicities, a sampled word has the same count among all candidates supporting it and each candidate denominator is fixed. Thus the support determines normalized likelihoods. We specialize to integral counts, finite random seeds and a Lean decision procedure.

For general count columns we test proportionality directly. Finite lists supply multiplicities. An empty list contributes zero in summed losses. A probabilistic reading requires a nonempty list and uniform occurrence sampling. Costs are in counts unless a different weighting is stated.

The deterministic part uses these verified releases. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Round 2 Computation 02a2fe72beb4f432550a2ae9d9cf0ec0c2c3bed49c84b962b3dd0b02a2cd93ee and Possibility 61178e220f228c799abec650b9448eebaca0ee7383213e8db50204841552e2ea. Round 2 Algebra supplies the scored history signature, Possibility supplies the complete key for shared decisions, Foundations supplies the row viewpoint and Computation supplies reuse under storage constraints. The statistical extension adds a second preservation requirement.

## Machine checked

Occupancy.Posterior.Combined.tagged instantiates the coarsest joint key with a Joint.Contract on histories at a common visible interface and cutoff. A report maps to a history. The deterministic code records statuses including refusal payloads and the closure of passing ready requests. On pooled support the ticket is determined by a competing key exactly when that key preserves every tagged response and universal risk. collapse says equal signatures and equal schedules reduce ticket equality to profile equality. Signature equality invokes the separated-extension result with bound and unit-row witnesses. Neither arbitrary metadata nor status invariance follows from that result.

transfer preserves an existing cold-start earnings judgment and an adaptive interaction on the same supplied acquisition stream. The mapping keeps acquisition errors and selected hit rewards. It assumes destination entry and byte budgets dominate the source and each entire ticket costs at most its source entry. It also gives universal risk sufficiency for any fixed number of ordered iid draws. The queries may adapt to prior answers but the supplied acquisitions stay fixed. There is no online eviction policy or permission to suppress acquisition.

## Correspondence

joint_cache_control.py ran fixture.py in a disposable Vepo repository, including the ancestor, compose and failure controls. It re-read four full Delta IDs and obtained markers 0,1,1,0. A finite wrapper injected a refusal on one query of the fourth report and an acquisition error. Two candidate lists assign different frequencies to the equal-marker branches. The deterministic code takes three values and the joint code four. Lean's Cache.interact and the independent Python calculation agreed on the seven encoded steps [0,17,18,1,11,0,10]. This exercises a finite marker model. The weights, refusal and error in this transcript were supplied, and no native inference or cache policy was observed.

Sol raised possible policy-state and repeated-seed issues. The first audit lacked two dependency sources in scratch. A follow-up audit read Joint, Transfer and Cache directly and confirmed the fixed acquisition and size caveats. The draft executable needed a type annotation on the ticket projection before replay.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3591 from 8fbacee05a36077bda19de246c3d358a31a419312e5c2023efa6a16fa20b261f to 28e344d823e49d6424e83fce6513f7c2c4f25e22c7c3c96561045262e5a9afb4. Sync and all 1434 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 1,223 modules and 4,954 named theorems. Overlapping counts include propext 4,718, Classical.choice 4,294 and Quot.sound 4,491. 231 axiom-free. Eleven controls passed from a fresh shared dependency build. The combined decision_controls.py uses one tree. Individual scripts can also be run independently.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 16
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-jointcache/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/joint_cache_control.py
    CHECK_CHANGED_FILES="$(vepo ls 28e344d823e49d6424e83fce6513f7c2c4f25e22c7c3c96561045262e5a9afb4 research/lean)" vepo check

    python3.13 -B research/lean/decision_controls.py

Next fix the seed size.
