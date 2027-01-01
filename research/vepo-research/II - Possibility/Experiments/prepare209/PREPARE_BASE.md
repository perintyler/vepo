# Prepare one starting mixture for uncertain targets

    python3.13 -B research/possibility/prepare_base.py --pair 021
    python3.13 -B research/possibility/prepare_base.py --pair 402

Use CPython 3.13 with assertions enabled in the Vepo repository. Reads the pinned Rust projections in order_pairs.json. No selected software is executed. See STATE_NAVIGATOR.md for legal mixtures and group numbering and EDIT_ROUTES.md for the signed principal edits. Each edit costs one, independent of file count. The modeled states obey lexical constraints. Compilation and behavior remain unknown.

Choose a starting state before learning the target distribution. The distribution can mix requests for the older endpoint, newer endpoint and a uniformly random legal target in any proportions. Regret is the extra expected number of edits compared with choosing the best start for that distribution. The comparator knows the distribution before choosing a start. Both parties can use a shortest edit word after seeing the individual target. This is a theoretical workload.

On 021 there are 29,201,850,157,265,588,224 legal mixtures and 364 equally good robust choices. Starting with either endpoint has worst regret at least 12. The reported start at rank 29201850157265045479 has worst regret six. Its older and newer action lists are independently replayable. To see the files associated with those groups, use state_navigator.py --pair 021 --catalog with its documented parser prerequisites.

## Reading a result

- start is the zero-based rank and mask is the selected set of newer group versions, least significant bit first.
- regret bounds the best achievable worst regret. The returned start achieves at most the upper bound. Equal bounds certify the optimum and optimal_count gives all ties. With a gap this count is null. Separate work limits can cause refusal.
- endpoint_ties counts states optimal for the two endpoint demands alone.
- direct_sum, guaranteed_saving and uniform_lower are summed over all targets. uniform_regret_upper divides the resulting difference by the number of targets. Exact fractions are strings.
- A non-null threshold describes a sufficient strategy for the uniform bound. If action is negative, apply it when the target has at most at_most newer groups in the specified mask. For a positive action count older groups instead. Finish by fixing each mismatched maximal target one or minimal target zero. Shortest paths can do better.
- Work tallies selected operations, excluding acquisition and lexical compilation. The proof may involve many subset searches, diagram operations and convolutions. These counts are separate from the number of legal alternatives.

## Certificate

Against a fixed competing start, regret is affine in the mixture. Maximizing over competitors and over distributions reduces to the three pure demands. Distance to empty equals the number of selected global minima, since each needs a reset and those resets suffice. Dually count missing global maxima. Minimize their maximum on the induced order of the extreme elements. Every projected ideal extends by downward closure. Then count actual ideals at that radius on the whole order, splitting on forced predecessors or successors and counting free antichains by binomial coefficients. Isolated groups are simultaneously minimal and maximal.

Direct repairs have the same total cost for every start. Targets with a given maximal one pair by flipping that bit with targets having the corresponding minimal zero. Count these pairs by the induced order of incomparable groups. To improve the upper bound, find maximal groups with identical prerequisites. A start at endpoint radius r is missing at most r of them. Conditionally reset a common prerequisite according to the threshold. Each changed digit saves one at a minimal target zero and loses one at a maximal target one. Flips outside the threshold mask cancel exactly. Inside it, count threshold-crossing pairs by binomial coefficients and subtract the reset fee. The dual rule works by complementation.

For the lower bound on every start, split targets into disjoint antichain cubes. Project all edits on their free bits and allow arbitrary singleton repairs. On a fair cube direct Hamming cost averages half the dimension. For any sequence of larger writes only the last value per bit affects final repairs. A value differing from the start saves a fair random sign, while agreement saves zero. Add a second independent fair sign for the agreeing direction. Conditional on targets, each fixed sequence's payoff still has its original mean. The expected maximum can only increase. Subtract this upper bound on potential savings from Hamming cost.

To compute that maximum, remove a large shared action. It can occur at most once in an optimal sequence since the last copy overwrites every earlier one. Solve each remaining incidence component with the action omitted and with its local projection required for free. Concatenate the local prefixes, take the shared action once, then concatenate the suffixes. A joint diagram sums the omitted mean and counts the distribution of the difference between the two optima. Convolve these differences across independent components, charging the shared fee once. For opposite writes covering the same set, square the binomial cumulative counts directly.

If the uniform regret bound for every endpoint-optimal source is at most the endpoint radius, precisely those sources are robust optima. This condition can fail even on a width-two dependency graph. The wide-layer test checks that a gap is reported.
