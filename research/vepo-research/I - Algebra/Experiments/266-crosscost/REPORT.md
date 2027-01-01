# Independent optimization of a coupled history cost

Fix a certified PORTFOLIO mode and the independent windows from LOCALCHOICE. Let n_f count the jobs touching file f on a complete route. Price repeated checks by C = sum over files of n_f(n_f−1)/2. This counts one unit per pair of jobs per common file. It is a secondary objective, with no claim that software needs to perform all such checks. It couples distant jobs without changing the verified work-span constraint.

## The finest additive partition

Each window i supplies a vector x_i of touches. Let V_i be the linear span of all differences of its attainable vectors. Link two windows iff their spaces are nonorthogonal in the ordinary dot product. Then the connected components give the unique finest partition over which C is a sum of independent functions. Singleton fixed windows contribute constants and may be omitted.

Indeed, varying just i and j in the four possible combinations of two alternatives each gives a mixed difference equal to the dot product of their vector changes. Every additive split must put both endpoints of each nonzero interaction together. Conversely expand around one reference route. Every cross-component quadratic term in the changes vanishes. The remaining linear terms include interactions with the fixed reference and can be charged locally. The test is exact for additive representation. Even a coupled cost could happen to have a dominant local choice. Compare the variable-interaction principle of [Omidvar et al., DG2](https://titan.csit.rmit.edu.au/~e46507/publications/dg2-omidvar-tevc-17.pdf). Here integer structure yields a deterministic certificate without sampling full assignments.

## Test without listing routes

On a trimmed window choose a path vector p(v) from the entrance to every vertex v, starting at zero. For each edge u→v with touch vector m use the signed discrepancy p(u)+m−p(v). It is a difference of complete route vectors after appending any common suffix. Discrepancies telescope along any path to its vector minus the chosen terminal reference. Hence they span precisely V_i. Pairwise tests on these generators run in polynomial time even when path sets are exponential.

To optimize, vary one component at a time against the fixed reference. Add each component's best change to the reference score. Multiply multiplicities and concatenate local witnesses. This solver still enumerates alternatives inside components and caps their sum. The decomposition theorem has no such cap.

Sol interaction266_review checked the proof and gave a cancellation family. For n a power of two, use rows of a Hadamard matrix. Each binary window chooses either the positive support or the negative support of its row. Every file varies in every window but signed differences are pairwise orthogonal. At n=64 the solver evaluated 128 local alternatives instead of a product of 2^64 possibilities.

## Evidence

Run python3.13 -B -m unittest test_crosscost. For all 4,096 assignments of two-bit masks to three binary choices, explicit differences, minima, counts and witnesses agreed over 32,768 routes.

Using the 264 certificate for d6036f206787580a4b0f6d8548b43e1579589ecf, compare overlap of all files used by two windows with overlap of files whose counts can vary and the exact interaction criterion.

| Mode | Windows with choice | All overlaps | Varying overlaps | Interactions | Local combinations | Complete paths | First cost | Best cost | Ties |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 7 | 15 | 1 | 1 | 162 | 10800 | 17158 | 16310 | 144 |
| 1 | 5 | 5 | 0 | 0 | 12 | 72 | 16631 | 16631 | 72 |
| 2 | 7 | 14 | 0 | 0 | 39 | 3600 | 17095 | 16825 | 144 |
| 3 | 9 | 27 | 0 | 0 | 27 | 6912 | 17565 | 16973 | 3456 |

Independent full scoring by counting prior touches confirmed every minimum and multiplicity. The decomposition required 240 local candidate evaluations versus 21,384 complete candidates, excluding graph analysis, local vector construction and verification. This is not a runtime ratio. On this graph varying-support overlap was already tight. Only the two intervals of the live author exercise, 158 to 173 and 239 to 281 in mode zero, remained coupled. The earlier local criteria were separable.

Next determine what information those authors must exchange if a new objective prices interactions across their boundary.

Sun Dec 20 03:17:13 UTC 2026 parent 40ae9a40f080c408690c94984576a5c44360c672f030b93bf6516f7f83812922 new ec4f1e80e7d29ca1ababdf9ebdf77c99cd8acf7d630ed9b6b813bcd0025c9195 op 3555. Clean CLI MCP 2bb27f6. Verified 721 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 748 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol interaction266_review supplied Hadamard cancellation. panel.py uses frozen 264 workflow and program. Next exact one-way signals for best responses.

Evidence manifest SHA-256 5ee7f30fae058852aa4acfcc92e0587c7cf7d293509831ef7cb0b5b7d1d11b92.
