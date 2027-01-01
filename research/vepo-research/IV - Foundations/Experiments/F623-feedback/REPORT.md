# A sharp value for one round of feedback

Saved 8bbc93fab7eaa02cf0d179f8fcd7d0aca000b783acadca18c5f327320358ae69, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence a0669a6bd13eafe245dc92684d4c2f052ac3f9436885af0a600e4a2b022a9b1d.

Take n≥3 positions with one internal transition per binary label and arbitrary responses on pairs touching a faulty position. The distribution for planning is over feasible coherent inputs. Success requires the entire joint family of transitions and supports to be fixed over all promised completions, including incoherent ones. A policy adaptively buys up to k distinct whole stars of pair observations, where n−k≥f+2. F619 directly handles the case k≥2f+1. Here coherence permits a sharper analysis. This addresses the [adaptive stochastic optimization](https://arxiv.org/abs/1003.3967) question by an exact sufficient observation. A threshold of jointly required anchors can violate diminishing returns.

## Exact criterion

Any panel of size at most f fails. Mark every anchor faulty. Every transition tuple fits the observations. On a pair of nonanchors other than the two extremes we can choose a gap separating the pair or one leaving it together. Pick a bit disagreeing with the input, and complete all pairs of nonanchors as predicted by this tuple. This adds a hypothesis. Such a pair exists under the given bounds, with n≥3 important as Sol noted.

Once at least f+1 stars are bought, every partial hypothesis has an honest anchor. Thus each predicts the true coherent XOR on every missing pair it constrains and is a full hypothesis on this input. By F618 all products of allowed missing values must be identical. This holds exactly when the set J of variable support positions lies inside the chosen anchors. For necessity, take an unanchored variable vertex. In a hypothesis retaining it choose another retained nonanchor. A single flipped bit on this pair keeps a hypothesis deleting the first position and excludes the retaining one.

## Value

For k>f the optimal mass under weights W equals

    W(|J|<k) + max_i W(|J|=k and i in J).

The first purchased star i must be chosen before any evidence, so no policy can exceed the formula even with unlimited feedback. Reading this star supplies every XOR through i by cancellation, regardless of whether the hypothetical support includes i. Compute J on the reconstructed table. Buying J union {i}, padded to k, whenever it fits attains the bound in two parallel batches. Recheck the actual observations without assuming coherence. Reconstruction alone is unsafe.

For n≥3f+3 and k=2f+1 this policy works on every coherent case with minimum fault count f. By F617 at most 2f positions vary. If fewer faults suffice, every vertex outside some smaller support can be added to it. This makes J too large for any such k with n−k≥f+2. Thus every first star is optimal here. For a uniform size-f matching of eligible local copies from F622, feedback certifies every case, whereas any fixed panel of 2f+1 achieves at most (f+1)/binom(m+1−f,f) when m≥2f. This gives a growing gain even for fixed f. F621's graph encoding likewise becomes trivial at budget 2b≥6.

## Finite check

Python3.13.12 -B -P offline.py. 1012940 inclusive units. Enumerate single-bit coherent inputs modulo complementation, compare products of allowed answers for every k=f+1 panel, and group histories by each observed first star to optimize continuations independently. Smaller panels also checked, using initial segments only at n=7. At (n,f)=(5,1) fixed and adaptive tie at 8 of 14. At (7,2) fixed gives 14 of 62, every pilot gives 18. Inference unknown. Next design a practical exact pilot algorithm and validator.
