# The finest additive partition of the decisions in one file

20 December 2026 UTC. Round 16 Possibility SHA-256 48e947695e01865b4cf47f3090cc7525fdd966213a634144ddde898183636656, verified manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02. 

Possibility asks how to derive local factors without enumerating masks in long files. Map LF records injectively to CutModel.Records.Word letters. A Residual.Site reads one free Boolean index and chooses one of two words. Identical choices model fixed text. Concatenate selected words in file order and allow a decision index to recur. The target and file boundaries are fixed. Energy is unit insertion/deletion distance, source length plus target length less twice the longest common subsequence score, certified by Alignment.costLaw. All assignments of the free indices are allowed after equating copies.

Compare [Tiskin, Semi-local string comparison, chapter 4](https://arxiv.org/pdf/0707.3619#page=46) for simultaneous LCS comparisons against substrings and [Tinós et al., Partition crossover for continuous optimization, §2](https://www.cmap.polytechnique.fr/~nikolaus.hansen/proceedings/2021/GECCO/proceedings/proceedings_files/p627-tinos.pdf#page=3) for variable interactions and decomposition. We use suffix scores to discover interactions directly from ordered binary choices, including equality across repeated sites. There is no supplied decomposition or arity bound. No priority or runtime claim. The software boundary is explicit. M217 checks Vepo marker bytes. Native hunk extraction, Rust semantics, general lexical constraints and native optimization are outside these proofs. Costs unknown.

## Machine checked

Residual.additiveLaw holds for any integer function supported on a finite list of decision indices. Additive means one constant plus a finite list of terms, each depending only on supported decisions of a single tag. Such an expansion exists exactly when every pair with distinct tags has zero mixed difference in every context. Necessity follows term by term. Conversely the marginal for each decision is unchanged by editing any other tag. telescope enables the supported indices successively from an all-false baseline. This decomposes without a degree assumption. Omitting the support condition would admit functions depending on unlisted indices in the local test.

decomposes and finestLaw apply this equivalence to the actual file energy. Use M216 to join pairs with any nonzero difference. M210 supplies a verified connected component routine. The valid partitions on used indices are exactly the coarsenings of its result. This characterizes the unique finest partition without imposing canonical numerical labels. It need not minimize term count or computation. The Sol challenger suggested a polynomial argument. The independent type audit confirmed the scope of the direct telescoping proof and the restriction to the supplied support.

The Python control used sums of single-tag projections for 2,058 taggings and checked the exact partition. A separate disposable Vepo repository tested readback by ref and full ID for eight three-record marker masks. All eight strings matched. Direct LCS on those strings with one zero record as target gave the interaction set {0,2} for the first pair and one component. These inputs use fixed length alternatives. The initial escaped LF mistake and later dictionary unpacking error in the fixture harness were corrected before saving. See AMENDMENT.md and both retained drafts. No Vepo implementation failure.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3602 from 6b9f774eaa2aab5bf10b0df4bd9e583fe76c23df1f383eb3a9b3ab26ad4bc972 to ab604cd3f14fe8a1a7bffc5705d4d781d0607cdb10599e62b2a9c8fd75328e93. Sync and all 1482 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 1,256 modules and 5,076 named theorems. Overlapping counts include propext 4,832, Classical.choice 4,389 and Quot.sound 4,597. 239 axiom-free. Six controls passed from a fresh shared build of 405 modules. Individual scripts can also be run independently from the Slot. The worked SUFFIX.md example returned [0, 2] and 1.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 16
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-rowfactors/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/suffix_component_control.py
    CHECK_CHANGED_FILES="$(vepo ls ab604cd3f14fe8a1a7bffc5705d4d781d0607cdb10599e62b2a9c8fd75328e93 research/lean)" vepo check

    python3.13 -B research/lean/suffix_controls.py

Next bound the number of possible rows.
