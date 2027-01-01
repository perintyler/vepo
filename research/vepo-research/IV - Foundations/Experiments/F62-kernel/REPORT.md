# Share the proof of a correction with the sampler

F61 shows how to learn the reciprocal of path multiplicity f wherever f is positive by a weakened equivalence test. F62 implements the certificate and the distinct-text index on fixed-length byte graphs. The verification and the index share a single basis. No enumeration of all possible prefixes, explicit squared graph or assumption on unseen rejections is needed for correctness. Worst-case rank may still be exponential.

## Construction

At each cut store square nonsingular tables of the canonical reciprocal u(p y), zero where no path accepts. Begin with prefixes and suffixes of the first feasible text. Interpolate transitions by multiplying the table for extensions by a given byte by the inverse of the next table. Take the initial weight one and final weight u(first). This is the F61 adaptation of [exact learning of multiplicity automata](https://languagelog.ldc.upenn.edu/myl/ldc/morph/beimel.pdf).

For a prefix retain its epsilon-closed count row x and candidate row y for h. Two such pairs with respective inner products a and b have joint kernel

    K = a+(a+a²)b.

Indeed use features x, x⊗y, x⊗x⊗y in direct sum. Each byte acts linearly on this lift, so extending basis prefixes and recording dependent coordinates suffices as in F60. An absent transition in the path graph annihilates every part of the feature, even if h could continue. A present path that has yet to accept cannot be omitted on that ground. The compiler constructs hypothesis transitions only for bytes needed during this pass or refinement.

At the end the first and last blocks give a linear test of f²h−f. A nonzero result on any final basis member gives an actual accepted word. At some step with byte b and remaining suffix y, the vector of u(p b y) on current basis prefixes p disagrees with the interpolated transition times the vector on next basis prefixes and suffix y. Otherwise the interpolation would yield the right value by backward substitution. Append the offending extended prefix and y at that cut. The nonzero difference is a Schur complement so this enlarges a nonsingular table. F61 bounds the number of rounds by one plus the sum of the canonical reciprocal cut ranks minus one per cut for nonempty languages.

If the test vanishes on the final basis it vanishes identically. The middle block then gives f h equal to one on accepted words and zero elsewhere. These are the retained outputs on the final basis. The saved signed transitions and outputs now count accepted texts by contracting against a sequence of byte masks, and support exact lexical rank selection. The inherited F54/F59/F60 scheduler uses these ranks for one uniform distinct text per prefix and recovers original occurrence witnesses.

At path width w and current candidate width H the joint rank is at most w+wH+binom(w+1,2)H by symmetry. Sol joint_kernel confirmed the reasoning and the limit. A matrix of this rank still costs quadratically many rational entries to invert and store. Candidate insertion uses a Schur update, O(rank²) rational operations beyond dot products. There is no memory or speed claim for typical projects. The implementation caps local deterministic states, reciprocal table size and verification basis size separately. A cap overflow before deployment gives no negative result on the existence of a small index.

## Many different multiplicities

The raw history test has 12 binary sites with one occurrence for 0 and p_i for 1, using distinct primes p_i. There are 4096 texts with different counts, but one reciprocal state per cut suffices. The verifier used 13 distinct membership evaluations and one round with maximum joint width two. Sol independently suggested a weighted version.

To keep this effect after local duplicate removal, for each prime p_i take two adjacent menus of runs of a of lengths 0…p_i−1 followed by a fixed b. End with a menu of runs of c of lengths 0…Σ(p_i−1). Set L=Σ p_i, with cuts between every menu. For each field, length 0 or p_i−1 before b contributes multiplicity 1 or p_i. A unique compensating tail always fits. Thus there are at least 2^d different multiplicities for d fields. A deterministic reciprocal representation of polynomial width tracks field number and current run length. At each b multiply by the inverse of the triangular count of ways to split that run. The compensation is unique. This family also admits a direct deterministic support representation. It separates level count from inverse width, without asserting the inverse approach wins on every instance. With primes 2 and 3 there were 23 tuples, 9 texts, 8 rounds and 45 membership evaluations.

## Checks

Seed 62, Python 3.13.12. From the saved Slot use PYTHONPATH=research/foundations python3.13 -B "/Users/tyler/repos/vepo-research/IV - Foundations/Experiments/F62-kernel/verify.py". In 60 generated cases, 26 empty, 145 tuple paths gave 101 distinct texts. Masked ranks and ordered probes matched enumeration. Six nonempty cases needed multiple rounds. Empty and epsilon boundary checks passed.

First prototype returned both halves of a row-reduced augmented matrix instead of the inverse. Preserved initial.py and first.txt. Corrected script passed. First saved revision c7e4239225beeab1f0e2978c2bc45f991e0d0224114fa08961be6a14444f53b6 had one unit error. An intermediate basis exceeded the trial cap eight even though the final maximum was seven. The new regression checks rejection at eight and success at the original fixture cap of 128. The source code did not change between these two saved revisions. Initial parent 8e803cecd7ea9e0d259cc4434c230cb8a58860c8e0bc1f773266c8b4942b4d7b. Thread 01a28d3f-a562-7c10-a64b-fa6c984a0347. Owner /Users/tyler/repos/vepo, Slot /Users/tyler/.vepo/slots.noindex/vepo/slot-27, ref vfr-1219-foundations, saved 0237b6694d21a32b1fd5195252ce8ed37a042e402c3f1ef24d8966f6ec0bc3ff, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP clean 2bb27f6 at launch, observed upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c, PR 73 head 525bb7d41dd6ce97710304d7ec1aea943620d320. Historical controls unchanged. Experiments are in this private program directory.

Manifest 7b23b994725014668be13356bc17249f9c6b225f1fdc7b372f8bcda43fa2fc23. Saved paths, bytes, modes and explicit sync verified. Scoped checks formatting only. Saved syntax and example passed. Final direct suite 81 passed. Reserved 170000 structural units including retries under 185000. No timings or model cost estimate.

Next investigate how many independent evaluations a counterexample makes productive, and whether the apparent serial dependence on rank is inevitable.
