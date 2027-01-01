# Which ancestor colors survive input reduction?

Round 2 Algebra 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1 and Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Round 6 Algebra f999d3d73eb2282219722875a5fe41cb44761557b655c398a3d27f64b5dafbbd, manifest 644a4864b05f50366f87453d1f9cc53215f82aaef7390fcd143eecf8e4d9837b.

## Checked result

**Two histories agree on every reduced winner color exactly when they agree on every raw winner color and every visible directed reachability bit.** In the Round 6 color and append model, raw agreement already guarantees those reachability bits. A given query can change its result during reduction even though the equivalences coincide over all continuations.

In Envelope.Leaves the predicate Suite compares two bounded row relations on a fixed visible set. Each permitted continuation is a finite legal parent extension with all fresh ranks at least B, larger than all old ranks. Each common fresh paint is drawn from a fixed set of total Boolean functions. Parent count is capped per fresh vertex. Both suites treat a missing answer as distinct, including on words reduced below two inputs. Each side computes its own maxima in the reduced suite. This uses the Round 2 stable deduplication and ancestor removal rule and the Round 6 minimum total and then lexical order.

ExactReach.exactCriterion applies for any positive cap, any nonempty set of permitted paintings, and a self-path at each visible label, at any cost. No transitivity or antisymmetry is assumed. The proof separates three implications.

1. Leaves and Offset append a distinct private child for each occurrence. stable proves the new word survives intact. shifted gives the exact score increase of one per occurrence for every feasible candidate, in both directions. No leaf is a common candidate. Reduction.recoverRaw gives raw agreement from reduced agreement using only boundedness and permission for one parent.
2. For a reach x to y, compare a new child of x with y. There is a common candidate by the self-path at y. If reach fails on the other side, the child and y are incomparable there. Raw agreement supplies a common candidate there too. Only the first side drops to length one, contradicting reduced agreement. This is necessary in ExactReach.
3. Old directed reach equality propagates through identical appends. reduceWith transports colors on the resulting common reduced list.

Reduction.equivalent drops the extra reach test for cap at least two and UnitRows, namely zero self cost and no other zero cost. For each visible y and orientation it suffices that some permitted painting at B differs from the old color at y. detectColor uses a path of length n from x to y, the word x followed by n+1 copies of y, and the late-root probe at threshold n. A different old winner costs too much. The root itself has a contrasting color. This is a sufficient condition, with no classification of all adequate palettes.

Monochrome.unaryBlind and paletteBlind refute unconditional removal of either condition. Visible 1 reaches 2 on one side. On the other, 1 and 2 have only their hidden root in common. Old colors are black. A one-parent extension cannot separate them by raw colors even with arbitrary fresh colors. With all colors black no parent cap helps. The reduced word [1,2] gives missing versus black.

A fresh Sol independently found the private leaves and the monochrome control, and suggested a bounded-vertex marker variant and a fixed-budget obstruction. Those last two suggestions remain outside this formalization. A separate Sol confirmed the type scope and quantifiers. All costs unknown. Early scripts required fixing a dependent list index and explicit decidability. A repeated SQLite fixture exhausted descriptors because the transaction context left connections open. The retained failure log precedes explicit closing in leaves.py. The corrected harness passed twice.

## Correspondence

maximal.py compared 25,600 paired cases, 3,000 unary and 7,162 individual absent results. In each of eight disposable Vepo repositories, private children turned the masked raw cost-three tie from the prior experiment into an incomparable cost-five tie. Both compose orders conflicted in all six cases with marker-1 ancestor ranked before marker-0 root. In the other two, both orders yielded marker 2 without conflict. Clean saved replay gave five and three respectively. The assertions use generated IDs, recorded parent rows, independently computed distances, command conflict reports and marker reads. This does not show different results at fixed IDs. The command does not directly report the chosen comparison ID.

Source correspondence is to crates/vepo-core/src/store.rs lines 1487–1589. No Rust refinement proof, arbitrary-ID synthesis, general conflict rule or content preservation claim. [Grandoni et al., introduction](https://arxiv.org/abs/2007.08914) define a DAG lowest common ancestor by exclusion of common descendants. That differs from minimizing the distance sum. The reduction here removes ancestor inputs and does not remove nonlowest candidate bases.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, base d6036f206787580a4b0f6d8548b43e1579589ecf. Guarded op 3097 from 3fc8f8754a373c12015d6bcb87bad0c26de4da5b2d16541f7bcbc83a81cf430d to d8e7f352961f71a91de10b36c8e1c73dd232e5334ea509b2045fddda8261dac5. All 58 paths checked by mode, bytes and revision. CLI/MCP clean 2bb27f6. Python 3.13. Cargo fmt only, inherited host lockfile warning, no Rust tests.

    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 6
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-maximal/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/maximal.py
    python3.13 -B research/lean/leaves.py
    CHECK_CHANGED_FILES="$(vepo ls d8e7f352961f71a91de10b36c8e1c73dd232e5334ea509b2045fddda8261dac5 research/lean)" vepo check

Lean 4.37.1 checked 38 modules and 247 named theorems. Thirty-three are axiom-free. Overlapping counts are propext 214, Classical.choice 181 and Quot.sound 193. Next isolate strict distance reversals without ties and then revisit the newly verified Round 8 canonicalization theorem.
