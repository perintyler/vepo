"""Check small pivot output and time a many-repository development workload."""
from pathlib import Path
from statistics import median
import sys
from time import perf_counter

sys.path.insert(0, str(Path(__file__).resolve().parent / "scripts"))
from render_bench import pivot

metas = {"demo": ({}, {"tracked_files": 1000})}
rows = [
    dict(repo="demo", scenario="land", tool="first", median_ms=1.0),
    dict(repo="demo", scenario="land", tool="second", median_ms=2.0),
    dict(repo="demo", scenario="other", tool="first", median_ms=None),
    dict(repo="demo", scenario="checkout", tool="(setup)", failures=["disk  full"]),
]
assert pivot(metas, rows) == (
    "\n## demo (1,000 tracked files)\n"
    "\n| Operation | first | second |\n|---|---:|---:|\n"
    "| Land one line of work on main | **1.0 ms** | 2.0 ms |\n"
    "\n| Operation | first |\n|---|---:|\n| other | failed |\n"
    "\n`checkout` did not run: disk full\n"
)
metas = {f"demo-{index}": ({}, {"tracked_files": index}) for index in range(450)}
rows = [dict(row, repo=repo) for repo in metas for row in rows]
samples = []
for _ in range(5):
    start = perf_counter()
    pivot(metas, rows)
    samples.append((perf_counter() - start) * 1000)
print(f"Development workload median: {median(samples):.2f} ms")
