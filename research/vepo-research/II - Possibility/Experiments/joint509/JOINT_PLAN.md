# Training an index when every file changes the workload

Run from the assigned Slot with Python 3.13 and the grammar archives used by [the spelling compiler](SPELLING_COMPILE.md).

```sh
python3.13 -B research/possibility/joint_plan.py --budget 5
python3.13 -B -m unittest discover -s research/possibility -p test_joint_plan.py
```

Use the same 151 whole-file choices as [the native file index](FILE_INDEX.md). A mask is uniformly random. The workload of that mask consists of all ASCII identifier occurrences followed by optional spaces or tabs and an opening parenthesis in the selected files. This includes declarations, comments and methods. Membership is in the union of the chosen files' qualifying free function spellings. This is a lexical observable. It does not infer bindings, compilation success or real traffic.

## What can a policy observe?

* Length is known. An empty dictionary at that length rejects without probing.
* Before the first probe, a length can observe at most one prechosen file flag. The total number of distinct flags selected across lengths is bounded by the budget. Several lengths can share a flag.
* Select the first query byte position by length and this flag alone. After that probe the compatible keyset, observed byte and flag can determine an arbitrary adaptive continuation. All byte strings must receive correct answers.

Minimize expected **total query byte probes per workload**. Flag reads, finding compatible keys, generation, storage and runtime overhead are outside the objective. The output is a plan and certificate check. The policy field maps length to a flag ID or null, then zero-based first positions for off and on. Later choices are costed during synthesis. They are not emitted by this command.

|Budget|Expected probes saved relative to zero flags|
|---|---:|
|0|0|
|1|6657/128|
|2|1275/16|
|5|391/4|
|27 through 151|3433/32|

Baseline cost is 235302427/1024. Gains are small in absolute terms. The entire savings curve is printed through saturation. Index 124, the best single flag, selects the version of `crates/vepo-project/src/mac_skeleton.rs`.

## Derivation

Each count is affine in the file flags. A spelling is fixed or enabled by a disjunction of provider literals. Subtract the cube where every provider is absent to charge a first probe only on nonempty dictionaries. Charge positive queries for every remaining byte. Changing any unread byte to 255 could otherwise turn an accepted ASCII spelling into a negative.

Optimize the remaining probes on sampled negatives. At each state, compatible keys and possible negative samples are disjoint. If either set empties, negative cost is zero. Otherwise pay the current negative mass and minimize summed child costs across positions. A position leaving both sets unchanged cannot help. Every tested position has this property, so remaining transitions always use fresh positions. A separating position is immediately optimal. At runtime, reaching an empty sample while keys remain still requires checking all unread positions for exact membership.

Enumerate only each first-byte class's provider assignments, grouping them by compatible keyset. Use unnormalized expected counts restricted to each group. Conditional on an outside flag, replace its contribution at the mean by its observed value. For an inside flag restrict the group to that observed value and double its mass. Other classes need no independence since the objective adds their costs and their continuations may differ.

Each of 303 packed lanes carries an integer scaled by 8192. One lane uses no extra flag. The others condition on each flag value. Twelve local provider bits and a half for outside means suffice. A checked bound keeps the high bit of every 42-bit field free. [Broadword comparison](https://vigna.di.unimi.it/ftp/papers/Broadword.pdf) selects minima lane by lane without inter-field borrowing. Reading a flag permits separate minima for its two values. Average them to obtain the gain for that length and flag. Packed operations span 12726 bits each.

## Proof of all pool budgets

With gains in units of 1/16384, maximize the sum of row maxima over selected columns, a [submodular location problem](https://thibaut.horel.org/submodularity/papers/nemhauser1978.pdf). The pinned greedy order admits a short certificate. Each line of `joint_prices.json` gives the next flag, its marginal gain d and increments to row prices p before checking this step. Row indices refer to increasing lengths with any positive gain. A linear feasibility search produced these integers. Verification requires no solver.

Every column has total positive excess above prices at most d. Thus **any** b columns give at most the sum of prices plus b times d. The verifier checks this upper bound on the recomputed matrix, equality at budgets k and k+1, and eventual saturation. Even fractional column openings satisfy the bound when each row allocates at most one unit in total and at most the opening to any column. Greedy need not be optimal in general. Even exact greedy values can fail this certificate, as the triangle control demonstrates. Mismatched certificates or exceeded work limits invalidate the run.
