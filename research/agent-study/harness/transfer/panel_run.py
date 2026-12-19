import concurrent.futures
import sys
from pathlib import Path

D = Path(__file__).resolve().parent
sys.path[:0] = [str(D), str(D / "focused")]
from panel import do
from run import run

if __name__ == "__main__":
    for i, t in enumerate(sys.argv[1:]):
        print("begin", t, flush=True)
        order = "AGVM"
        with concurrent.futures.ThreadPoolExecutor(4) as pool:
            jobs = [
                pool.submit(run, "1", t, a) if a == "A" else pool.submit(do, t, a)
                for a in order[i % 4 :] + order[: i % 4]
            ]
            for j in jobs:
                j.result()
