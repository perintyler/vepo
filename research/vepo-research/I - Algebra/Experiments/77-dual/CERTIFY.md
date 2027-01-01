# Certify a linked optimizer without exploring assignments

Use `certify_once(stages, header=1, extra=0, token_cost=None)` with extra and token_cost by keyword. Each input name must occur at most once. Stages use linked.py's (word,) or (name, zero_word, one_word) format. Each stage costs header, each named stage costs an additional extra and every stored token costs one unless specified. Charges are integers with header and token costs positive, extra nonnegative.

The result gives a plan preserving the emitted word on every assignment. It removes unused names and minimizes cost among read-once plans. The lower field bounds every equivalent plan, including arbitrary repeated uses of every name. If optimal is true, the plan is globally optimal. Otherwise cost minus lower is an upper bound on possible savings.

After extracting shared prefixes and suffixes of each pair, compute the maximum weight of a common subsequence of its arms. Sum the positive parts of those weights minus the extra charge per test. This is the bound on improvement. In particular no repeated read can improve a framed plan if each normalized pair has disjoint token sets. A cap on total matching positions triggers a conservative multiset intersection estimate for oversized pairs. This can weaken the bound. Supply a fresh collections.Counter as work for counts.

The guarantee concerns exact words and the stated additive cost. It excludes branch side effects, test failures, identity lookup overhead, guard constraints on assignment availability and history observations. For a linked input, once.compile_once can first attempt to synthesize a read-once realization. If successful, pass its plan to this function.
