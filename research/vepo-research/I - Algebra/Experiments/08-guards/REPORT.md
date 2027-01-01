# Exact compilation of guarded tree transactions

This Python 3.13 research prototype answers three questions about a fixed sequence of edits. Which snapshots accept it? Which leaves would change? Which original values would be lost? No Git or Vepo state is mutated.

    python3.13 -B research/delta-algebra/test_guards.py -v
    python3.13 -B research/delta-algebra/git_replay.py

Run the second command from this Git repository with the pinned history available. It reads full typed manifests at a fixed revision and its first-parent ancestors and counts logical operations. Run both with assertions enabled.

## Observation

A tree is a finite prefix-free partial function on nonempty slash-separated byte components. A leaf includes its mode and object identity. Equality assumes readable immutable objects. Paths are logical names, with no OS aliasing, symlink following, or filesystem writes. Put checks an exact leaf, presence, absence or any value, and requires the resulting shape to be valid. Delete requires presence or an exact leaf. Move requires a present or exact source and a distinct vacant destination, checking shape after source removal.

A transaction returns the whole final tree or a single atomic failure. Any future operation on that output preserves equivalence. If a caller needs the original first diagnostic, retain the submitted script and run it on rejection, as in test_guards.py. Two equivalent plans may have different diagnostics. Exposing intermediate states, author metadata, acquisition errors or ancestry also changes the contract. See ENVELOPE.md for a separate graph observer.

## Example

From this directory import the module in Python 3.13.

    from guards import *
    edit = compile_edits([move(b'a', b'd/x'), move(b'd/x', b'a')])
    assert edit.updates() == ()
    tree = {b'a': Leaf(0o100644, b'f'), b'd/x/old': Leaf(0o100755, b'g')}
    assert apply(edit, tree) is None
    assert separate(edit, Plan()) is not None

No final writes are needed. The intermediate move still excludes a whole region of possible inputs. A swap of two scripts is valid exactly when compose(a, b) equals compose(b, a). For a useful swap also require a nonempty success domain. None is the everywhere-failing plan. Plan() is identity. Use constructors on valid inputs. A distinguishing tree can contain synthetic leaf identifiers.

## Why equality decides substitution

Retain the prefix-minimal touched roots. Their region contains all paths comparable with any root, including equality. A plan describes every leaf in this region with two finite patterns. The input allows only listed slots with exact, present or optional values. Slots are pairwise prefix-incomparable. The output has fixed occupancy, with constants or linear references to required nonexact input slots. Everything outside passes through.

One instruction has this form because any other comparable input would block its source or destination. For composition the region is the union. Check all left outputs against the right input pattern wherever they overlap. A missing required slot or a forbidden leaf rejects all inputs. Propagate exact right guards on variables to the originating input. Right slots outside the left region are independent original inputs. No such slot can conflict with a left slot, since it is incomparable with every left root and every left slot lies at or below a root. Preserve left outputs outside the right region and substitute terms into right outputs. A refined variable has no residual use because moves are linear and exact inputs become constants. This gives closure, including moves between comparable paths. Induction gives associativity and permits a balanced parallel reduction.

For uniqueness assume infinitely many possible components and at least two typed leaf values. Recover the roots from the success domain as the prefix-minimal paths with infinitely many impossible immediate children. At or below a root only finitely many slots are possible. Elsewhere infinitely many fresh children remain available and only finitely many are excluded. The domain now determines every slot by projection. Variables are independent, so distinct normalized output terms differ on some input. Thus syntax is canonical. With fresh symbolic values, two assignments per plan, all optional slots missing or all present, suffice to expose different slot constraints or output terms for common roots. For different roots use a fresh forbidden child outside the other region. See separate().

For q possible typed values, suppose d required nonexact slots disappear and o optional slots are overwritten. Each successful result has exactly q^d (q+1)^o preimages. The tuple of lost slots attains the minimum number of undo labels. For a successful input t and output u save {p: t.get(p) for p in plan.lost()} and call undo(plan, u, saved). Only trust output and saved data from the same transaction.

At bounded path length each combine uses expected linear dictionary work plus sorting. Balanced compilation of n operations uses O(n log² n) expected work and O(n) live pattern entries, with input and output size counted per level. Unbounded paths add prefix slicing and comparison costs. apply scans a full manifest. The specialized exact-guard replay maintains subtree counts to avoid that scan. Compilation, maintaining the index, preserving original scripts and handling rejection cost work too.

For background see [Csirmaz and Csirmaz, Theorem 4](https://arxiv.org/pdf/2302.09666), where canonicalization can enlarge the successful domain. Here both domain and effects are observed.

## Round 3 experiment

Source d6036f206787580a4b0f6d8548b43e1579589ecf. Vepo clean 2bb27f6. Python 3.13.12. vfr-1219-algebra input b6e66f6c1bf475c810d27029ebe5764fa2c8a269496df8cb3bb440cf7e1dbd6e, resulting 1e0ed7a467738006cabefba57924fd6d7af1ecf3035dd394eb639f356772b89f. GUARDS.md and the three Python files under research/delta-algebra. The configured check with CHECK_CHANGED_FILES scoped to the four new paths ran formatting only. Separate Python tests and replay passed on saved bytes. All 83 preexisting overlay paths matched in content and executable flag. One temporary research note inadvertently saved at Slot root was preserved with the evidence and removed before integration.

**Independent trials.** A fresh author derived symbolic pullback and prefix guards. A separate blind challenger proposed a more general default-child trie and the p→p/a→p versus p→p/b→p equivalence. A third validator emphasized that exact origins must fold to constants, as implemented, and reported 9,900 independent table outcomes over 99 trees with a fiber check. Validator account retained separately, original inline script unavailable. All three gpt-6.2-sol. Per-role inference cost unknown.

The lead step interpreter enumerated 18 primitive edits to depth three inclusive on 121 trees. Modes differed even at equal object ID. All 12,835 successes agreed with the compiler and undid exactly. All 734,340 failures were rejected, with original diagnostics recovered by fallback. Of 324 ordered pairs, 94 commute with nonempty success, 128 differ, 102 fail in both orders on all inputs. All 141,246 unordered pairs of the 532 observed normal forms including failure yielded a valid distinguishing input. Extra regressions include symlink mode, exact guards pulled across move, and blocking by an untouched descendant.

**Pinned history.** Each of 249 first-parent transitions includes all raw Git tree differences, deletion first, no rename inference, merge treated as first-parent delta. Every one of 249 serial and 290 block endpoints matched independently read ls-tree manifests by mode, path and object ID. One perturbed guard per block rejected in both executors for plans (full scan and indexed). Git comparisons do not inject acquisition faults or replay human intent. Revision IDs from the first-parent list joined by newline without trailing newline hash to 439f571f0301e60c2947d1d07335adfd740a3bb9eb4953bf591769ca34c7fa64 with SHA-256.

| Grouping | Exact value probes | Shape probes | Slot writes | Index counter changes | Binary combines | Pattern entries offered to combines |
|---|---:|---:|---:|---:|---:|---:|
| Sequential | 1324 | 1612 | 1756 | 1626 | 0 | 0 |
| 1 commit | 1324 | 1612 | 1756 | 1626 | 1507 | 18020 |
| 8 commits | 711 | 1612 | 1143 | 1626 | 1724 | 27961 |
| 32 commits | 334 | 1612 | 766 | 1626 | 1748 | 32683 |
| All from empty | 0 | 1612 | 425 | 1598 | 1755 | 35862 |

The empty start can exaggerate savings. Replaying the last 121 commits from parent 2b457cf22893772b92a46ea8ea0b8f1aa32b1733 with 106 leaves reduced value probes 698→71 and writes 1017→390. Both used 1265 shape probes and 1265 index updates. Compiling these 1017 edits used 1016 combines on 21485 pattern entries. The first runner redundantly checked absence before a zero subtree count and left a membership check uncharged. Results above use the corrected baseline and plan-only root membership. Raw first trial retained. These are instrumented logical operations on in-memory manifests. Counts exclude sorting, dictionary work, acquisition and diagnostic fallback. A counter change can involve several physical accesses. One-use compilation could cost more. No timings or net savings estimate.

**Negative result.** Of 248 adjacent commit pairs, the 98 with disjoint touched regions in the sense of no comparable roots commute. All 150 with comparable paths were impossible in reverse order. No additional coordination eliminated by pairwise algebra on this history. Independence here means no comparable roots, since two incomparable paths can still share a forbidden ancestor. No general claim about independent coding or safe skipping of Vepo history checks follows.

The new claim is a domain-exact normal form and constructive separator for this specific edit language, including hidden path-shape guards and value-preserving moves. Scope excludes relational guards, arbitrary directory moves and visible intermediate effects. No historical priority claim. The next question is whether valid collective rescheduling can cross obstructions that no individual swap can cross. Test local exact-value transition trails against their global synchronization constraints.

Evidence manifest SHA-256 8d8021e238ceec436b63d09e0e7470915b2e9351d959da0591148cde23a646ea.
