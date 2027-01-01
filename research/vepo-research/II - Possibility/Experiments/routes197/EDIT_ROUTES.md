# Shortest edit routes

From the repository use CPython 3.13 with assertions enabled, Vepo and the pinned pairs in order_pairs.json. Named goals also use the parser prerequisites of STATE_NAVIGATOR.md. The command reads two Rust file projections. It neither executes selected code nor writes the resulting mixture.

    python3.13 -B research/possibility/edit_routes.py --pair 402 --start 201326599 --goal 4830040 --histogram
    python3.13 -B research/possibility/edit_routes.py --pair 021 --histogram
    python3.13 -B research/possibility/edit_routes.py --pair 021 --names fixture

Start and goal are zero-based ranks in the same index as state_navigator.py. They default to the older and newer endpoints. Actions are signed one-based group numbers, positive for importing the newer version and all prerequisites, negative for resetting to the older version along with every dependent. Each costs one regardless of files touched. Temporary overwrites are allowed.

With names, require the exact masked syntax answer at the goal, allowing the reached rank to differ. Pass the option alone for an empty workload. Omit it for exact state agreement. The optional histogram always uses complete states, counting ordered pairs by shortest length. The lexical constraints and spelling traversal have the limitations of ATOMIC_ORDERS.md and STATE_NAVIGATOR.md. These results cannot certify compilation, binding or behavior.

## One target

Keep just maximal required ones and minimal required zeros. Legality implies the rest. Every such frontier digit has a direct action correcting only it on the frontier. A last action with one surviving correct effect can therefore move to the end as a direct fix. An action with none can disappear. It is safe to replace an action by one with more correct effects and fewer incorrect effects.

Solve on the remaining frontier. Start with direct fixes for the remaining initial mismatches. For each candidate last action writing at least two remaining digits correctly, remove its entire support, solve the smaller problem, append the action and directly repair every remaining digit it damaged. The last-action argument gives optimality by induction. With k distinct retained supports there are at most 2^k residual sets, because each removes a union of supports. In particular a trigger outside the requested mask may be essential.

For 402 the first command replaces 19 direct fixes with eight actions. A version of the task requiring both all imports and all resets to form contiguous phases could exclude optimal plans. See test_alternation.

## Every ordered pair

A diagram level tests the source and target bits together. Reject violated covers in either ideal and sum the direct frontier errors. Normalize a node by subtracting the smallest finite outgoing cost, sharing suffixes up to an additive constant. Relax by taking the pointwise minimum of the current cost and one plus the cost after overwriting the action's source bits. A chain of affected bits can correct at most one frontier digit, already covered by direct repairs. Thus only supports with incomparable elements need to participate. At most one sweep per group plus a fixed-point check suffices, since an optimal word is no longer than the direct plan. Histogram propagation counts all assignments, including skipped tests.

Above 40 groups, try a cut in either the original or reversed order. Complementation in the dual exchanges imports and resets. For a hub h remove it and its prerequisites. Each remaining component wholly above h forms an independent branch. Its imports affect the core exactly like importing h. Resetting h or a prerequisite empties all branches. Other core actions leave the branches alone.

For a target containing h, minimize over two cases. With no such reset add the branch distances from their starting states to the best core cost forbidding those resets. With at least one, add branch distances from empty to the best core cost requiring such a reset. Before the last reset, project each branch import to a paid hub import. After it, or throughout the first case, allow a free hub import when any target branch is nonempty. At most one can change the core. When needed, all branches still start that segment empty so supply it by the first import of a required branch. If target branches are empty and an import activates h, that segment began with empty branches and can pay for the import. A target omitting h needs only unrestricted core distance, as any initially present branches must be cleared. Joint cost histograms preserve these choices through convolution. Isolated groups contribute independent Hamming distances.

On 021 this chooses hub 76 and counts 852748052607392259690494039440727474176 ordered pairs, maximum length 59. Work counters describe selected operations and created nodes. Costs exclude endpoint acquisition and file compilation. A small retained diagram need not be cheap to construct. The threshold and cut score are heuristics. Table and work caps can cause refusal.

Even height two can encode Set Cover. Given budget k bounded by the number of sets, make a bottom per set, a private top above it, and 2k+1 copies of each item above all sets containing it. Start full and retain only bottoms and private tops. A cover gives a plan of at most 2k actions by resetting the chosen bottoms then importing their private tops. Conversely each reset bottom forces a separate private restoration. At most k bottoms can be reset, and any uncovered item would require too many individual resets.
