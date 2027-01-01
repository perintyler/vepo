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
