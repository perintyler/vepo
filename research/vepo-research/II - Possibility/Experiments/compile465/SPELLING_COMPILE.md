# Compiling a family of exact spelling indexes

The generator emits one C program for the entire family in [SPELLING_SCHEDULE.md](SPELLING_SCHEDULE.md). It uses the fixed newer lexical profile. Every one of the 642 optional keys can be enabled or disabled independently. The selected lookup program minimizes weighted single-byte probes for the current dictionary, including when an optional query spelling is disabled.

From the Slot with Python 3.13, a C compiler and the pinned grammar archives, run

```sh
python3.13 -B research/possibility/spelling_compile.py
```

The command reads both pinned Vepo projections, checks digests, generates C, compiles a temporary shared library and tests it. Use `--all-positions` for the unpruned control or `--minimum-entries` to minimize the number of resident class entries. The latter preserves optimal weighted cost and membership, and can change the chosen position and the probe count on individual queries. Add `--output "$TMPDIR/spelling-demo"` with a new directory name to retain the verified index.c and flags.json. The program accepts trusted pinned input. No Vepo service or Python interpreter is needed to query the emitted C.

## Using the emitted program

Include index.c once in a C11 translation unit. Initialize a separate `State` for each independently mutable dictionary. The initial dictionary contains precisely the common keys. The zero-based position of a record in flags.json is the flag number. Toggle each record with `old` true once to reach the older dictionary or each record with `old` false once to reach the newer dictionary.

```c
#include "index.c"

int example(void) {
    State state;
    init(&state);
    if (toggle(&state, 0) != 0) return -1;
    const unsigned char name[] = "example";
    int result = lookup(&state, name, sizeof(name) - 1);
    return result & 1;
}
```

Supply the exact length and a readable buffer of that many bytes. Embedded zeros are allowed. The low result bit is membership and the remaining bits count probes. `selected(&state, n)` returns the zero-based first position for length n or −1 if empty. `weighted(&state, n)` gives the length's total probes with profile multiplicities. A successful toggle returns zero. An invalid index returns −1 without mutation. Serialize updates against readers of the same state.

## Why this works for every dictionary

* The first byte read partitions both queries and keys. Each class needs only its own enabled keys. Compile all subsets of that class, keeping common keys fixed. The negative-row recurrence and positive verification proof are in the schedule note. Include every key-bearing class even when its workload is empty. Reject immediately on absent arcs. Each accepting tail uses a complete spelling and the exact remaining byte order. Check every residual program against its compatible keys, sample and unread positions. Physically equal branch or tail records are shared.
* For each first position write the sum of class costs as a multilinear polynomial in enabled flags by subset inversion. Common first-probe mass cancels. Drop position i in favor of j only when the difference is everywhere nonnegative, strictly positive if j is later. Bound below by the constant plus all negative terms. If needed, substitute a bit both ways and prove both inequalities. Running out of the 128-call allowance for a comparison keeps the candidate unless some other competitor certifies removal. A removed winner would contradict the strict ordering by cost then position. Empty dictionaries bypass selection.
* In each position each flag has exactly one class and one rank bit there. An update subtracts the old class value, toggles that bit and adds the new class value. Induction preserves all scores and all active program indices. Only the affected length needs a new minimum. Probes use the same selected rows. The 32-bit totals are bounded by length times workload mass. The compiler checks class, bit and program ranges. If a construction guard fails the run is inconclusive.

## Minimizing resident entries

A first position costs the sum over its key-bearing byte classes of two raised to the number of optional keys in the class. This counts every slot including the slot with all optional keys off. For every nonempty dictionary, some resident position must attain the global minimum. Each dictionary therefore defines a clause containing all its optimal positions. We must hit every clause. Lengths are independent.

The optional solver implements an [implicit hitting set](https://karthik.ise.illinois.edu/pubs/implicit-hitting-set.pdf). Start with clauses from a few masks. Solve exactly for minimum entries, breaking ties by fewer positions. A position whose observed winners are covered by a no more expensive substitute may be dropped for this solve. Recompute substitutes every time the clause list changes. Remove redundant supersets of clauses. Branch on each possible way to hit a remaining clause and memoize the unsatisfied clauses. This gives a lower bound for all dictionaries.

To prove a matching upper bound, seek an omitted position that strictly beats every selected position simultaneously. It suffices to test challengers retained by the conservative pruning proof above, since one of them always achieves the unpruned minimum. Bound each selected cost minus the challenger's cost by summing signed polynomial terms. A nonpositive upper bound rules out the witness. A positive lower bound discharges that inequality. Otherwise try the two uniform assignments and split a remaining variable. Empty dictionaries cannot yield strict improvements because all conditional scores then tie. Each counterexample adds a missed clause using *all* optimal positions. A complete pass without a counterexample certifies the selection. Effort limits abort the optional solver. Both separation and the finite hitting set can require exponential work.

## Size and limitations

| Fixed newer profile | All positions | Conservative pruning | Minimum entries |
|---|---:|---:|---:|
| Candidate positions across lengths | 3338 | 741 | 455 |
| Conditional program entries | 73113 | 29476 | 20080 |
| Interned records | 123364 | 47634 | 32128 |
| Immutable array bytes | 3085615 | 917797 | 629535 |
| State bytes on measured ABI | 62932 | 19216 | 12548 |
| Largest number of class updates per toggle | 81 | 53 | 35 |

All three start with 72969 weighted cost rows and 55492 mixed states. Pruning adds 37168 comparisons and 1154777 polynomial term visits. The minimum entry proof adds 1186 hitting set states and 22755 separation states with 3378374 polynomial term charges. Minimum entries does not guarantee minimum bytes because program records can be shared. Direct replay checks 415013 queries per build against scalar optimization through older, newer, reverse and seeded mixed states. The arbitrary-mask guarantee comes from the decomposition and update invariant. The examples are finite checks.

The 2^642 presence sets do not imply a speedup of that size. Array bytes exclude alignment, code, compilation and the optional flag manifest. Probe cost omits length dispatch, table searches, score updates and training. A wide first-byte class can still force exponential compilation. The source counts include declarations and comments. No claim is made about compiler bindings, buildability of source combinations, or production latency.
