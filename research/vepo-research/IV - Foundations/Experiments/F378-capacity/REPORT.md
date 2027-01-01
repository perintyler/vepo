# Exact primal and dual schedules for independent investigations

Saved 7ecf843dc7e93673e915b732af7d8a3d3eaaa37cf0035a47b61cc422f90faa20 from e08e828670dce2caf41ca603853721bf2383dea2568079f44330dce30148250a, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 4c3120df1dc67223c93a5187ea4b2ec9a122ccc12961943e82d386f0693a67d8.

New research/foundations/worker_capacity.py, test_worker_capacity.py and WORKER_CAPACITY.md. Given positive integer weights on at least two candidates and R rounds, compute the minimum maximum expected round load over randomized certain identification schedules. The value is F373's large-portfolio threshold. Returned weights describe a concrete mixture of at most R schedules and a matching normalized round price certificate. Finite deployments can exceed the mean.

A column describes the number of probes per round on the negative branch, totaling m−1 with zero batches permitted. Stop on a hit. For fixed counts, testing in decreasing probability order minimizes every round load since it minimizes the mass surviving each prefix. For the matrix A of load columns scaled by total input weight, maximize sum x subject to Ax≤1 and x≥0. Normalizing optimal x gives a feasible mixture with peak reciprocal to the objective times the reciprocal of total weight. Dual prices y≥0 require A-transpose y≥1. Dividing y by its sum gives a distribution over rounds proving a matching lower bound by weighted averaging.

The code uses exact lexicographic simplex and [column generation](https://ralphgomory.org/wp-content/uploads/2023/02/10_cutting_stock.pdf). An omitted slack with negative price is eligible to enter. When all prices are nonnegative, a backwards dynamic program minimizes priced continuation from each number of prior misses, considering every next prefix length. This requires O(R m²) arithmetic per pricing call. Lexicographic ratio tests use the unit RHS and the corresponding inverse row, implementing symbolic infinitesimal perturbations. The solver raises on pivot exhaustion. No polynomial guarantee on pivots or native performance claim.

Sol prices378 supplied the case (6,3,1) at two rounds. The best mixture starts with a pause in 3/13 of copies and needs 10/13 workers per copy in expectation. This detects forbidding valuable idle rounds.

## Checks

Immutable reads, nonexecutable modes and named sync confirmed. Configured vepo check on three changed paths performed Rust formatting only. python3.13 -B -m unittest discover -s research/foundations -v passed 343 tests. Guide passed and vepo syntax reported 138 clean Python files.

From the Slot, PYTHONPATH="$PWD/research/foundations" python3.13 -B -P /absolute/path/to/bounded.py reproduces bounded.txt. 704 settings. Exhaustive dual checks on 49316 schedules in 696 smaller cases, plus independent forward pricing for eight larger settings. All primal and dual checks agreed. 582 returned mixtures with multiple schedules. Original offline.py hit the deliberately lower 150 pivot cap on uniform 34 candidates at 11 rounds. Preserved without replay. AMEND used the default 1000 cap for the final two cases, requiring 161 and 63 pivots. 577417 allocated structural units including initial attempt and successful replay. Python3.13.12. Inference unknown. Next challenge the independence assumption with a hidden common cause of many software changes.
