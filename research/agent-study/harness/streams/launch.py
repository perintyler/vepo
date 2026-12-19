import concurrent.futures as cf
import sys
from pathlib import Path

S = Path(__file__).resolve().parent
sys.path[:0] = [str(S), str(S / "focused")]
import panel
import run

ORDER = [
    "chunked",
    "difference",
    "interleave",
    "adjacent",
    "repeat_each",
    "strip",
    "intersperse",
    "padded",
]
if __name__ == "__main__":
    for rep in sys.argv[1:]:
        destination = S / "focused" / rep
        tasks = ORDER if rep == "1" else ORDER[::-1]
        for i in range(0, len(tasks), 2):
            group = tasks[i : i + 2]
            with cf.ThreadPoolExecutor(4) as pool:
                print("begin", rep, group, flush=True)
                fs = []
                for t in group:
                    fs.append(pool.submit(run.run, rep, t, "A"))
                    fs.append(pool.submit(panel.do, t, "V", results=destination))
                for f in fs:
                    f.result()
