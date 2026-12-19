import json
import sys

import setup as s
from search import race
from setup import call, clock, lab, save, sha

s.init(lab / "runs" / sys.argv[1])
cache = s.out / "compiled"
cache.mkdir()
ids = json.loads((s.out / "ids.json").read_text())["ids"]
ids = {k: ids[k] for k in ("drop", "exit", "guard", "restore")}
cmd = ["python3", "-IB", str(lab / "cache_probe.py")]
t = clock()
for d in ids.values():
    call("prime", "run", "--no-capture", d, "--", *cmd, "prime", str(cache), "screen")
save(cache / "index.json", {p.name: sha(p.read_bytes()) for p in cache.iterdir()})
prime = clock() - t
trials = []
for i, policy in enumerate(["cold", "warm", "warm", "cold"]):
    rows = race(
        "cache" + str(i), ids, cmd + [policy, str(cache)], ["diagnostic", "held"], [2]
    )[0]
    assert [r["candidate"] for r in rows["rows"] if r["verified"]] == [
        "guard",
        "restore",
    ]
    trials.append(dict(policy=policy, **rows))
    save(s.out / "cache.json", dict(prime=prime, trials=trials))
