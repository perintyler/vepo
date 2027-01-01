# When a projection key survives an edit

19 December 2026. Round 14 Algebra, Congruence and normal form. Released algebra.md SHA-256 18ef2c0406817eafc98131663b242e101b0cfaa22ea967e03b93eae87dcbb563, manifest b81fd4e5278455f7ad2855a4a3109d6c0dc2392332401e07ae56abc1e558758f.

## Result and decisions

Suppose the stored key for a finite nonempty set of possible inputs gives all attainable tuples on at most k positions. An independent operation can emit several outputs or none from each input. If input positions are finite, we can recover every permitted output observation from the key exactly when each attainable observation at each legal input has a certificate of at most k positions. Every legal input agreeing on those positions must allow that observation. The certificate may depend on the observation and input. The alphabet and legal domain can be infinite. A single insertion into a menu always suffices to witness failure.

MenuLaw (namespace Menus) represents a menu as a predicate with nonemptiness and finite list cover. Equal compares existential hits. Projection.tuple translates to universal tests on lists, including repetitions and width zero, since one can forbid a single tuple. sharedKey gives equality of Shared.Key on complement masks. This connects the characterization directly to the preceding observational and cache comparison results. MenuMap.image unions independent possibilities. reduction moves the output observation upstream by existential preimage. guardLaw and exactMap give the sharp criterion for arbitrary input tests containing truth. For every positive point and every finite comparison pool there must be a matching positive input test that forces the observation on that pool. Otherwise take all legal negatives in the pool. The truth test ensures this menu is nonempty. Adding the point changes the answer and leaves all test hits unchanged. For sufficiency take the other menu as the pool.

Projection.cylinders translates Force to coordinate certificates. finiteCoordinates collects one negative for every bounded coordinate list if all global certificates fail, yielding finiteMap. For arbitrary menus including empty and infinite ones, unrestricted gives the global condition without a truth test or finite coordinates. compose proves closure with legality of intermediate results. InfiniteMenu.finite and unbounded refute replacing the pool condition by a global certificate for finite menus on arbitrary coordinates. Take zero and all binary sequences that switch permanently to one after n. Equality to zero is determined by one late coordinate on every finite pool and has no finite certificate at zero on the whole domain.

TraceMenu.logs makes deterministic trace preservation on finite coordinates with decidable values and replies equivalent to an anchor-specific correct checker taking at most k reads at its own anchor. This leaves fallback cost unbounded. UnaryMap.unaryLaw specializes exact deterministic outputs on the full product to constants or functions of one fixed coordinate at width one. adaptiveSupport refutes a fixed pair at width two. A Boolean multiplexer has a two-read certificate at every input and uses three positions across inputs.

Routing.stage reads a literal or input selector at each output. routed, routeEq and prefixEq prove independent two-sided sequential congruence, even for arbitrary sets of alternatives. LiteralForm.normalized proves equality exactly by literal sets and selector sets erased at saturated rows, for nonempty families and a different letter available for each letter. SharedBit.widthOne and collapse sharpen the shared-choice warning. For two families indexed by the same type at a concrete input, attach the same binary labeling of indices. Quantify over every labeling. Width one sees precisely the original width-one key. At width at least two with distinct tag letters agreement forces identical words at each index, since a tag can single out one index. A fixed tag alone need not do so. No visible failure, order, count or timing is modeled. No proof of the complexity thresholds, class count or factorization is claimed.

## Evidence and audit

Independent Sol challenge identified the finite-pool issue and a step-function control. A separate Sol inspected the actual Lean types including the quantification over tag functions. Costs unknown. [Benedikt et al.](https://arxiv.org/abs/2003.05898) study monotone determination for recursive queries and views. Here independent output union and a single-point witness give an explicit certificate condition for equality on finite menus, with separate trace and composition consequences. No priority claim.

menu_control.py enumerates all 256 relations from two bits to one, comparing menu equality with certificates. 100 preserve width one, six of those deterministic. The other 156 have one-addition witnesses. All 136 families of one or two distinct two-position routes yield 100 different signatures in bijection with computed forms. Of 4,096 ordered pairs of three-choice tables, 1,380 agree at width one but differ under some tag at width two. Exactly 64 agree at width two with every tag. Python checks are bounded independent evidence. These operations have no assumed Vepo interface. Prior native fixtures do not test the abstract menu language.

## Replay

Owner ~/repos/vepo, Slot 29, base d6036f206787580a4b0f6d8548b43e1579589ecf. Clean CLI/MCP 2bb27f6 at launch. Guarded vfr-1219-lean op 3158 from 542049874537f695c569d8fbc47e01727c771db38baf879e16f1d4dce55fd620 to 497577c4f67bfb01fe059c6a7d21e411da1fe6c5fd1b52c6fd9dd24a3e3e9a7d. All 140 saved paths verified by mode, full revision and bytes. Configured check selected cargo fmt only with inherited host lock warning. No Rust tests selected.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 14
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-projections/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/menu_control.py
    CHECK_CHANGED_FILES="$(vepo ls 497577c4f67bfb01fe059c6a7d21e411da1fe6c5fd1b52c6fd9dd24a3e3e9a7d research/lean)" vepo check

Lean 4.37.1 clean replay checked 106 modules and 626 named theorems. 73 axiom-free. Overlapping counts propext 553, Quot.sound 512 and Classical.choice 482. Main equivalences use only these standard axioms. Next ask when projected support fixes probabilities on arbitrary inputs in verified Round 15.
