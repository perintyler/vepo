# Incompatible next hits

Cache.Causal.separation. A single slot and identity encoding with zero weights on Nat preserve every feasible trace separately. Two distinct optional successes followed by a demanded hit on either key defeat any single prefix policy by the third event. Checked incompatible continuations directly.

21 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Round 2 Computation 02a2fe72beb4f432550a2ae9d9cf0ec0c2c3bed49c84b962b3dd0b02a2cd93ee and Possibility 61178e220f228c799abec650b9448eebaca0ee7383213e8db50204841552e2ea.

## Correspondence and limits

Round 2 Algebra opening definition maps ID order to Nat, exposures to rows, extensions to Legal and Separate, ordered reduction and both ID observations to Same. HistoryShape.Named fixes the equality pattern, Seen quantifies over its injective namings and Key compares old optima after arbitrary relabeling. HistoryCover.Agree combines the permitted patterns. Dominates tests implication on every bounded pair with a common interface. Foundations supplies the question family perspective, Possibility the criterion for an adequate observational partition and Computation the distinction between sample replay and universal validity. See HISTORYCOVER.md and HISTORYSHAPE.md. [Linear scalarization](https://roijers.info/pub/slides_faim.pdf) motivates comparison at normalized weights. The [median profile definition](https://repub.eur.nl/pub/25628/EI2011-25.pdf#page=4) permits repeated input sites. No priority or native realization claim.

## Interface

See HISTORYBASIS.md for the plan and its limits. [Angluin](https://homepages.math.uic.edu/~lreyzin/papers/angluin88.pdf#page=5) motivates explicit query interfaces. [Dorfman](https://jhanley.biostat.mcgill.ca/bios601/Likelihood/Dorfman1943PooledTests.pdf#page=2) illustrates pooling. The negation of a reply here is an OR over failing members. Cost counts answers, ignoring all computation of agreement. This is a model question for Round 2. No claim that Vepo itself answers these queries.

## Width

HISTORYWIDTH.md. The observation in Round 2 is Same and the unrestricted continuation predicate is Substitutable. Full allows every equality pattern. Agree Full is Substitutable by taking identity naming and conversely applying the unrestricted result to the named input. For bounded unit rows the earlier full theorem identifies this with Pure, equality of old optimum ID and score including absence for every pure word of length at least two. This implies equality of reachability here. That last inference uses the unit conditions. Printed comparisons have finite boxes and a designated hidden edge. The witness graphs may require enlarging the exposed interface.

## Interface variation

See HISTORYINTERFACE.md. Fits bounds the common exposed set by a covering list. Bounded unit rows have a common numeric bound, specific to each comparison. Bound k counts old exposed IDs only. Arbitrary continuations and hidden vertices remain allowed. Each individual DAG tested is finite in the formal box model. HistoryInterface.law compares three universal conditions and does not decide any Rust call.

## Joint decisions and reuse

HISTORYFRONTIERTAGS.md. Algebra supplies substitutability of bounded unit rows via Observer.full. Foundations supplies the continuation matrix view, here one operation per query with explicit failure tags. Possibility motivates complete observation keys, here the full status function and union of successful ready masks from Tags.tagged. Computation supplies the cache question. Cache.Plan models chosen hit flags after acquisition with cold start, optional bypass and limits on entries and total bytes, distinct from a fixed policy or a savings estimate. Joint.correct decodes the ordinary answers. FrontierReuse adds a new reference-recognition question.

Use fixed groups of reference-optimum tests from HISTORYFRONTIER.md. The candidate list is finite. Schedules are functions of history and operation, common operation labels and groups. Bad means matching statuses but nonsubstitution. Only bad listed histories must improve the reference under the same-candidate row order. Covers tests only their minimal members.

## Uniform prefix policies

HISTORYCAUSAL.md. Require one decision per encoded prefix across all source-feasible traces through horizon n. Source feasibility remains existential for each trace and the prefix rule does not see the original preimage or resident set. The rule sees every acquisition and flag through the present. Success is possible even when the original acquisition cannot be retained. Slot and byte limits and per-entry weights are fixed naturals. Each distinct destination key is charged once. Eligibility means at least one preimage fits the source as a singleton. Zero weights and empty sets allowed.

Sol independently checked the forced suffixes, alias ambiguity, zero caps and horizons zero and one. Sol type review confirmed the noncomputable strategy, the distinction between per-trace and prefix guarantees, and the joint conjunction with reference recognition. Costs unknown. The unbounded result needs one policy over all finite horizons. No adaptive admission performance or Rust implementation claim. The ranked fixture supplies real IDs and parents. Graph variants, traces, capacities and schedules are modeled.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3799 from 73f47469429c15ee4889df1e07b8772ab7c1981fcbcde6378c6701bc16025de3 to 741b2b76f80bf94a8b58b3c49f23cb0df6a99169178aa00141cf6fbcd539d933. Sync and all 3452 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. The historycausal_controls.py fresh snapshot rebuilt the CausalPanel closure, 774 modules and 3075 named theorems under warnings as errors. Axiom counts overlap, with propext 2938, Classical.choice 2721, Quot.sound 2824 and 137 axiom free. All five controls passed on this isolated build. clean.log is the audit portion of controls.log. The library command is an alternative replay. Evidence identifies the saved private inventory, with verification limited to the named closure. Python 3.13, deterministic enumerations, disposable IDs vary.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261221-historycausal/EVIDENCE.sha256"
    python3.13 -B research/lean/library.py check Envelope.HistoryCausal.law
    python3.13 -B research/lean/historycausal_controls.py historycausal_branch_control
    CHECK_CHANGED_FILES="$(vepo ls 741b2b76f80bf94a8b58b3c49f23cb0df6a99169178aa00141cf6fbcd539d933 research/lean)" vepo check

    python3.13 -B research/lean/historycausal_controls.py

Next prove the common-prefix lower bound.
