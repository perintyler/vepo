# When every optimum total is free

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

## Machine checked

Scalar.optimum gives an exact m-query family for every m positive. There are m+2 distinct retained labels, a common valid scored cache and the complete optimum total relation supplied freely for all words of length at least two. The objective is the set of all retained labels minimizing the distance at input zero. Deterministic adaptive strategies may choose arbitrary words and receive the winning lexical label and score, or an empty predicate for absence. The least worst-case number of such additional queries on this family is m. This is within two of the general compiler's count. The oracle budget does not include cache building. Free optimum totals are different from free per-label costs.

## Construction

There is one distinguished input zero, m private inputs and one extra input. A and B, the two last-ranked labels, reach all inputs with costs (0,2) and (2,0) on zero versus the rest. Each private label i reaches only zero and input i at (0,2). Alternative i changes that pair to (1,1). In a word containing a zeros and b other occurrences the optimum total is always twice min(a,b). The modified total a+b cannot improve it. Scalar.sameTotals proves equality of the full scalar function, and Scalar.insulated proves every query distinguishing variant i must name i on the baseline.

The shared cache uses [0,i] for every private label. Use all nonzero inputs once with m+2 zeros for A and one zero for B. All seeds win, include zero and cover their respective winning inputs. At zero the minimizer set consists of A and every unchanged private label. The common scalar function and cache select the same strategy tree. Along the baseline trace each alternative must therefore have its own distinguishing query. The matching scan asks [0,0,i] for each i. Its optimum total is two. The name i appears iff unchanged.

## Comparison and limitations

See [Buhrman and de Wolf on decision tree sensitivity and certificates](https://homepages.cwi.nl/~rdewolf/publ/qc/dectree.pdf) and [Nisan's block sensitivity approach](https://epubs.siam.org/doi/10.1137/0220062). The transcript counting is standard. The additional constraint is an identical entire scalar relation and identical all-input winning seeds despite many independent alternatives to rule out. These optional rows have off-diagonal zero costs. No DAG or native query claim follows. A fresh Sol critic confirmed the balanced and global seeds and flagged reliance on repeated symbols. A second Sol confirmed the free information and baseline trace interpretation. Costs unknown.

scalar_control.py checks all length-two and length-three words for m=1 through 6, 1,486 words in total. The direct scalar check holds in all alternatives and every change has the baseline private label. The separate signed decoder recovers the desired labels with m+2 requests. The disposable chain singleton checks that decoder against a small parent relation. Only the stored ranks and parents are native.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3302 from ec6036b180005cf893789c17f523c180a528b415f473d4bca9a1ffb08ce01258 to 83183dd57f42da36e9269f0cfdad51ab4cfc254657bc3b65f64380e71ebe3d0c. Sync and all 554 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 462 modules, 2,364 theorems. Dependencies overlap, propext 2,230, Classical.choice 2,024, Quot.sound 2,112, 132 axiom-free.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-scalar/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/scalar_control.py
    CHECK_CHANGED_FILES="$(vepo ls 83183dd57f42da36e9269f0cfdad51ab4cfc254657bc3b65f64380e71ebe3d0c research/lean)" vepo check

Next test the same obstruction on finite unit-edge DAGs.
