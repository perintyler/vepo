# Checking a proposed plan with equality bits

`audit_once(k, budget, equal, randbelow, known=..., odds=..., limit=...)`
checks an already fixed proposal using comparisons at assignment masks.
The target and candidate each admit a read-once realization on the same
k independent Boolean inputs. The fixed provider may differ from the
target on at most b=budget settings, with 8b less than N=2^k. The
comparison bit must be accurate for the proposed output and the actual
provider reply. This is a statistical test under promises. It does not
establish them or check the honesty of a remote evaluator.

The input mapping known may contain comparisons on any previously
observed settings, even those used in selecting the candidate. Count
each once against the final proposal. Pass independent uniform random
indices after freezing the candidate and known observations. A call
has probability at most 1/odds of a wrong verdict under these conditions.
This is an unconditional bound on issuing a wrong verdict, including
when a probe cap permits an inconclusive result. It is not a bound
conditional on reaching a decision. Repeated attempts require a joint
error budget. An exact verdict uses only counts under the same promises.

## Likelihood argument

By the quarter-distance theorem distinct functions differ in at least
D=ceil(N/4) settings. Thus total disagreements are ≤b for the right
proposal or ≥D−b for any other. Given s disagreements among h previous
comparisons, the residual population n=N−h has ≤a=b−s or ≥c=D−b−s
disagreements. Eliminate impossible hypotheses by counting. Draw
unseen masks uniformly without replacement using a sparse shuffle.

For x new mismatches and y matches, likelihood at endpoint j is
(j)_x (n−j)_y / (n)_(x+y), using falling factorials. Stop if one
endpoint likelihood reaches odds times the other. Use exact integers.
If an endpoint becomes impossible, count alone decides. While both
are possible, the next mismatch probability at j is p_j=(j−x)/(n−x−y).
The multiplier of the c-to-a ratio is p_c/p_a for mismatch and
(1−p_c)/(1−p_a) for match. Under any true count ≤a the first outcome
is at most as likely as at a, so expected multiplier is at most one.
If p_a=0 only the match is possible under this null. Reverse for a
true count ≥c. Each error-direction ratio is therefore a nonnegative
supermartingale under its null, initially one. The maximal inequality
gives the bound even with early stopping. At most n−c+a+1 new draws
suffice for a counting decision when both hypotheses initially survive.

Storage for the sparse shuffle depends on the number of known and
sampled masks. Each mask takes k bits. The likelihood products can
grow to O(k times probes) bits. A smaller limit may abstain. No
distance guarantee holds for general programs with unrestricted
repetitions of linked decisions.

## Scope of the statistics

This combines 82's distance with sequential likelihood ratios for sampling without replacement. See [Waudby-Smith and Ramdas](https://arxiv.org/abs/2006.04347) for broader sequential confidence methods. We condition on the full proposal history. Duplicate training calls count once. A counting proof applies under the promises. Sparse observations do not establish the read-once assumption.

Independent Sol hypergeom checked the composite supermartingale, stopping bound and the following distinction. In the relaxed model with arbitrary mismatch sets at a,c, the exact deterministic zero-error worst-case sample size is n−c+a+1. An adversary can give a mismatches and n−c matches leaving both possible. For actual read-once functions, take a closest pair distance D. Construct a noisy oracle around each, changing b assignments from each side toward the other on disjoint subsets of those D points. Their transcripts agree on a uniform sample of t distinct masks missing the remaining D−2b points. The sum of errors is at least binom(N−D+2b,t)/binom(N,t) for a verifier confined to that sample. This assumes no revealing training and does not cover queries exploiting extra structure.

## Replay and limitations

Guarded op 3232 from c52637bfaea15cd479809dbada6dba222fe6846e7243dc508b1a50672d6f1861 to 92a02b834ac40d36d86e05b6ff84f45006e7715cbeba3485f69baa9ab838379b. Clean CLI MCP 2bb27f6. Explicit sync. Audited bytes and modes for 173 retained and three new files, checked MCP digests for additions. Scoped vepo check passed formatting only with lockfile advisory. Direct Python suite passed 115. Same PYTHONPATH as 83, python3.13 -B -P on oracle.py, panel.py and retry.py matched saved outputs byte for byte.

* Exact finite oracle covered all shuffles through six elements and all known-set choices (2,372 orders). For every k through five, budgets, surviving prior counts and residual populations consistent with either side, recursively computed exact error at odds 10 using fractions over 111,990 states. 4,742 cases. Maximum 1/10. At k=12, seed 840, odds 100 and 500-draw cap, 1,000 sampled boundary trials in ten groups of 100. Three wrong decisions, all at b=256. At b=511 all abstained.
* Same independent Git-derived providers as 83 on d6036f206787580a4b0f6d8548b43e1579589ecf. Same initial 1,591 blob reads and 48,886,358 source bytes, 1,999,775 candidate bytes and 399,992 alignment cells. Fixed alien response on one sixteenth for eligible files. First run panel.py with 16 training centers or whole cube if smaller produced 68 correct plans, three training failures and no wrong decisions. As recorded in PLAN, first negative control used alien prefix instead of low-bit flips and encoding omitted token boundaries. Preserved separately.
* retry.py doubles training on rejected construction, caching observations. Starts with same centers and seeds, uses one final proposal per case, frames tokens with four-byte lengths. Separate audit seeds 842000 plus twice one-based case index plus control bit. Four retries, all 71 independently verified by 71's exact solver. At odds 100 per candidate all accepted, 66 by counts. Controls flipping every byte's low bit rejected in all 71 cases, 68 by counts. Per-candidate guarantee only. Negative controls change many outputs.
* Versus 83, training calls fell from 20,782 to 2,722 and raw returned content from 117,128,830 to 15,852,355 bytes. Framed tokens used 17,123,979. Add 416,112 bytes to send RBN1 proposals, 46,848 training mask bits, 4,296 audit mask bits and 275 audit equality bits. Logical payload excludes transport, request lengths, seeds, role identities and endpoints. Requires a provider able to compare locally. Counts simulated, no deployment timing. The clean learner uses fewer calls.
* Next determine if 82's distance guarantee extends to bounded but repeated reads.

Evidence manifest SHA-256 93201610cf91adde64c673867177c5071fa1d90dd306a1b1a1c00481f46ba8c8.
