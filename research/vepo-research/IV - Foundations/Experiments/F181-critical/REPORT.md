# Verification at exactly three quarters of the file positions

On a cyclic or open ternary word of length n report every occurrence of A,B,C at offsets 0,1,3. Each read exposes one letter. A message chooses a deterministic verifier using at most R feedback batches. Every accepted trace must be correct and every input must have an accepting message. At budget floor(3n/4) the exact limiting advice rate exists for each fixed R and equals

    sup_{λ≥0} [ p(λ) − 3λ/4 ],

where p is the bulk discounted score exponent in F179. Even with two rounds this rate is positive. The common uniform prior requires at least 959n/1215−O(1) expected reads without advice, and any two-wave verifier with a fixed message succeeds on at most an exponentially small fraction of words at the stated budget.

## Resolving the boundary

The lower bound is the same one-message discount argument as in F179. For the upper bound fix a small δ>0 and let k be the deficit of an input's minimum certificate from 3n/4. Separate near-extremal inputs (k≤δn) from all others.

By the critical transition analysis in F180, except for O(k+1) positions the near-extremal word consists of O(k+1) runs of AB?C. Within each run remove incomplete four-letter blocks at its endpoints. All three prescribed positions in each whole block are mandatory reads. Thus a forcing mask can be specified by marking the boundaries and phase of each run and describing its remaining reads. More explicitly, the mandatory included positions form a union of O(k+1) periodic stretches, which can be encoded by selecting O(k+1) endpoints and giving a phase per stretch. They already occupy at least 3n/4−O(k+1) positions. Take a minimum certificate and specify any additional positions by a subset of size O(k+1). By F180 that certificate fits the exact cap. This gives a dictionary of one-wave masks with log size O(nδ log(1/δ))+o(n) as δ tends to zero. A mask is accepted only when its observations actually force every result. The unspecified letters need never be communicated as data.

For inputs with k>δn, split into length-L open blocks and a remainder. The sum of minimum certificates of complete blocks cannot exceed the minimum global certificate, by restricting it to each block. For fixed L and large n the empirical block type therefore has minimum mean certificate density at most 3/4−δ/2. Use the F176 type cover only on such types, at b'=3/4−8/L per letter. Choose L large enough that b'≥3/4−δ/4. The reserve pays for the remainder and at most six sites per seam, even periodically. Reuse observations and refuse a batch that would exceed the cap.

In the type dual the minimized negative log success term per letter at λ is at most log₂ 3 plus λ times the type's minimum certificate density. Indeed use a uniform mixture guessing the whole block and querying a minimum certificate for the guess. Thus λ>4 log₂ 3/δ cannot improve the dual value. On that bounded interval the same term is also at most p_L(λ)≤p(λ) by the block game's optimal mixture. Replacing b' by 3/4 therefore costs at most 32 log₂ 3/(Lδ) bits per site in the bound. Take n to infinity with δ,L fixed, then L to infinity, then δ to zero. Uniting the two families costs at most one additional bit beyond the larger log size. This avoids assuming the unused surface allowance of an interior budget.

## Exact expected work in two waves

For any fixed set of first reads, call a report live if all observed letters in it match. A successful final batch must cover every unread argument of each live report. Otherwise two completions with identical observations change that report. Conversely, probing exactly that union suffices.

Take the independent uniform prior. Let u_i=1 when a site is unread after the first batch. For a site i the other pairs of its three incident reports have offsets (1,3), (−1,2), (−3,−2). These pairs are disjoint. The probability that i can remain unread at the end equals

    u_i ∏_{(a,b)} [9−3^{u_{i+a}+u_{i+b}}] / 729.

Each cyclic binary mask is a walk on six-bit windows. Append a bit to score the central site by the integer numerator above, then remove the oldest bit. The maximum cycle mean of these weights is 768/5. cycle.py verifies an upper potential p(i)≥w(i,j)−768/5+p(j) on every edge and gives the tight period 00011. Consequently the most that can be skipped in expectation is 256n/1215 up to O(1) boundary effects. This proves the claimed worst-case lower bound and the optimal leading expected work for always-correct two-wave policies on the uniform distribution. Sol second_wave independently proved a 15n/19−O(1) worst-case bound using two different adversarial completions, as recorded in review.md. That slightly stronger worst-case constant does not on its own imply a message lower bound.

Changing one first answer can change the number of skippable sites by at most six. By [bounded differences](https://web.stanford.edu/class/stats300b/Slides/06-concentration.pdf) and a union bound over fixed messages, the advice rate with two waves and any budget density b<959/1215 is at least

    (959/1215−b)² / (18 ln 2).

Indeed success requires at least (1−b)n skippable sites. At b=3/4 the excess over the maximum mean is 191n/4860 up to O(1). A fixed strategy that can refuse still needs conclusive evidence whenever it accepts.

## Evidence

Run python3.13 -B check.py and cycle.py. The second repeats the first computation and derives the candidate rational by maximum mean cycle dynamic programming. The independent all-edge inequalities and tight cycle verify it directly. Conservative charge ≤130000 structural units. Inference costs unknown. Saved 0e32fb7627a509676a8ce8e10098e1386f7f6e6e7bf3a248d7229ccb4a145d4a, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. No Slot edit. EVIDENCE.sha256 digest 738abfde0d4c6f62a1334f080428a0018c55d739f9f40c653c487453b09098b9.

Next test whether unlimited sequential interaction erases the advice requirement at this same density, or whether causality leaves a positive gap.
