# Two adaptive worker reads can replace two fixed messages by one bit per two rows

Take two independent arbitrary four-bit rows ab OR cd and AB OR CD. The worker gets two private reads. An independent verifier with no access to the worker's trace must answer both with six reads, or reject. It must be correct for any hint and must succeed for the worker's actual message.

The minimum alphabet has size **two** with adaptive worker reads. For fixed worker positions it has size four by F187. Repeating this construction gives at most ceil(t/2) bits on t rows with the minimum possible worker budget t. The fixed-position optimum there is t bits. This is a stronger separation than the F191 protocol, which uses fewer verification waves. There is no claim about an arbitrary adaptive lower bound for larger t.

## Mechanism

Read b. If zero, read B and send it as m. If one, read C and send its complement. For m=0 denote the two pairs of row two by (x,w)=(B,A) and (y,v)=(C,D). For m=1 swap those ordered pairs. A correct message guarantees one of two branches. Either b=m and x=0, or b differs from m and y=1.

Read v. If v=1 read y. If y=1 the second row passes at cost two. Otherwise read x and require zero, which certifies failure and identifies the b=m branch on honest advice. If v=0 read x. If x=0 the second row fails at cost two. Otherwise read w to determine its outcome and use the opposite branch.

With a two-read certificate, spend four on the first row. After a three-read certificate, test the first row under its predicted b. If b is predicted zero, verify zero then evaluate c,d. Otherwise test a. A zero leaves only c,d to check. A one requires a one observed at b, or rejection. The verifier never needs to trust the branch. Every returned output is certified by actual reads. These actions can be serialized in six waves by reading any final pair together. Without any advice a deterministic verifier requires eight reads by answering one then zero in each pair. Each worker probe can reduce joint deterministic worst cost by at most one, so the worker cap is minimal too.

The worker's choice of what to observe is useful even though the index is never transmitted. When the verifier cannot infer it, the second row has already been cheaply certified. Compare [source coding with action-dependent side information](https://arxiv.org/abs/0904.2311). Here the information comes from reading the same immutable inputs at both ends, with a deterministic worst-case verification guarantee.

## Exhaustive challenge

Run python3.13 -B solve.py, policy.py and simple.py. The first considers all second addresses up to symmetries of the first reading and row pairs. A bounded feasibility recursion tests messages combining sets of worker leaves. For each transcript keep all consistent worker leaves and ask for correctness on their union while testing conclusiveness against every assignment. A single remaining leaf factors into independent per-row games, with cost additive by worst replies. A union cannot be easier than any such leaf. Otherwise test each possible unread position and both possible outcomes. The second script extracts representative strategies. The third checks the simpler construction on all 256 inputs and both messages. Counts 23314+23949 states and 512 input-message checks. Costs of inference unknown.

My initial hypothesis of combining two of four histories while keeping the others distinct gave a three-message placement. The solver found the two-message placement. Fresh Sol steer_price independently derived the clean construction above. Saved 360638ba90aab7c572d4044741de60c7a18cdbf092f04f69835c5a90d1ba8c81, base d6036f206787580a4b0f6d8548b43e1579589ecf unchanged. EVIDENCE.sha256 digest eda666909ee5fac8f072afb6b40838ad0a06692e7f8059331e924d1b95c435b9.

Next test whether one bit suffices for three or more rows and how a deadline changes this separation.
