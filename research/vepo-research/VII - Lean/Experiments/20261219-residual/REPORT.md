# Which hidden targets can affect a request prefix?

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

## Decision rule

Fix one old history and its visible names. Two requests of length at least two may be followed by any identical suffix, after any common legal addition to the graph. To preserve all Round 2 graph answers exactly, retain

1. the prefix's ordered maximal list,
2. precisely those target IDs that can win for this prefix followed by some word of visible old inputs, including the empty word,
3. for those IDs only, their total prefix costs minus the smallest prefix total.

An empty target map handles permanent failure. For raw winner IDs with absence, omit the first item. In both cases the test is necessary and sufficient. Hidden targets can be essential. Other hidden targets can be reachable from every prefix input and still be discarded. Requiring equality on all the reachable columns would lose valid reuse.

Equivalently the raw responses on old suffixes must agree and the winning totals must differ by one fixed additive constant across all successful suffixes. Merely agreeing on winner IDs on old suffixes characterizes the variant where no new vertex branches. Allowing even one new binary fork gives the entire unrestricted equivalence. The family of tests uses variable unary chain lengths and both orientations. This is neither a single test nor a bound on total probe size.

## Definitions and proof in Envelope.Residual

Envelope.Row is a relation on source, target and natural path length. Absence means no path. Picks selects least total then least ID and requires at least two inputs. Prefix.Raw compares those predicates after legal separated extensions. Prefix.Full compares MaxKey.answer including the maximal list and the repeated comparison on that list. Probe.Bound imposes a common finite upper cut on visible IDs and targets, and requires old row sources to be visible. No unit diagonal, old metric or target visibility is needed. Strict, transitivity of distinct reach on visible labels, is used only for the maximal-list update. The core sufficiency proof needs no upper cut.

* LiveTargets.projected follows the routes of a winning old target to the first visible entry of each suffix path. The prefix already rules out any fresh target. Every alternative for those entries can use the same fresh routes. Thus some old-only suffix selects that winner. To prove sound, transfer its feasibility to the second prefix, attain a second optimum and project it as well. Comparing just those two candidates cancels the common shift. No assumption about how the remaining columns compare is needed.
* ChoiceRamp.choice adds k unary steps above one entry x and a top vertex also pointing to y. For a target the two route tolls are k+1 and 1. ChoicePrice.price computes the winner by comparing the two optimized old answers when those winners differ. PriceLink.adjacent uses all k in both orientations to recover the integer difference of the two optimal totals, including lexical ties. Subtracting suffix contributions equates the prefix shifts at the two winners.
* PivotSuffix.sameLength changes one position at a time to a fixed prefix entry. Every former feasible winner remains feasible at that step. This compares any two feasible suffixes of equal length through one constant word, even when replacing one suffix directly by another would hit failure. HiddenPrefix.both and pad repeat a whole winning request without changing its winner. A product of the two request lengths gives equal lengths after removing the common first prefix. This joins the shifts across different lengths. HiddenPrefix.rawLaw and fullLaw quantify over any extension class containing Simple.
* ResidualCode.codeLaw makes equality of the normalized map and maxima exact. The minimum itself occurs at a live ID whenever the map is nonempty. alignment proves the old-only version with the fixed offset. WinnerSupport.support shows that live membership depends only on which inputs occur in the prefix. Replication and permutation supply any missing multiplicities. rightCode proves preservation of key equality on appending common old operands. These definitions use classical choice. An executable general liveness algorithm remains open.
* UnarySuffix.unaryLaw and ForkBoundary.unaryFull use uniqueness of projected entries with no distinct parents at a fork. Repeated equal parents are harmless. sharpFork uses the edge 0→1 and prefixes [0,0] and [0,0,0]. An old 1 forces 1, otherwise 0 wins. One fork with unequal route tolls exposes the changing gap. smaller hides 1 so that the gap becomes unobservable even with arbitrary extensions.

Fresh Sol independently proposed interpolating two winning words with one adjustable choice at each position. The prefix pivot sharpens the construction to one branching vertex. A different fresh Sol reviewed the final types and confirmed the quantifiers, assumptions and probe distinction. Inference costs unknown. Draft compilation caught ambiguous singleton names, resolved by qualifying Prefix.singleton.

The closest normalization here is potential reweighting in [Mohri, Pereira and Riley, pp. 10–11](https://cs.nyu.edu/~mohri/pub/csl01.pdf). Our additional question is which costs can be reconstructed from IDs alone under graph additions. This extends the preceding all-visible prefix theorem. The original history question concerns changing graphs on fixed requests. No claim of priority or minimal encoding length.

## Finite controls and correspondence

residual_control.py enumerates all 256 two-input, two-hidden-target tables with entries absent or 0, 1, 2. It compares xx and xxx. At most seven y repetitions suffice to find all live columns in this family by the two-column deficit bound. Tests gave 130 equal cases without a discarded common column, 90 equal with at least one discarded, 18 separated by old inputs and 18 by a fork after the old tests passed. The two reversed target rankings and an always-dominated column are explicit controls. For instance x has costs (1,2) and y has (absent,1). A suffix containing y must select the second target, while x alone selects the first. Toll difference 3 against x gives (7,6) versus (8,8). Lexical order switches the winner.

residual_fixture.py creates a disposable CLI history. Only two sibling inputs are exposed. Their parent and root have costs (2,4) on [left,right] and (3,6) on [left,right,left]. Only the parent can win from this interface. BFS over actual stored parents found equal graph answers on 85 suffixes through length three, including a child and a composition. An out-of-interface root operand forces the root. CLI composition of the original prefixes gave a conflict with marker 0 versus a clean result with marker 2. Reusing a payload or conflict bit on this graph key is unsound on this fixture. Interface restrictions are experimental. The CLI does not enforce this model and the proof does not certify the Rust path or native realizability of arbitrary ramps.

## Reproduction

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. Clean CLI and MCP 2bb27f6. Guarded op 3223 from 31f21cfffa022a6bffd33f75e7f6d10884e0e9f2b87661f1fe4c83f1c28ca69d to 85f15914ee3e60ac9b620cbb06e897039d9c5e308d34f12dad76178a08be4f74. Slot sync and 332 paths, bytes, modes and full ID verified. Usage review found no recurring Vepo failure. Configured formatting passed with the host lock advisory. No Rust tests selected.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-residual/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/residual_control.py
    python3.13 -B research/lean/residual_fixture.py
    CHECK_CHANGED_FILES="$(vepo ls 85f15914ee3e60ac9b620cbb06e897039d9c5e308d34f12dad76178a08be4f74 research/lean)" vepo check

Next ask exactly which pairs of winners have their relative costs forced by old inputs alone, and when this removes all value from branching.

Pinned Lean 4.37.1 (6be762c4573d467cf3159beda61a8e74cc269a36), Std. Clean replay checked 1,428 theorems in 271 modules. 99 axiom free, others within propext, Classical.choice and Quot.sound.
