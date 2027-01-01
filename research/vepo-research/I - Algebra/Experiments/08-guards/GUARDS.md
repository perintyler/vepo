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
