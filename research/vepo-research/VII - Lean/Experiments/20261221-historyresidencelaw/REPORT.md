# Joint replay

HistoryResidence.factor, bounded and law. For any positive horizon, recognition and the bounded image condition together characterize replay including the extra question. Under improvement for bad histories, minimal-failure coverage replaces recognition. For all finite traces drop the horizon restriction on resident sets. Checked 2752 feasible traces across the four combinations.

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

## Exact capacity

HISTORYRESIDENCE.md. The cache-only theorem ranges over arbitrary source and key types with fixed natural slot and byte limits and fixed natural weights per entry. Deduplicate image keys. Each event is a fresh acquisition result with a chosen hit flag. True requires a successful resident item. False permits bypass. The next resident set is any fitting subset of previous residents and the current successful acquisition. Cold start. The quantified plan for a particular trace may look into its suffix. Cache.Plan permits unused space and the empty state.

Sol independently checked the midpoint argument including merging, empty and zero-weight cases. Sol type review confirmed that minimum failure length is a capacity result, the recognition question can fail sooner, and the policy may use the future. Costs unknown. No claim about automatic policies or observed timings. Real ranked parents acquired, graph variants, capacities, refusals and cache streams modeled.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3798 from bf157b0c0d8494b0bd8440016f3f1704e8f85893241d869360b507c86b0d19a6 to 73f47469429c15ee4889df1e07b8772ab7c1981fcbcde6378c6701bc16025de3. Sync and all 3436 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. The historyresidence_controls.py fresh snapshot rebuilt the ResidenceLaw closure, 765 modules and 3053 named theorems under warnings as errors. Axiom counts overlap, with propext 2918, Classical.choice 2705, Quot.sound 2806 and 135 axiom free. All five controls passed on this isolated build. clean.log is the audit portion of controls.log. The library command is an alternative replay. Evidence identifies the saved private inventory, with verification limited to the named closure. Python 3.13, deterministic enumerations, disposable IDs vary.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261221-historyresidencelaw/EVIDENCE.sha256"
    python3.13 -B research/lean/library.py check Envelope.HistoryResidence.law
    python3.13 -B research/lean/historyresidence_controls.py historyresidence_law_control
    CHECK_CHANGED_FILES="$(vepo ls 73f47469429c15ee4889df1e07b8772ab7c1981fcbcde6378c6701bc16025de3 research/lean)" vepo check

    python3.13 -B research/lean/historyresidence_controls.py

Next exercise ranked data.
