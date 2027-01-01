# File migrations that preserve a lexical index

Start with two trusted Vepo revisions. Change each differing Rust file under crates once. Keep every intermediate snapshot consistent with the declaration and use rules in EDIT_SEARCH.md. Import the smallest groups of files that must change together, one group at a time. Minimize the maximum number of spelling lookups missing both endpoint caches, then the sum over batch boundaries. See MIGRATION.md for the distinct spelling observer and pinned parser dependencies.

This is a read-only research tool. It emits ordered lists of paths and lower-bound evidence. It neither applies changes nor tests compilation or behavior. The lexical rule can count names in comments, miss multi-line uses, and impose dependencies unrelated to Rust resolution. The spelling observer includes parser recovery. Neither model covers changes outside the projected files. Empty and absent files are equivalent.

## Run and verify

From the Slot with CPython 3.13 and the pinned parser inputs

    proof=$(mktemp)
    python3.13 -B research/possibility/atomic_orders.py --pair 513 > "$proof"
    python3.13 -B research/possibility/atomic_orders.py --pair 513 --check "$proof"

Use --all for the sixteen pairs in order_pairs.json or --refs OLD NEW for two full IDs. Replay with the same version and source objects. The checker reconstructs the groups, both endpoint read sets, the lower bounds, the file-level curve and every prefix's lexical status. It also directly traverses the spelling graph at a peak. Work and observer counters are diagnostic.

Use batches as the schedule. The integers in plan.order index groups sorted by their file masks. The low bit belongs to the first differing path in sorted order. For lifted proofs a sorting pass can change the order in the certificate without changing its miss curve. An unresolved result includes a feasible incumbent and a peak interval. Only certified records can be checked. Budget and input errors can stop the command.

## Why the grouping is forced

Duplicate declarations of a tracked name are forbidden pairwise. A use key occurring at one endpoint has at most one allowed provider signature unless exempt. A key occurring at both endpoints is always present in its file. In that case the caller guards cancel and at most two provider paths matter. Both uniform masks pass. The remaining forbidden mixed pairs are implications. The strongly connected components must change simultaneously. Every topological order of those components works, so no larger batches are necessary. This argument requires whole-file choices. Independently switching repeated occurrences of the same use line can break the reduction.

## Why unconstrained solvers work

An old read mask A and a new read mask B miss both caches at selected set S exactly when S meets A and fails to contain B. Replace each file by its component. Enlarge A by all successors and B by all prerequisites. This leaves every valid prefix cost unchanged.

Consider any permutation of the groups. If a prerequisite appears later than its dependent, swap them, even across intervening groups. Every affected prefix replaces the dependent by its prerequisite. This cannot create an intersection with the enlarged A or lose containment of the enlarged B. Each swap strictly reduces the inversion count against any fixed topological order. Thus an unrestricted optimum in the enlarged problem gives a valid optimum. This works for any objective nondecreasing in each individual miss flag at each rank. The number of orders need not be preserved.

## When a large block prevents direct certification

Try ORDER_PORTFOLIO.md first. If needed, compute greedy and repeated best feasible insertion orders. Verify a tight core and enumerate possible predecessor sets at its last step, respecting prerequisites. For each surviving edge optimize the reversed suffix and a relaxed predecessor problem using CUMULATIVE.md.

On the predecessor side separate up to two high-weight old supports. Each weight is paid at every prefix from first contact onward. If the projected supports are A and B with weights u and v, the minimum sum of these charges alone is

    u |A| + v |B| + min(u |B minus A|, v |A minus B|).

The first charge to start must last at least the size of the union. Putting outsiders first, then members exclusive to one support, then the other support attains the corresponding bound. At a fixed intermediate set, apply the formula within that set, add all already active charges over the remaining steps, and apply it again to the remaining inactive supports.

The sum of the independently minimized charges, the residual and the reverse suffix lower-bounds every completion. Prune at the incumbent, keeping the cheapest peak-feasible prefix per set. Once every relevant charge is active, use an unrestricted tail minimum. Any actual strict improvement would survive pruning and force a smaller lower bound, causing verification to fail. Replay needs the supplied ordered blocks and rebuilds the prefix search without rediscovering them.

## Finite evidence and limits

On the sixteen development pairs, all sixteen certificates succeeded. Six pairs required simultaneous changes. On 021 the 151 changed files formed 77 groups, one of size 75. The best peak was 2360 and the best total at that peak was 95797. The activation proof used 10630 prefix states, 55 tail optimizations and 2346 local subset table states. These counts exclude parsing, initial search, projection and scoring. On 126 the best peak of 71 was unchanged by the lexical constraint but the minimum total rose from 428 to 529. A repeated insertion baseline found 76 and 457, a worse peak despite its lower sum.

The solver limits inputs to 256 differing files and inherits parser, core, pivot and ordered-block budgets. The activation stage allows one million tentative and 100000 surviving edge choices, 250000 prefix states and up to two old masks heavier than one quarter of the peak. Search can still be exponential. Results for these retrospective examples give no timing or general solve-rate guarantee.
