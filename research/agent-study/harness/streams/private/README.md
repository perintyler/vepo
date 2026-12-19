# Held-out iterator grader

Keep this directory outside the solver's workspace and withhold its contents until all candidates are frozen.

```sh
python3 -IB streams/private/held.py FUNC /absolute/path/to/candidate_more.py
```

The grader loads the unchanged reference package from `replication/cases/i3/public/more_itertools` and loads the candidate as a separate module in the same package. Supply the full candidate `more.py`. The final stdout line contains JSON fields `passed`, `checks`, and `reason`. A passing run exits 0 and a failing run exits 1. `checks` counts scenarios compared through the first failure. Setup and timeout failures have zero checks.

The grader compares values, value types, exception types, and ordered pull and callback observations at construction, iterator acquisition, and each observed `next()` call. Finite scenarios run through termination or the first exception. Unbounded scenarios consume a fixed prefix and use guarded sources to detect overconsumption. Observations disregard the iterator class, `__iter__` calls, exception messages, and unsuccessful source pulls. A separate grader handles source restrictions. The process has a 15-second wall-clock limit.

`controls.jsonl` records a passing unmodified candidate and a rejected eager candidate for each function. Four additional negative controls check argument order, strict remainder validation, duplicate predicate calls in `adjacent`, and missing predicate calls in `strip`. The controls ran with Python 3.14.7.
