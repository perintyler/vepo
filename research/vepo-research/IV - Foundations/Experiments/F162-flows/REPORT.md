# Exact wave price for arbitrary interface widths

Consider n stages, each an independently chosen unknown function f_i:[s_i]→[s_{i+1}] with s₁=1 and all other sizes ≥2. All prefix states on the unique realized path must be known. One evaluation at a named stage input reveals its output. In each of R≥1 batches all requests are fixed before any replies of that batch. Give stage i a nonnegative cost c_i per evaluation. The least deterministic worst-case cost is exactly

    min over r ∈ {1,…,R}ⁿ    Σ_i c_i min_{h_i≤k≤i} s_k,
    h_i = 1 + max({j<i : r_j≥r_i} ∪ {0}).

This settles the missing oscillating-width lower bound from F161. For the upper bound evaluate stage i in wave r_i on all inputs consistent with earlier replies. The preceding stretch from h_i to i−1 was already evaluated on all possibly needed inputs, so the image has at most the displayed size. Compute the minimum by choosing the first position j of the highest permitted wave p on each interval [l,t). Add the optimum on [l,j) with p−1 waves, c_j min(s_l,…,s_j), and the optimum on [j+1,t) with p waves. Raising the first occurrence of the maximum used to p preserves its role as barrier. Empty intervals cost zero, nonempty intervals without any waves are impossible.

## Proof by changing two unpublished table entries

The adversary keeps complete provisional functions compatible with all published replies. A stage is live if it has a reachable unanswered input. The outputs possible at a live stage exhaust its alphabet because an unanswered value can be chosen freely after realizing its input. In the ordered list of live stages write A_i for the possible inputs at i. This is the image of the entire alphabet immediately after the preceding live stage through the intervening answered run, or the initial singleton propagated through the prefix. Every value in this image has a preimage through that run. Runs only require the answers on their reachable inputs. Domains can only shrink.

Maintain two conditions.

* Each A_i has the minimum size of the input alphabets from just after the preceding live stage through i, with the analogous prefix convention.
* For every interval of the live list, the provisional composition from its first A_i to its last A_j has image size min |A_k| over that interval.

Initially take provisional maps x ↦ min(x,s_{i+1}) on one-based labels. All intervals attain their minimum. Local maximum rank alone fails, as pointed out by Sol wire_flow. Follow a surjection 4→2 by inclusion into {1,2}⊂[4], then send {1,2} to 1 and {3,4} to 2. All adjacent maps have maximum rank but the composition is constant.

At the start of a batch mark for removal precisely the stages whose current domains are covered by old and pending requests. Process marked stages from left to right. Treat removed stages as fixed on the relevant entries. Keep all other pending replies provisional until all removals are done. Every remaining marked stage must still have some previously unanswered reachable input, and every unmarked live stage must have one that escapes even pending requests. Both conditions hold at the start by construction.

Remove i. If there is no next live stage, nothing needs repair. Otherwise let j be that next stage and S the provisional image of A_i in A_j. Its size is min(|A_i|,|A_j|). Let H be the previously unanswered inputs in A_j, excluding pending requests too if j is unmarked. By induction H is nonempty. If S meets H, contract as is. Otherwise S is proper in A_j, so the map from A_i to S is injective. Choose a previously unanswered x∈A_i. It currently leads to v∈S. Redirect f_i(x) to any preimage through the intervening run of some u∈H. Set the provisional f_j(u) equal to f_j(v). These are legal changes, even when a value is about to be published.

After removal the new domain at j is S, with v replaced by u in the repair case. Injection ensures v disappears entirely. The domain has the required size and contains the required hole. The live list has merged two successive domain sizes by minimum. Every previous interval ending at j from upstream sees only an injective relabeling of its image. Every one starting at j and ending later now sees exactly the former image from i, since the replacement copies the continuation. Intervals crossing both positions and continuing further retain their images, and the other intervals are unaffected. Thus all ranks and missing-input conditions survive. This argument uses provisional completions for ranks only. Actual reachability at each remaining layer follows from left to right by the missing-input condition and free choice of outputs at that input.

Publish the pending replies. Every surviving stage is still live. A correct algorithm must eventually remove all stages, since varying an unanswered reachable entry changes a required output. Charge each stage its domain size at the **start** of its removal wave, fully covered by requests. These are exactly the minima in the formula for its removal times r. Old requests need only be charged once. All replies are consistent with a fixed input at termination.

## Meaning and limits

Independence of table entries permits copying a displaced continuation onto a fresh input. Promises such as injectivity and a shared input feeding several children require new arguments. The rank profile is related to the [rank invariant of persistence modules](https://arxiv.org/abs/2107.06800) after linearizing functions on basis vectors. The contribution here is the repair under partial disclosure and its exact evaluation cost. [Parallel query lower bounds](https://www.cs.umd.edu/sites/default/files/scholarly_papers/202501_Vempati%2C_Mahathi_Scholarly_Paper.pdf) give related adversarial choices of missing addresses.

Run python3.13 -B check.py with seed 162. Two hundred adaptive traces include nonmonotone, flat and monotone alphabets, with omissions chosen preferentially outside the provisional image. All reachable sets, old replies, interval ranks and final charges passed with 277 repairs. Count 94172 structural units (entries, propagated edges and requests). Inference costs unknown. Saved dc4d02d1284153268c2f5768305572ce478435e0832491535195fcb295d67627, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. No Slot edit. EVIDENCE.sha256 digest c62df56b3e0e4bc9ceb5e6c3a8a274dacd582f8485f82be7ea508a2cececf141.

Next test a fork where different children can leave disjoint sets of inputs unanswered.
