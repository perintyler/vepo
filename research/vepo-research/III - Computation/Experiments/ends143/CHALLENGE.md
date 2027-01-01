# Independent endpoint scheduling challenge

2026-12-19T18:12:00Z. Inference cost unknown. Paper proof only.

For every width p≤5 and success cap k≥1, a causal optimal position planner has a common acyclic schedule. The construction also works at any width where some minimizing count policy avoids one-fresh actions submitting exactly one pending item while u>1. Unrestricted widths are open in this argument.

Use positive minimizing fresh actions when fresh remains, by the deferral argument in ties142, and endpoint pending choices by hazard139. Maintain the fresh indices as an interval [a,b]. With two or more fresh submissions take b,a first, continue fresh indices in increasing order and append any submitted pending indices. With one fresh submission take a first. Every branch consumes a prefix of this fresh order, leaving an interval. Every failure that creates pending also creates the old right endpoint, so the maximum pending index exceeds all remaining fresh indices. A success retains all pending or clears them all. Count transitions and expected position cost are preserved.

Use these lexicographic ranks on ordered labels.

- A label beginning with a descent has rank (a,−b,0), with first entries b,a.
- For a one-fresh action including at least two pending items use the maximum pending index second. The resulting ascent-then-descent label has rank (a,−a,0), with first entry a.
- Use increasing order for pending-only terminal lists and a mixed pair with u=1,j=1. Give these labels rank (m,−m,−s), where m is the maximum entry and s is the list length.
- Give any singleton a rank (a,−a,−1), using its sole entry a.

An action with two or more fresh submissions retains a only on first-slot failure, when b decreases. A one-fresh action at the same a is ranked after it and consumes a. A terminal list has maximum pending index greater than the left endpoint at its creation and thereafter. The increasing mixed pair likewise has maximum index greater than the left endpoint, and on failure goes to the singleton with that same maximum and shorter length. All other terminal outcomes end the trace. Thus every edge increases rank, and ties between distinct labels can be resolved arbitrarily. The ranks can be used in a priority queue of current row requests without enumerating the possible traces.

For j≥2 compare a one-fresh action with and without pending submissions. Add h pending items to each call of an optimal pending-free continuation until its first success. That success follows at most the total number of losses, of mean (u−1)/2. In the initial action, including pending costs h immediately and saves at most h(1+(u−1)/2)/2 in expectation on the success branch. For u≤3 a minimizer can omit pending. Nonempty pending requires at least two consumed fresh indices, so all mixed states at p≤5 have u≤3. At j=1 the full remaining list is forced, so the only one-fresh, one-pending case then is the final mixed pair.

If one-fresh actions and wider actions both start at the left endpoint, putting the right endpoint second in wider actions leaves the original cycle intact. At (5,0,3) take indices 0 through 4. A row failing 0 and then 1 visits singleton 1 before singleton 2. A row succeeding at 0 must choose width two at (4,0,2), here (1,4). Make 1 healthy and 4 fail. At (2,1,2) the unique width submits singleton 2 alone, and on subsequent fresh failures the row needs terminal singleton 1. The forced actions follow the Bellman inequalities in ties142. The reverse order gives a cycle.

The remaining boundary for the opposite-end construction is a one-fresh action submitting its sole pending item with u≥4. Its pair can alias a descent-leading fresh request in one orientation and an ascending terminal request in the other.
