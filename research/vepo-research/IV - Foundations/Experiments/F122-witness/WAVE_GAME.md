# A checkable feedback policy for saved revisions

A wave starts from a saved revision, generates a forest of extensions and checks every leaf. A clean leaf gives progress equal to its path length. A wave with no clean leaf gives zero progress and keeps the old base. The next wave uses the deepest clean leaf, breaking ties by vertex number.

This research controller chooses an action for a block of waves. It can change actions between blocks using progress so far. It also calculates a rational upper bound on the probability of **missing** the target under the model below.

```python
from fractions import Fraction
from wave_game import Game, bound, certify

game = Game(
    actions=((), (0, 0), (0,), (0, 1)),
    survival=Fraction(2, 3),
    blocks=4,
    budget=14,
)
table = certify(game)
risk = bound(game, table, target=31, repeat=10)
assert risk < Fraction(608, 1000)
assert bound(game, table, target=310, repeat=100) == risk**10
```

The first example allows 40 waves and 140 work ticks. The second allows 400 waves and 1400 ticks, with a failure bound below 0.007. Both use the same four-block table. The table supplies a sufficient bound. Actual failure can be lower.

## Defining the model

Each tuple is a parent vector. The entry at position i−1 is the parent of vertex i, with zero the current base. The four example actions are idle, two independent one-step attempts, one step, and a two-step chain. More generally, paths may share vertices or end at different depths. Every new vertex costs one tick and every leaf check costs one more.

A new vertex independently survives with the given probability. A leaf is clean exactly when every vertex on its path survives. The law must hold conditional on the whole past. Within a block, repeat the chosen action the stated number of times, updating the base after each wave. Stop at the target or after all blocks. The maximum work is budget times repeat. An idle wave has no checks. If all certificate bounds at a decision are at least one, the fallback chooses the largest expected advance among affordable actions, favoring lower cost on ties.

Use a tuple of up to 12 actions including idle, at most 24 vertices per action, 1 through 12 blocks and 0 through 64 budget units. Stage survival must be a Fraction strictly between zero and one with denominator below 2^32. The target is a positive integer up to 4096 and repeat ranges from 1 through 256. These limits apply to the research implementation.

## Replaying saved work

Call `run(game, table, target, root, paths, extend, repeat=10)` from the module. The table is checked and copied before extension callbacks. Supply a full immutable root ID, unique relative paths to ordinary nonexecutable Python files and a trusted callback `extend(parent, serial)` returning an `ancestry.Extension(serial, parent, saved)`. The serial counts generated vertices across the whole trial starting at one. Each child must have a distinct full ID. The callback is responsible for the stated parent relationship, any expected-ID guards and isolated workspaces. The controller makes no edits itself.

All vertices in each wave are bound before inspection. The standard Vepo syntax adapter inspects each leaf's full panel. A custom trusted `inspect(saved, panel)` must return one Boolean per path, true on fault. Missing or malformed receipts abort. The run records work, progress, final base and wave receipts with action indices, generated IDs, fault lists and chosen revisions. A result can overshoot the target. No branch is published or merged.

The identities and observations do not validate the probability model. In particular, syntax faults can be repaired by descendants. A clean panel establishes only the outcome of those checks. Use independent evidence for a real reliability claim.

## Checking the bound

Let D be the deepest successful depth, x_j=(19/20)^j for j from 0 to 8, and N=10^12. The model moment M_j=E[x_j^D] is computed from exact threshold hit probabilities by multiplying sibling miss probabilities conditional on their parent. Each table row is indexed by remaining blocks and budget. For each j the witness names an affordable action, a symmetric spread r, and a positive integer U≤N. Let U₋ and U₊ be entries j−r and j+r one block later after paying for that action, or N at the terminal stage. The verifier checks

    U² ≥ M_j² U₋ U₊.

For L repeats and remaining target t, the bound from this entry is (U/N)^L x_j^(−t). The next decision can take the smaller of the two continuation bounds, hence at most their geometric mean. Their tilt factors combine to x_j because the indices are symmetric. Averaging across L fresh advances multiplies that mean by M_j^L. This proves the bound by induction. A zero or negative residual target has failure probability zero. A bound of one needs no further restriction on the affordable continuation.

The optimizer rounds upward with integer square roots. The verifier checks integer inequalities and recomputes the model moments independently of the optimizer's choice of actions. Restricting interpolation to symmetric pairs keeps the certificate small. This is a finite approximation to the concave majorant calculation in Foundations F121.
