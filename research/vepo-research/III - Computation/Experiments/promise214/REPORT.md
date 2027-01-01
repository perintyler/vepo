# Robust search without a template-count promise

Vepo reference be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. Same hidden deterministic scanner and paid proof requirements as pair213. Allow any number of normalized templates. Write m for the minimum number of pivots. Under unrestricted local computation the optimal expected ratio lies between N/4+O(1) from the closure212 example and

    0.287524961 N + O(√N).

This narrows the former N/3 upper bound. The algorithm treats at most two templates as a hypothesis. [Purohit, Svitkina and Kumar](https://arxiv.org/pdf/2407.17712) study robustness to bad predictions. Here the hypothesis is generated internally and its cost is controlled by coupling to one common permutation. Every result still requires authenticated leaf and class evidence.

## Truncate and recover

Choose a uniform permutation. Make pair213's fixed initial pilot and hypothetical all-one-template cover attempt of at most three additional probes. Probe up to rank k=floor(tN), skipping probed labels and applying pair213's two-template inference and bounded sweep after two templates appear. If a third appears, or deductions conflict, go to recovery. Stop the tentative search early when all labels are predicted. In that case try a predicted cover of size ≤2 if possible. This last trial uses only a constant number of actual probes, and in all cases accept service only after a complete check using probed representatives and raw returns. If unsuccessful, recover by scanning the original permutation from the beginning without hypothetical skips until authenticated closure serves all rows. Never probe the same row twice. Infeasibility pruning is optional.

For m=1 or one template with m≤3 the initial cover suffices. For m≥4 the trivial bound N/m suffices. Fix an optimum set of size m=2 or 3. Write M_m for its largest rank. Without any hypothesis on template count the cost is bounded by max(k,M_m)+O(√N), since paid tentative permutation probes belong to the first k and recovery finishes by M_m. This maximum accounts for the wasted tail identified by Sol when an inferred label was really a third template. Thus for m=3 expected cost divided by 3N is at most

    1/4 + t⁴/12 + O(1/√N).

Indeed E M_3=3(N+1)/4 and conditional on M_3≤k it is 3(k+1)/4. The event has probability choose(k,3)/choose(N,3).

For m=2 with two templates, M_2≤k ensures that both optimal labels are either paid or inferred by the cutoff. At least one label of each class has been probed by then because no unknown class is skipped before both templates appear. The predictions are now sound. All assignments close by pair213 and final cover acquisition succeeds. If M_2>k simply charge M_2 plus overhead.

On M_2≤k, expected cost is at most (k+1)/2 plus O(√N) at fixed positive t. To see this, use the same fixed ownership by optimal pivots as pair213. Conditional on both owners being in the first k, either has expected rank (k+1)/2. For each nonowner the probability of preceding its owner is (k−2)/(2(N−2)) since the nonowner must be in the first k and precede that owner. If the second class has more than √N members, the extra cost until seeing both is O(√N) unconditionally, hence also conditionally on this constant-probability event. Otherwise charge every ordinary owner’s targets probed before the second class appears to positions no later than the optimum second-class owner's rank. More precisely, partition the nonowner labels into those assigned to each owner. A target of the first owner probed in the initial search precedes the second owner. After the capped sweep only O(√N) first-owner targets remain unlabelled. A target of the second owner paid from the permutation must precede that owner throughout. Thus all nonowners are charged at most once by an appropriate fixed-owner comparison apart from O(√N) exceptions.

Using E M_2=2(N+1)/3 and its conditional mean 2(k+1)/3, expected cost divided by 2N is at most

    1/3 − t³/12 + O(1/√N).

Balance the two displays by t³(1+t)=1, giving t≈.8191725134. The lower and upper constants remain distinct.

## A barrier for this accounting

Consider an abstract continuous rank ledger, with x the tentative fraction and s(x)≤x the nondecreasing fraction forced through actual recovery so far. For two distinct uniform owners charge each infinitesimal row through its assigned owner's rank or through the forced fraction at the later owner, whichever is larger. For three owners charge the tentative fraction at which the last enters forced recovery, capped at one. These are pessimistic charges, without asserting the existence of any matching scanner input. Their normalized expectations are

    U₂ = 1/4 + ∫₀¹ s(x)²/4 dx
    U₃ = ∫₀¹ (1−s(x)³)/3 dx.

The first follows by integrating (s(x)−u)₊ over earlier owner u≤x. The second is a tail integral. The cutoff above minimizes the maximum of these two charges even allowing random curves independent of ranks. Put λ=4t/(3+4t). The integrand for λU₂+(1−λ)U₃ has only an interior maximum as a function of s≥0, so minimize at zero or x. Choose zero up to t and x above, equalizing the charges. Sharper results need more information than these charges.

## Checks

Python 3.13.12. Replay test.py all. 288386 finite rank cases, 849658 total with discrete dual checks. Exact conditional means for every k and N=4..23, and dual endpoint comparisons through grid 1024. These test rank arithmetic, without measuring an actual scanner's competitive ratio. The finite moment identities are Lean candidates. Next use the information from a paid pivot that was already tentatively classified to constrain the hidden-third penalty.
Evidence manifest SHA-256 f5276a77130cc56a2b9e826d3923a84491173e96975b800e33cba600ea1fb1f6.
