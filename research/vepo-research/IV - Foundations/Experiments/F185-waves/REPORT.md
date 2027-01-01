# The exact price of feedback for two paths

Use F184's four-bit task, with one Boolean result per copy, arbitrary joint adaptive queries and a deadline of R simultaneous batches. A worker may send a single message after seeing the whole input. Soundness applies even on wrong guidance. Count every requested position. The smallest price b at which floor(bt) reads and o(t) advice bits suffice for all t copies is

| R | b | sufficient bits total |
|---|---|---|
| 1 | 4 | 0 |
| 2 | 10/3 | 2 |
| 3 | 37/12 | 3 |
| ≥4 | 3 | 1 |

The bits column gives constructions. Only rows one and four are asserted minimal. This instantiates the F184 threshold with a fixed deadline. For background see [read-once evaluation](https://www.math.ias.edu/~avi/PUBLICATIONS/ABSTRACT/sw86.pdf) and the distinct [noisy parallel decision-tree model](https://theoryofcomputing.org/articles/v006a006/). Here feedback is exact, and the associated cap is on total work across many tasks.

## Certificates for the upper bounds

In oriented order denote the report by ab OR cd. Let p∈{0,1} identify the first pair and i,j the first bit within that pair and within the other, respectively. The worker chooses ONE schedule minimizing total requests on actual inputs and the verifier rejects before a batch exceeding the cap. Existence follows by averaging the following weighted menus. All schedules stop when conclusive.

* One batch reads everything.
* In two batches P reads both a,b and then c,d if needed. S reads a,c and then the companion of each one. Use P with either p and weight one each, and S with p=0 and i=j either 0 or 1 with weight two each.
* In three batches start with a. On zero read c then d if needed. On one use either L (read b and then c,d if needed) or B (read b,c together then d if needed). Use L at each p,i with j=i XOR p and weight one, B at each p,i with j=i and weight two.
* Four batches read in short-circuit order. Use p=i=j=0 or p=i=j=1 with equal weight.

The weighted maxima over all 16 inputs in menu.py are 10/3, 37/12 and 3 for the last three rows. The number of tight inputs is 9,8,6 respectively. No independence of actual changes is required to obtain the upper bound.

## Lower certificates

Let F denote independent randomly oriented single zeros in each pair, T the all-ones input, and H one uniformly chosen passing pair and one uniformly oriented single zero. For R=1,2,3,4 use respectively F, (2F+T)/3, (2F+H)/3 and F. For every strategy require correctness on all inputs even those outside the prior. Each prior gives expected cost at least the corresponding displayed b.

To verify, take unnormalized masses and a residual complete set U of consistent words, free coordinates V and r remaining waves. Assign value zero if the output is forced, a prohibitive 10000 when unresolved at r=0, otherwise minimize over nonempty subsets S of V

    |S| mass(U) + Σ_y value(U restricted to S=y, V minus S, r−1).

This covers every deterministic policy by deletion of repeats and empty batches. Reading V costs ≤12 in these units so the finite penalty enforces total correctness even on zero-mass branches. Backward induction and exact fractions in hard.py establish the four bounds after normalization. Mixtures inherit them. Sol wave_price also derived the three-wave obstruction without enumeration. Equality at three on F prohibits ever reading both fresh members of a pair together. On H, opening both pairs can then cost at least 13/4 in expectation because two initial ones leave the identity of the true pair unresolved. Opening only one and obtaining a one requires opening the other pair in batch two to meet the deadline on F. This also forces expectation at least 13/4 on H if tight on F.

## Replay and failure

Run python3.13 -B check.py, hard.py then menu.py separately. First tried the three-wave prior at two waves, which gave only 19/6. Replacing H by T closes that gap. Retain first.txt, second.txt, menu.txt. Count 570+570+794 branch and menu units with the independent orbit diagnostics additional (under 5000 total including these). No timing or inference estimate. Saved 0e32fb7627a509676a8ce8e10098e1386f7f6e6e7bf3a248d7229ccb4a145d4a, base d6036f206787580a4b0f6d8548b43e1579589ecf unchanged. EVIDENCE.sha256 digest a89f53054e40318cff5fb646cc829e0e1fe6f3632408f67f09bf483fe9ef5a0b.

Next test the actual menus under saved syntax labels. Charge worker discovery separately.
