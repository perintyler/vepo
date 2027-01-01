# Which two-site sums admit exact unscaled realization?

19 December 2026. Round 16 Possibility SHA-256 48e947695e01865b4cf47f3090cc7525fdd966213a634144ddde898183636656, verified manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02. Round 16 Computation SHA-256 4f3198a708ea654140cfadc7f2929ef50a991451c60f6c7114faa1987db65b6c.

## Machine checked

Round 16's two-site alignment prices give Boolean pair factors after equality quotienting. CutModel.Parity.criterion treats any finite list of integer pair tables on Nat-indexed bits. Real asks for one finite list of linebasis documents and one integer offset that work for every assignment, without scaling. This holds iff price parity is constant over assignments. Equivalently it suffices to check parity against the all-zero assignment on single pulses and pairs of distinct pulses. The latter statement quantifies over all natural indices. The executable create groups only the finite support. It succeeds iff Real, and exactCost proves its returned offset and documents work.

Expansion writes each factor as a constant, two unary terms and one product. Group monomials by sorted endpoints, including diagonal products as unary. The pulse tests isolate the grouped coefficients modulo two. Render uses the already verified documents for twice each half coefficient. For necessity the source lengths change by even amounts, so every list has constant price parity. Compare the multilinear representation in [Foldes and Hammer](https://www.jucs.org/jucs_6_1/monotone_horn_and_quadratic/Foldes_S.pdf). The extra step is the iff and executable construction for this concrete document basis.

## Controls and scope

A Sol challenge identified cross-file cancellation. The terms xy and 1+xy can each change parity while their sum stays odd. Singleton tests alone miss xy. On two variables a pair-only screen misses x+y. A separate type review checked the aggregate criterion. Costs unknown. record_parity_control.py compares the compiler with exhaustive assignment evaluation over 580 small lists, including duplicates, reversed orientations and repeated endpoints. It succeeds on 164. Python recomputes each corresponding LF price independently. SequenceMatcher separates the two changes by the common gap.

The representation uses the three targets of linebasis with unrestricted multiplicities and repeated equality variables. It gives no bound of three occurrences per bit or file-count optimality. It treats equality classes as inputs, without checking native Rust behavior.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3430 from b3274b05313e873e87a05bd6693ee2de43a93ac483e6396a419ee17ae0874f67 to c3370eacb423e9687de701d7107efaed5a708c2e84941afa05b4412f47d7cbb6. Sync and all 927 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 791 modules, 3,547 theorems. Dependencies overlap, propext 3,347, Classical.choice 3,069, Quot.sound 3,194, 196 axiom-free.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 16
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-lineparity/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/record_parity_control.py
    CHECK_CHANGED_FILES="$(vepo ls c3370eacb423e9687de701d7107efaed5a708c2e84941afa05b4412f47d7cbb6 research/lean)" vepo check

Next reduce arbitrary targets to short representatives.
