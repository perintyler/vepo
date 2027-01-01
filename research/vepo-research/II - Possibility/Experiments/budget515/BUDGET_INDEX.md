# A native index with an adjustable observation budget

Compile and check all 28 points of the [joint file and workload plan](JOINT_PLAN.md) in one C11 program. The inputs and expected cost proof are the same as for the planner.

```sh
out=$(mktemp -d "$TMPDIR/budget-index.XXXXXXXX")
python3.13 -B research/possibility/budget_index.py --output "$out/artifact"
python3.13 -B -m unittest discover -s research/possibility -p test_budget_index.py
```

Omit `--output` to verify without keeping generated files. The destination directory must be new. The generator writes `index.c` and `flags.json`. Include the generated source in one translation unit.

```c
#include "index.c"

int example(void) {
    State state;
    init(&state);
    if (select_budget(&state, 5) || toggle(&state, 124)) return -1;
    const unsigned char word[] = "export_to_branch";
    return lookup(&state, word, sizeof(word) - 1) & 1;
}
```

Each state starts at the older files with budget zero. Toggle a file by zero-based index in the path list. Choose any budget from zero to 151. The rule saturates at 27. Both setters return zero on success and −1 for invalid arguments. Neither requires recompilation. Each length can observe one preselected file flag from the shared pool before probing. The observation limit concerns policy selection. Actual membership still checks every necessary provider guard.

`selected` gives the first byte offset, or −1 if empty. `lookup` accepts any readable byte range, including embedded zeros. Its result is twice the number of input byte probes plus the membership bit. The cost guarantee concerns the expectation over file masks with their own lexical workloads. For the guarantee of optimal probes separately on each dictionary for one fixed newer workload, see [the score-maintaining index](FILE_INDEX.md).

The generator reoptimizes scalar continuations conditional on the chosen flag value and compatible keys. A flag in a byte class restricts the local assignments. An outside flag adds one conditioning dimension. Each resulting tree is checked before merging identical decisions across contexts. The runtime tracks positions already read and checks all remaining bytes on a surviving candidate even if no sampled negatives remain.

The verifier integrates native costs over projected assignments, checks the expected total at each budget and tests whole-file unions, seed 510 and out-of-profile strings. On the pinned pair it performs 575780 lookups. The generated arrays occupy 75408 bytes and state measures 20 bytes on arm64. This excludes code, alignment, stack, path manifest and training. No runtime speed claim follows.
