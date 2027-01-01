# What a parser trace can force a verifier to read

2026-12-19. Round 5 Computation, What must be observed. Verified report SHA-256 296fe35d3b3f2b0f74fa2b5d9d7b5661d9f7308467f7627bd1c878356c80d5fd. Manifest 9361ab9b835b0856f76b96c882e8c365d9097faaa7ea4c76a73268512d2d6cf1.

## Machine-checked result

The abstract response-trace claim holds. There is a precise converse to the domain assumption. **At a legal anchor x, every deterministic observer has a least set of coordinates certifying its exact response trace iff every individually feasible value can be substituted at its coordinate alone in x.** A globally Cartesian domain suffices. The local property is enough. For one particular observer, even that property can be relaxed.

Trace.lean uses an inductive query tree with arbitrary value, classifier-answer and output types. Every next position, classifier and stopping decision may depend on earlier answers. Runs terminate. product characterizes equality of the response list by membership in each anchor-path cell intersection. Identical responses imply identical output and ordered read sites by verdict and sameReads. A repeated read can further restrict a site. Retry at inputs 2 and 4 produces equal first responses and traces [0,1] and [0,2]. This also shows why retaining only the first constraint is invalid.

For arbitrary legal inputs, a raw equality certificate is any set of positions on which agreement with x forces equality of logs. hitting identifies these sets with hitting sets for the disagreement supports of trace-changing legal alternatives. forced shows that membership in every certificate is equivalent to the existence of such an alternative changing only that coordinate. leastIff proves that the forced set is least by inclusion exactly when it is itself a certificate. In particular a least set can fail to exist even though minimum cardinality exists.

leastActive uses coordinate replacement to turn every feasible exclusion from an anchor cell into a single-site witness. universal proves necessity for uniform existence by testing equality to just one alternative value. If that value cannot be isolated at x, no individual coordinate can force changing the result of this particular probe, but a legal input changes it. The quantification over observers matters. A constant classifier always admits an empty certificate. In the coupled control {00,11} an equality observer gives identical verdicts and different logs. Each one-element set certifies either input at 00, and neither coordinate is forced.

Verifier.lean models testers with Boolean responses and final decision. Checks requires exact trace recognition over the legal domain. accepting shows the list of reads at x is a certificate. With decidable value and response equality, attainable proves the reverse for any prescribed finite list, including order and repetition. Compare raw values on the list, then accept on full agreement. Otherwise perform exact response replay. The fallback is unrestricted in cost. This is an attainable path at one input. Uniform worst-case optimality, host accesses, aggregate inference, word operations, edit discovery, scheduling and cancellation are outside the claim.

[Ben-David, Hatami and Tal, §2.3](https://www.ias.edu/sites/default/files/math/csdm/16-17/Ben-DavidHaTa2017.pdf) discuss the sensitive-block hitting interpretation for Boolean certificates. This generalizes the argument to a trace-equivalence predicate under a promise, identifies the precise local domain condition for a least certificate uniformly over observers and gives a matching path construction. No absolute novelty claim.

## Controls and limits

A fresh Sol critic independently derived the hitting criterion and coupled obstruction. A second Sol reviewed the types and limits of universal and attainable. Costs unknown. Clean Lean 4.37.1 printed dependencies use only propext, Classical.choice and Quot.sound, with two axiom-free implication proofs. A provisional draft omitted the legal-anchor premise in the necessity direction. It was made explicit before replay. No unverified native proof shortcut.

certificates.py checked 4,096 trace pairs with adaptive paths and a retry, then 4,096 observer/anchor/domain cases on three bits. There were 1,840 cases without a least set and 208 replaceable domain/anchor pairs. In a separate disposable Vepo fixture issues.py saved 18 byte-distinct Go snippets varying two identifier positions over G, H and @ with two suffixes. All 18 singleton syntax reports matched their respective batch entries. Folding G and H left every projected first issue unchanged within the tested groups. The invalid pair @@ changed a clean input to a reported issue. native.log contains the exact fixture IDs.

The native experiment checks only ordinary reported results. The installed command does not expose the released research trace mechanism. No independent proof of Tree-sitter logger completeness, Go transition fidelity, actual callback or terminal reads, parser work saved, UTF-8 behavior or diagnostic stability outside this fixture. The original conditional implementation argument remains a separate obligation.

## Replay

Owner ~/repos/vepo, base d6036f206787580a4b0f6d8548b43e1579589ecf. Slot 29 vfr-1219-lean. Parent d87bf4f1e00978b4d8ac55037ac5217b3376fcc5d07e48b310511b3382a51aa0, saved 9f283591e285c5baab9a9c4be8ac13f3b5f2b6ba35d28d37db520a29a2510da3. Verified 39 research paths at full ID by bytes and nonexecutable mode. Clean CLI/MCP 2bb27f6 and same pinned Lean as first experiment. Deterministic Python 3.13. Fresh fixture IDs vary. The research-path check selected cargo fmt only. No Rust suite. Inherited lockfile warning.

    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 5
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-trace/EVIDENCE.sha256"
    PROOF_ROOT="$PWD/research/lean/Proofs" bash research/lean/replay.sh Trace Verifier
    python3.13 -B research/lean/certificates.py
    python3.13 -B research/lean/issues.py
    CHECK_CHANGED_FILES="$(vepo ls 9f283591e285c5baab9a9c4be8ac13f3b5f2b6ba35d28d37db520a29a2510da3 research/lean)" vepo check

Next. Replay the growing library as a whole and check whether the released two-wave schedule comparison loses strength to integer rounding.
