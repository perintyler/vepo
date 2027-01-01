# Transfer to an acquired ordering

Read the five fixture ID ranks and parent edges, try two actual selections, then add a third modeled branch. The original selections test observation correspondence only. They do not meet the three-port lower-bound assumptions.

In the modeled case reserve both an earlier spare and a later port. Delete one redundant middle occurrence for each port before i. The distinct labels are unchanged, and independent graph scoring agrees with membership on the clean model and after adding a crossing. Fresh rows and graph edits are simulated. A general attainment proof for this change remains open here.

20 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Round 2 Computation 02a2fe72beb4f432550a2ae9d9cf0ec0c2c3bed49c84b962b3dd0b02a2cd93ee and Possibility 61178e220f228c799abec650b9448eebaca0ee7383213e8db50204841552e2ea.

## Relation to the release

One fixed question supplies the two answers in Round 2 Algebra. Foundations motivates counting raw occurrences. The Possibility decision bit is faithful to the answer, and the Computation issue of extension size remains separate. See FORKWEIGHT.md, FORKREPEAT.md and FORKSLOTS.md. The [median profile definition](https://repub.eur.nl/pub/25628/EI2011-25.pdf#page=4) includes distance sums over repeated inputs. [Angluin 1988 §2](https://homepages.math.uic.edu/~lreyzin/papers/angluin88.pdf#page=5) distinguishes query interfaces. The result here concerns simultaneous budgets on labels and occurrences of one fixed extension in the specified family. No priority or native implementation claim.

A Sol independently predicted the same mixed lower bound and a candidate construction. Its branch analysis asserted that the surviving score penalty times its raw multiplicity is at least the total surviving multiplicity by the maximal comparison. The maximal comparison eliminates duplicates, so that inference requires more justification. Lean instead charges each occurrence the proved single-omission bound. A separate Sol confirmed the source types and that the capacity includes i while the bonus depends on rank order. It confirmed the mixed upper bound is open in this revision. Both assignments at M433, costs unknown.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3698 from accc06d2a1a5a311de9fd1da6a5d3cacf5b5bf854b83465fa9175e98bb24ea37 to e16079086aeb892698690fdaeadd99af2de433d2b45817f29eabab08717c103e. Sync and all 2375 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. The forkweight_controls.py fresh snapshot rebuilt the WeightExact closure, 629 modules and 2655 named theorems under warnings as errors. Axiom counts overlap, with propext 2532, Classical.choice 2330, Quot.sound 2432 and 123 axiom free. All five controls passed on this isolated build. clean.log is the audit portion of controls.log. The library command is an alternative replay. Evidence identifies the private inventory, with verification limited to the named closure. Python 3.13, deterministic enumerations, disposable IDs vary.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-forkweightdata/EVIDENCE.sha256"
    python3.13 -B research/lean/library.py check Envelope.ForkWeight.uniformPrice
    python3.13 -B research/lean/forkweight_controls.py forkweight_native_control
    CHECK_CHANGED_FILES="$(vepo ls e16079086aeb892698690fdaeadd99af2de433d2b45817f29eabab08717c103e research/lean)" vepo check

    python3.13 -B research/lean/forkweight_controls.py

Next match the mixed bound with a printed witness.
