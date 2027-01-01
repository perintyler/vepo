# Check the executable packet

LadderPacket.printed and LadderReport.outputs relate the emitted extension to walk scoring. check verifies the computed Boolean against unrestricted class membership given an acyclic cover, an exposed bound, T≥B, Domain and old sources below T. The abstract sense is noncomputable. The emitter and checker are executable. bill verifies distinct raw IDs and row keys, N+M positions and 2+2N+3M fresh rows.

Read all parent edges and the order of the five IDs of an isolated Vepo fixture. Test two acquired selections and a simulated third branch before and after adding a five-edge crossing. Repeat with too small a cover. The modeled out-of-contract case was the only disagreement with full membership. The fresh continuation and rank manipulations do not establish native Vepo behavior.

20 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Round 2 Computation 02a2fe72beb4f432550a2ae9d9cf0ec0c2c3bed49c84b962b3dd0b02a2cd93ee and Possibility 61178e220f228c799abec650b9448eebaca0ee7383213e8db50204841552e2ea.

## Interface and comparison

Round 2 Algebra defines the two winner observations from the same continuation. Foundations motivates counting positions per fixed question, Possibility the class bit and Computation the separate cost of printing the continuation. FORKLADDER.md gives the definitions, assumptions, examples, replay and limitations. The earlier ForkDual test incurred one additional input in the long-path case and did not exploit the all-earlier ordering. The new construction charges each visible destination just one step on its own middle input and two on all other middle inputs. A shared chain preserves the reduction without making a missing port cheap on its omitted upper input.

The [median profile definition](https://repub.eur.nl/pub/25628/EI2011-25.pdf#page=4) uses distance sums on repeated inputs. [Dorfman 1943](https://jhanley.biostat.mcgill.ca/bios601/Likelihood/Dorfman1943PooledTests.pdf#page=2) illustrates grouping and [Angluin 1988 §2](https://homepages.math.uic.edu/~lreyzin/papers/angluin88.pdf#page=5) distinguishes query interfaces. Here the same extension must realize both membership tests and the exact lower bound proved by ForkExit and ForkToll. The result is specific to this interface and DAG family. No claim of global priority or optimal printed size.

A fresh Sol found that ordinary two-layer pooling alone leaves the endpoint equality case unresolved. A separate Sol reviewed the exact price, row bounds and explicit Isolated hypothesis, and flagged a potential incompatibility if the pooled result used the same answer type. On reinspection with the added LadderFields.difference proof, it confirmed that the one-field and two-field interfaces differ. Both assignments recorded at M418, costs unknown.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3693 from a1a47740cd61f4546ac082c0de7e02d97b5040e396a437112901468ee83366c3 to 9d8e1945a66aaf1b554b1f538d64525afba950fcb9425fa1c7142e1f8eb381ad. Sync and all 2321 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. The forkladder_controls.py fresh snapshot rebuilt the LadderFields closure, 596 modules and 2557 named theorems under warnings as errors. Axiom counts overlap, with propext 2435, Classical.choice 2242, Quot.sound 2340 and 122 axiom free. All five controls passed on this isolated build. clean.log is the audit portion of controls.log. The library command is an alternative replay. Evidence identifies the private inventory, with verification limited to the named closure. Python 3.13, deterministic enumerations, disposable IDs vary.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-forkladderdata/EVIDENCE.sha256"
    python3.13 -B research/lean/library.py check Envelope.ForkLadder.difference
    python3.13 -B research/lean/forkladder_controls.py forkladder_native_control
    CHECK_CHANGED_FILES="$(vepo ls 9d8e1945a66aaf1b554b1f538d64525afba950fcb9425fa1c7142e1f8eb381ad research/lean)" vepo check

    python3.13 -B research/lean/forkladder_controls.py

Next remove the spare-rank interval hypothesis.
