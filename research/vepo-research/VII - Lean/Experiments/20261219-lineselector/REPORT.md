# The selector obstruction survives concrete LF pricing

19 December 2026. Round 16 Possibility SHA-256 48e947695e01865b4cf47f3090cc7525fdd966213a634144ddde898183636656, verified manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02. Round 16 Computation SHA-256 4f3198a708ea654140cfadc7f2929ef50a991451c60f6c7114faa1987db65b6c.

## Machine checked

CutModel.Records.recordSharp gives a list of two-site record instances for each k. After equality quotienting the minimum number of variables whose deletion balances the interactions is k. The minimizer family has Width w iff w ≥ 2^(k+1). That many literal entries are necessary in the worst case to witness infeasibility. The interface contains two visible bits per selector word. It excludes selector bits and private auxiliary decisions. All tests through one less entry agree with the free constant objective. Some adaptive observer distinguishes the sets of possible logs. The earlier nonadaptive full scan already suffices.

The proof transports the exact selector example along Records.universal, preserving its signed relation and all minimizing assignments. Each file still has two one-line versus three-line replacements, with a single common gap. All target words have at most three records. Some files use two copies of the same equality bit. This transfer uses unrestricted numbers of copies per bit.

Parity shows that for any fixed target, equal source-length parity forces equal cost parity. NoOdd lifts this to all documents of the basis. Necessary proves that representing an objective attaining consecutive integer values up to a common offset requires an even integer scale. The available factor two is the smallest universal positive integer scale. No bound on the minimum number of documents. Joint Sol review verified the quantifiers, target tables and parity restriction.

## Checks and boundaries

record_basis_control.py runs SequenceMatcher on concrete LF records with a unique common gap. A separate row recurrence reproduces the three tables from direct insertion and deletion costs. Lean exports document lists and offsets for all 81 tables with entries in {−1,0,1} both on distinct variables and on a repeated variable. Python compares all assignment prices. It also checks 1,060 lifted assignments in the first three selector sizes. At k=0,1,2 the translation gives 15,50,140 documents and offsets 77,252,700. The first evaluation driver needed an explicit Nat.testBit annotation before returning data.

The file list implements the mathematical objective after equality quotienting. Different copies can use distinct record contents with the same local equality pattern. No claim that native code parses the declarations, generates the equality classes, or enforces implementation limits. No full Rust compiler, Vepo optimization, timing or complexity claim. Costs unknown. Compare the standard polynomial representation of Boolean prices discussed by [Foldes and Hammer](https://www.jucs.org/jucs_6_1/monotone_horn_and_quadratic/Foldes_S.pdf). These checks supply concrete LF terms for the signed coefficients, without a novelty claim.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3424 from f9c782c558cbce2f9772da98e403091cf7f5bc92b79a23326cc8bcd95b52b72f to b3274b05313e873e87a05bd6693ee2de43a93ac483e6396a419ee17ae0874f67. Sync and all 912 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. Two guarded additions. Op 3422 from ed9d192d5ec2a9d4548fc92ebb4e3789b88cf88f533e44ebe19b9280f4b5a7b7 to f9c782c558cbce2f9772da98e403091cf7f5bc92b79a23326cc8bcd95b52b72f added all nine Lean modules and the alignment control. All 911 paths verified and configured formatting passed. The first direct alignment replay started at that revision and finished after the follow-up, which only added the omitted solver control. The full combined replay is at the final ID. No other saved files changed. 779 modules, 3,507 theorems. Dependencies overlap, propext 3,307, Classical.choice 3,032, Quot.sound 3,157, 196 axiom-free.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 16
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-lineselector/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/record_basis_control.py
    CHECK_CHANGED_FILES="$(vepo ls b3274b05313e873e87a05bd6693ee2de43a93ac483e6396a419ee17ae0874f67 research/lean)" vepo check

Next characterize unscaled realizability.
