# The number of waves needed to acquire parallelism

Use the F154–157 model with n unit jobs, independent fair bits, t=ceil(log₂ n+log₂ log₂ n), k=n/t. A probe reads one bit before the jobs run, without executing the job itself. Count synchronous probe waves with unlimited workers, then t job waves. Require a sound execution and timely completion with probability tending to one. A fast dispatch can always be certified by the encoder in the upper bounds below.

**Theorem.** With at most (2+ε)k probes for t^(−1/4)≤ε≤1/2, the minimum number of probe waves is

    log₂(1/ε) + log₂* n + O(1).

The additive constant is uniform. The upper bound uses at most (2+o(1))k bits of advice. The converse even permits unlimited communication and safe late fallback. A single scalar recursion also predicts the cost far from this limit.

## Pricing a missing answer

Let g₀(x)=x and g_{r+1}(x)=F(g_r(x)), where

    F(y)=min_{integer a≥0} { a + 2^(−a)y }.

This is the minimum expected cost on an unlimited supply of fresh fair bits, with unit probe cost, r+1 waves and terminal penalty x if no zero has been found. At y≥2 choose a=floor(log₂ y), breaking ties toward more probes. For 2≤y≤4 the excess over two halves. For y≥4, log₂ y ≤ F(y) ≤ log₂ y+2. Thus the first entry into [2,4] takes log₂* x+O(1) waves, with excess between one and two for large x. To see the upper comparison, while ordinary iterated logarithms stay above three the price iterate is at most the ordinary one plus three by induction. The remaining descent from a bounded number costs a bounded number of waves.

## Finite-wave lower bound

Partition the edge positions into N=floor((n−1)/t) full t-cells, ignoring a remainder. A timely sound run must have probed at least one zero in each full cell. Fit a strategy with R≥2 probe waves, padding unused waves with empty ones. Charge λ=k/t² per missing zero in the last wave. Until the final wave, work spent plus unresolved cells times g_remaining(λ) has nonnegative conditional drift. Each batch in an unresolved cell leaves it unresolved with probability 2^(−a), and probing a resolved cell only adds cost.

Conditional on each history the number of survivors is a sum of independent indicators. Before the last wave its price per survivor is O(t) as g₁(λ)=O(t). With probability 1−o(1) each transition loses at most O(t√k log k) relative to its conditional expectation by Hoeffding, uniformly over R=O(log t) steps. Immediately before the last answers, if expected survivors exceed one the conditional success probability is at most exp(−1) by independence. Thus this situation occurs with probability o(1). On the remaining histories the final-wave work plus λ is at least the prior potential (including prior work), by definition of F. A hard cap q for a successful scheme therefore satisfies

    q ≥ N g_R(k/t²) − O(Rt√k log k) − k/t².

This argument needs no independence of the batch sizes selected for different cells.

## Repairing the line

Use m=(1+O(1/√t))k windows as in F154 of width floor√t spaced t−floor√t apart. Give each unresolved window the single-cell optimum with R−1 waves and penalty 4t. The batches taken in reverse price order use O(log t+R) positions even if all answers are ones, within the window for large parameters. In the last wave inspect the full interval from the start of the preceding window to the end of the next around each unresolved window, extending to the line boundary at either end as necessary. This costs at most 4t positions per such window. Retain ordinary zero cuts and every repaired zero. Whenever the whole word permits the deadline this suffices. The union bound gives infeasibility probability o(1).

The regular costs including the charged penalties are independent and bounded by O(t), with mean g_{R−1}(4t) per window. Truncate to a cap

    q ≤ m g_{R−1}(4t) + O(t√k log k)

using a pre-dispatch fallback on overspend. It suffices to transmit each first-zero prefix through its first zero or through exhaustion of the full window, even for batched probes (repair supplied any unprobed suffix on regular failure). Only windows entirely without zeros need additional full repair records. Their expected total additional length is O(mt2^(−floor√t))=o(k). The geometric prefix lengths concentrate, yielding fixed (2+o(1))k-bit advice with fallback.

## Comparison

For R=O(log t), R≥2, the bounds compare iterations of F from g₁(k/t²), g₁(k) and 4t, all Θ(t). One additional step reduces the difference to O(1); two reduce it to O(1/log t) because each active affine slope at y is at most 2/y. Subsequent steps cannot increase relative differences of the excess over two by concavity and F(2)=2. Thus at R=2 the cost per k is g₂(k)+O(1); for R≥3 the discrepancy is o(1), and even o(g_R(k)−2) whenever that excess is at least t^(−1/4). Window overhead O(log t/√t) is negligible here. Equivalently applying the entrance-time calculation directly to both bounds yields the stated additive wave law. One wave alone fails by F157's fixed-pool obstruction.

## Relation, controls and scope

[Lenzen and Wattenhofer](https://arxiv.org/abs/1102.5425) obtain iterated-log rounds in distributed balls into bins with linear communication. Here requests have independent geometric success, allocation may be centrally adaptive and the budget approaches its minimum. Sol probe_wave separately derived the additive law for independent boxes by charging excess simultaneous probes to waste and bounding the growth of inverse survivor counts. The price argument also handles the overlapping deadline windows.

Run python3.13 -B check.py and line.py. The first checks prices against joint three-box optimization with batches through five and seed penalties through 32. The second checks seeded line repairs including genuine finite-width truncation when theoretical batch sizes exceed window width. All six finite schedules fit, with no claim about failure probabilities from those few instances. Charge 396748 structural units. Model costs unknown. Saved f5923902bc16cb51ab46e6a71b7ca5cd17bac52e9c3ed06061c714289bd303fb, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. No Slot edits. EVIDENCE.sha256 digest 49b6c28b2ae12e17b4004ef8e01550c377d1da8e0cbe6e39670eafa0bac76ff7.

Next implement a bounded Vepo index planner and independently checked schedule certificate. Distinguish a trusted absence of a dependency from mere availability of a parsed file.
