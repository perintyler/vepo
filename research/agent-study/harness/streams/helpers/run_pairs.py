import concurrent.futures as cf
import sys
from pathlib import Path

H = Path(__file__).resolve().parent
S = H.parent
sys.path.insert(0, str(S / "focused"))
import panel


def run(rep, arm):
    panel.do(
        "intersperse",
        arm,
        results=H / str(rep),
        helper_limit=64 if arm == "wide" else 16,
    )


if __name__ == "__main__":
    for rep in range(1, 5):
        with cf.ThreadPoolExecutor(2) as p:
            tasks = [
                p.submit(run, rep, a)
                for a in (["wide", "short"] if rep % 2 else ["short", "wide"])
            ]
            for f in tasks:
                f.result()
